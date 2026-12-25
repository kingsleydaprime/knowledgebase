---
id: 29b5ff36-d0a2-471f-a1af-e524895e02a4
---

# Network Diagrams 2: Activity on Arrow and the Two Methods Compared

**An activity-on-arrow diagram draws the same waiting logic as boxes, but turns each activity into an arrow between two numbered events.**

## Before you start
<!-- bite: 42e743f4-68ff-491a-98dc-40775d46322c -->

You should have read [[planning-and-scheduling/08-network-diagrams-1|08 — Network Diagrams 1]].

After this lesson you will be able to:

1. draw a small project as an activity-on-arrow (AOA) diagram;
2. name each activity by its pair of event numbers;
3. add up path lengths along the arrows;
4. compare the two methods and avoid the common drawing mistakes.

## What an activity-on-arrow diagram is
<!-- bite: 5d67b754-6098-4cbe-890f-759cd29a1ed2 -->

The fence drew neatly as boxes. What changes when each activity becomes an arrow instead?

In **activity on arrow** (AOA), also known as the **arrow diagramming method** (ADM), each activity is an arrow, and the circles are events. An activity's arrow leaves the event where it can start and enters the event where it ends. An activity is named by its pair of event numbers, so in this picture B is activity 2-3.

![The fence and gate as an activity-on-arrow diagram: event 1 to 2 is A 3; from event 2, B 2 goes to event 3 and C 1 goes to event 4; D 3 goes from 3 to 5 and E 1 from 4 to 5; then F 1 goes 5 to 6, G 2 goes 6 to 7 and H 1 goes 7 to 8](images/ps-aoa-fence.svg)

To draw one: number the events left to right so every arrow goes from a smaller number to a larger one. Event 5 here means "both D and E are finished", which is exactly when F can start.

## AOA and AON side by side
<!-- bite: bd17e41e-c369-4fc5-bc33-cf93014580aa -->

Both pictures carry the same logic, and both give the same critical path. They differ in how they draw it.

1. **The activity.** AOA draws it as an arrow. AON draws it as a box.
2. **What the circles and arrows mean.** In AOA the circles are events and each activity is named by its start and end event, like 2-5. In AON the arrows only show dependency.
3. **Dummy activities.** AOA often needs them: a dashed arrow of zero duration that keeps the logic right. AON never needs them. [[planning-and-scheduling/10-network-diagrams-3|Lesson 10]] is all about these.
4. **Relationships.** AOA shows only "finish, then start". AON can show all four precedence relationships of [[planning-and-scheduling/12-precedence-relationships-1|lesson 12]] and [[planning-and-scheduling/13-precedence-relationships-2|lesson 13]].

Both methods are in common use, so you need to draw and read either.

The fence happened to need no dummies. Many networks do, and they confuse people more than anything else in AOA, so [[planning-and-scheduling/10-network-diagrams-3|lesson 10]] takes them slowly.

## Worked example 1: the same fence in arrows (AOA)
<!-- bite: 916483da-2bef-424a-b05e-4aa649107100 -->

**The rule in words.** In AOA the same sum runs along arrows instead of boxes, and each activity is named by the events its arrow joins.

**Knowns:** the event numbering from the AOA picture above — every arrow runs from a smaller event number to a larger one.

**Want:** the event pair and duration of each activity, then both path lengths $=$ ?

## Worked example 1 continued: naming every arrow
<!-- bite: c92e3936-18fe-44cf-aad0-48563e66c4e4 -->

| Activity | Event pair | Duration (days) |
|---|---|---|
| A Dig holes | 1-2 | $3$ |
| B Buy wood | 2-3 | $2$ |
| C Buy gate | 2-4 | $1$ |
| D Erect fence | 3-5 | $3$ |
| E Buy paint | 4-5 | $1$ |
| F Erect gate | 5-6 | $1$ |
| G Paint fence | 6-7 | $2$ |
| H Paint gate | 7-8 | $1$ |

## Seeing worked example 1 continued
<!-- bite: cf7fd4e9-1719-4437-96d4-fed38696a7ee -->

![The fence and gate as an activity-on-arrow diagram: event 1 to 2 is A 3; from event 2, B 2 goes to event 3 and C 1 goes to event 4; D 3 goes from 3 to 5 and E 1 from 4 to 5; then F 1 goes 5 to 6, G 2 goes 6 to 7 and H 1 goes 7 to 8](images/ps-aoa-fence.svg)

Summing along the arrows gives the same two paths in event language: $1\!-\!2\!-\!3\!-\!5\!-\!6\!-\!7\!-\!8$ is $3 + 2 + 3 + 1 + 2 + 1 = \mathbf{12}$ days, and $1\!-\!2\!-\!4\!-\!5\!-\!6\!-\!7\!-\!8$ is $9$ days. Boxes or arrows, the waiting logic — and so the longest chain — is identical. Event 5 is the merge where F's start waits for both D and E.

## Lesson exercise: the same seven activities in arrows
<!-- bite: b50ff371-8261-4c1b-bb20-097df6aebea9 -->

Draw the same project as an activity-on-arrow diagram and name each activity by its event pair. A and B have no predecessor. C comes after A, D after B, E after D, F after C, and G after both E and F.

<details><summary>Check</summary>

A and B both leave event 1. Number left to right so every arrow goes from a smaller to a larger number: A 1-2, B 1-3, C 2-4, D 3-5, F 4-6, E 5-6, G 6-7. Event 6 means "E and F are both finished", which is exactly when G can start. No dummy is needed, because no two activities share both a start and an end event.

![Class Exercise 1 as activity on arrow: A 1-2, B 1-3, C 2-4, D 3-5, E 5-6, F 4-6 and G 6-7; event 6 is where E and F meet before G](images/ps-cx1-aoa.svg)

</details>

## Common pitfalls
<!-- bite: 4fce144a-0b11-4e64-986b-ca9f0f0b55f5 -->

1. **Giving an event a duration.** Events are instants. Only activities take time.
2. **Drawing an arrow for every pair that happen in sequence.** Only draw an arrow from an activity's *immediate* predecessors. F waits for D and E, not for A as well.
3. **Event numbers going backwards.** In AOA, number so every arrow goes from a smaller to a larger number; it makes the passes in [[planning-and-scheduling/16-critical-path-method-3|lesson 16]] much easier.
4. **Adding parallel branches together.** B ($2$ days) and C ($1$ day) both follow A, but they run side by side; the path through B is not $3 + 2 + 1$ days of waiting. Sum along one chain at a time, as in worked example 1 of [[planning-and-scheduling/08-network-diagrams-1|lesson 08]].
5. **Naming an AOA activity by its letter in a table.** AOA tables use the event pair — B is activity 2-3 — because the passes are computed event by event (worked example 1).
6. **Hanging every activity off Start.** Only activities with no predecessor leave Start; the rest enter from their predecessors' boxes. A Start with eight arrows says nothing about order.

## Limits: what a network diagram does not yet say
<!-- bite: fed726fd-891c-4770-a80e-6919a93ea430 -->

- **Every arrow here means finish-then-start.** That is the only logic AOA can draw, and the plain meaning in these first AON pictures. Jobs that may start before their predecessor finishes need the precedence relationships of [[planning-and-scheduling/12-precedence-relationships-1|lesson 12]] and [[planning-and-scheduling/13-precedence-relationships-2|lesson 13]].
- **A path sum is not yet a schedule.** Worked examples find the longest chain, but they do not compute earliest and latest times, float, or which activities may slip. That calculation is the critical path method, [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] to [[planning-and-scheduling/18-critical-path-method-5|lesson 18]].
- **Logic says nothing about workers.** A network can show two activities running side by side before anyone asks whether one crew can do both. Fitting the plan to real resources is part 7, and it can lengthen the project the network promised.

## Check your understanding
<!-- bite: da0f2428-50da-4dcd-87b4-5900178d6a15 -->

Try each one before you open the answer. Every question carries its own project.

1. <!-- q: mcq id="2c8e4f71" -->
   In an activity-on-arrow diagram, what does a circle stand for?

   - [ ] An activity
   - [x] An event, the instant an activity starts or ends
   - [ ] A dummy activity
   - [ ] A resource

   <details><summary>Answer</summary>

   An event. In AOA the arrows are the activities.

   </details>

2. <!-- q: open id="b3f89d16" -->
   Give two differences between AOA and AON.

   <details><summary>Answer</summary>

   Any two: AOA draws an activity as an arrow and AON as a node (box); AOA uses circles as events and names activities by event pairs, AON's arrows only show dependency; AOA often needs dummy activities, AON never does; AOA shows only finish-to-start logic, AON can show all four precedence relationships.

   </details>

3. <!-- q: gap id="bd140b49" answers="3-6" -->
   In an AOA diagram an activity leaves event 3 and enters event 6. The activity is named ___.

   <details><summary>Answer</summary>

   **3-6**. An AOA activity takes the numbers of the events its arrow joins, tail first.

   </details>

4. <!-- q: exact id="e3ddd358" answer="10" -->
   An AOA network has activities 1-2 = 4, 2-3 = 2, 2-4 = 5, 3-5 = 3 and 4-5 = 1 (days). What is the length, in days, of the longest path from event 1 to event 5?

   <details><summary>Answer</summary>

   Path 1-2-3-5 is $4 + 2 + 3 = 9$ days. Path 1-2-4-5 is $4 + 5 + 1 = \mathbf{10}$ **days**. The longest path is 10 days.

   </details>

## Before moving on
<!-- bite: cb0521db-2093-4d04-93e0-45b530f155e5 -->

You can draw a project as arrows, name each activity by its events, and say how the two methods differ. **Next:** [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3: Dummy Activities]], because some arrow diagrams can't show the right logic without zero-time arrows.

## Related
<!-- bite: cd9358da-dc26-46ab-8afc-b1e4467c12b6 -->

- Previous: [[planning-and-scheduling/08-network-diagrams-1|08 — Network Diagrams 1]] — the same fence drawn as boxes.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[operations-research/06-network-models|Network Models]]: shortest paths, flows and the critical path from the operations research side.

## About this lesson
<!-- bite: ed08bf6a-e4eb-44e0-b91f-112faa34d4e2 -->

**Level:** Beginner. **Covers:** activity on arrow (the arrow diagramming method), naming activities by event pairs, path lengths summed along arrows, the differences between AOA and AON, common drawing mistakes, and what a network diagram does not yet say.

**Where it sits:** in part 3 (network diagrams). Part 2 of 3 on network diagrams.

**Source:** the author's own SSG 513 study notes, section 3, and Class Exercise 2. The diagrams come from `scripts/diagrams/planning_scheduling.py`. Split from Network Diagrams 1 on 2026-12-16; its sections keep their bite ids and its quiz questions keep their ids, with one new path-length question added. The lesson exercise is Class Exercise 1 (AOA half); its picture is checked by `class_exercises()` in the same script.
