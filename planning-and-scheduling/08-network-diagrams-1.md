---
id: bba382db-f7b2-47c1-8f85-d5ae54a51f9c
---

# Network Diagrams 1: Activities, Events and Activity on Node

**A network diagram is a picture of a project's activities joined in the order they must happen, showing who waits for whom.**

## Before you start
<!-- bite: cf6d110c-fddb-4abc-b9ac-bd521ce23813 -->

You should have read [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]].

After this lesson you will be able to:

1. define activity, event, predecessor, successor, path and critical path;
2. draw a small project as an activity-on-node (AON) diagram;
3. read the seven fields of a full AON box;
4. add up the length of every path and find the longest.

## What a network diagram is
<!-- bite: b115aa97-4225-4cd2-b056-1d4d1afdf355 -->

Your fence list says eight jobs but not their order — how do you draw who must wait for whom, and which chain of waits decides the finish?

The WBS gave us the fence's eight activities, but a list says nothing about order. You can't erect the fence before the wood is bought, and you can't paint it before it's up. The network diagram adds the order. Each activity is connected to the ones it must wait for, so the whole project becomes a picture of who waits for whom.

## Think of it like this
<!-- bite: e683016c-b28a-428c-86b5-9be178dcd235 -->

Think of a travel map pinned in an airport. Each city is a point on the map, and each route line is a flight you can connect onto. Following lines from your city, through connections, to your destination shows every way the journey can go — and the longest chain of flights is the one that decides when you can possibly arrive.

A network diagram is that travel map for a project: activities are the legs, arrows are the connections, and the longest chain of activities decides how long the project takes.

**Where the analogy stops working.** On a travel map, edges are flights that exist whether you take them or not. In a network, an arrow is a rule — "this must finish before that starts" — and an activity with two arrows in waits for both legs to land, not just the one you arrived on.

## The fence's activities and what they wait for
<!-- bite: 56132517-09a7-42a2-8419-63c943919abf -->

Every network question starts from a table like this one.

Here is the fence again, now with what each activity must wait for (its **predecessors**) and its duration in days. This table is the starting point for every network question.

1. **A Dig holes**: 3 days, no predecessor.
2. **B Buy wood**: 2 days, after A.
3. **C Buy gate**: 1 day, after A.
4. **D Erect fence**: 3 days, after B.
5. **E Buy paint**: 1 day, after C.
6. **F Erect gate**: 1 day, after D and E.
7. **G Paint fence**: 2 days, after F.
8. **H Paint gate**: 1 day, after G.

## Terms used in network diagrams
<!-- bite: 20ac8250-d132-4e21-b65c-82b8f004f09d -->

1. **Activity**: This is a piece of work that takes time, like "dig holes".
2. **Event**: This is a single instant that marks the start or the end of an activity. It takes no time at all. "The holes are dug" is an event.
3. **Predecessor**: This is an activity that must finish before another can start. A is the predecessor of B.
4. **Successor**: This is an activity that follows once its predecessor finishes. B is a successor of A, and A has two successors, B and C.
5. **Path**: This is a chain of activities from the start of the project to its end, following the arrows.
6. **Critical path**: This is the longest path. Its length is how long the whole project takes, as [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] shows.

## Drawing it as activity on node
<!-- bite: dfd84229-35dc-4510-ba90-6b479d8c4228 -->

In **activity on node** (AON), also known as the **precedence diagramming method** (PDM), each activity is a box, and arrows show only "this must wait for that".

![The fence and gate as an activity-on-node diagram: Start leads to A Dig holes 3, which leads to B Buy wood 2 and C Buy gate 1; B leads to D Erect fence 3; C leads to E Buy paint 1; D and E both lead to F Erect gate 1, then G Paint fence 2, H Paint gate 1 and End](images/ps-aon-fence.svg)

To draw one: put a box for each activity, then draw an arrow into it from each of its predecessors. Activities with no predecessor hang off a Start box; activities nothing waits for lead to an End box.

## The full box on an activity-on-node diagram
<!-- bite: 6d642d41-3dde-4558-968d-38e092476558 -->

A full activity-on-node box keeps the same seven fields in the same places, so it reads at a glance:

1. **Earliest start (ES)**, top-left: the soonest the activity can begin.
2. **Duration**, top-middle: the days the activity takes.
3. **Earliest finish (EF)**, top-right: the soonest it can end, its ES plus its duration.
4. **Description**, the whole middle row: the activity's name or its WBS reference.
5. **Latest start (LS)**, bottom-left: the latest it can begin without delaying the project.
6. **Float**, also known as **slack**, bottom-middle: how long the activity can slip without delaying the project, its LS minus its ES.
7. **Latest finish (LF)**, bottom-right: the latest it can end without delaying the project.

On the fence, C Buy gate takes $1$ day. Its earliest start is $3$, so $EF = 3 + 1 = 4$. Its latest start is $6$ and its latest finish is $7$, giving float $6 - 3 = 3$ days, checked by $7 - 4 = 3$:

| ES $3$ | $1$ day | EF $4$ |
|---|---|---|
|  | C Buy gate |  |
| LS $6$ | float $3$ | LF $7$ |

Top row earliest times, middle row names the work, bottom row latest times with the room to slip between them.

## The fence drawn in full boxes
<!-- bite: 375c9513-1cd8-4189-bd1f-6f2b0e73ddc7 -->

Put a full box on every activity and join them with the same arrows as before, and the whole fence reads in one picture:

![The fence network with every activity as a full box of ES, duration and EF on top, the name across the middle, and LS, float and LF below: A 0 3 3 float 0; B 3 2 5 float 0; C 3 1 4 float 3, LS 6 LF 7; D 5 3 8 float 0; E 4 1 5 float 3, LS 7 LF 8; F 8 1 9; G 9 2 11; H 11 1 12; the orange chain A, B, D, F, G, H has float 0 and ends on day 12](images/ps-aon-fence-boxes.svg)

The orange boxes have float $0$: any delay to them delays the whole fence. C and E, in blue, each have $3$ days to spare. Each arrow carries one box's earliest finish into the next box's earliest start, so F starts on day $8$, after the later of D (day $8$) and E (day $5$). [[planning-and-scheduling/14-critical-path-method-1|Lesson 14]] to [[planning-and-scheduling/16-critical-path-method-3|lesson 16]] show how every number is worked out; for now, read the boxes.

## Worked example 1: the fence paths in boxes (AON)
<!-- bite: 60beed4f-257c-4747-b3d2-4a4305be017e -->

**The rule in words.** The length of a path is the sum of the durations of the activities on that chain, from the start of the project to its end.

**Formula.** For a path through activities with durations $d_1, d_2, \dots, d_k$, the path length is $L = d_1 + d_2 + \dots + d_k$.

**Knowns:** the fence table above — A $3$ days, B $2$, C $1$, D $3$, E $1$, F $1$, G $2$, H $1$, with B and C after A, D after B, E after C, F after D and E, G after F, H after G.

**Want:** every start-to-finish path length, and the longest $=$ ?

## Worked example 1 continued: adding the chains
<!-- bite: bf05e9cb-1fb7-4334-9368-1bc4b03695c0 -->

| Path | Working | Length |
|---|---|---|
| A-B-D-F-G-H | $3 + 2 + 3 + 1 + 2 + 1$ | $\mathbf{12}$ days |
| A-C-E-F-G-H | $3 + 1 + 1 + 1 + 2 + 1$ | $9$ days |

![The fence and gate as an activity-on-node diagram: Start leads to A Dig holes 3, which leads to B Buy wood 2 and C Buy gate 1; B leads to D Erect fence 3; C leads to E Buy paint 1; D and E both lead to F Erect gate 1, then G Paint fence 2, H Paint gate 1 and End](images/ps-aon-fence.svg)

The longest path is $\mathbf{12}$ **days**. That longest path is the critical path, and [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] will show why no shorter total can be the project's length: the 12-day chain must happen in that order, whatever else runs alongside it.

## Worked example 2: a small project with two rivals
<!-- bite: 78c2420b-3b60-4951-9e20-45de3c282c95 -->

**The rule in words.** List every chain from the first activity to the last, sum each one, and keep the largest.

**Knowns:** P takes $2$ days with no predecessor. Q takes $3$ days after P. R takes $5$ days after P. T takes $2$ days after both Q and R.

**Want:** both path lengths, and the longest $=$ ?

## Worked example 2 continued: the two rivals added
<!-- bite: 65b4fc9d-ed85-4abb-a1de-27aceef341a7 -->

| Path | Working | Length |
|---|---|---|
| P-Q-T | $2 + 3 + 2$ | $7$ days |
| P-R-T | $2 + 5 + 2$ | $\mathbf{9}$ days |

![An activity-on-node diagram: Start leads to P 2 days; P leads to Q 3 days and R 5 days; Q and R both lead to T 2 days, which leads to End, and the lower route through R is the longer of the two](images/ps-aon-pqrs.svg)

The longest path is $\mathbf{9}$ **days**, through R. T has two arrows in — one from Q and one from R — because T waits for both, and only for its immediate predecessors.

## Lesson exercise: draw seven activities in boxes
<!-- bite: d68a0a04-80c2-45b6-9979-2a4d3df4fd6e -->

Draw this project as an activity-on-node diagram before you open the answer. A and B have no predecessor. C comes after A, D after B, E after D, F after C, and G after both E and F.

<details><summary>Check</summary>

A and B both hang off Start. Two chains run side by side, A-C-F and B-D-E, and they meet at G, which has two arrows in. G leads to End.

![Class Exercise 1 as activity on node: Start leads to A and B; A to C to F; B to D to E; E and F both lead to G, then End](images/ps-cx1-aon.svg)

</details>

## Check your understanding
<!-- bite: 43abb303-0622-4e86-8313-6e860fa8d067 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9a1d6b3e" -->
   A project has: P (no predecessor), Q after P, R after P, S after Q and R. In an AON diagram, how many arrows go into S?

   - [ ] 1
   - [x] 2
   - [ ] 3
   - [ ] 0

   <details><summary>Answer</summary>

   2: one from Q and one from R, its two immediate predecessors. No arrow comes from P, because P is only an indirect predecessor.

   </details>

2. <!-- q: gap id="d4b70e29" answers="precedence diagramming method|precedence diagramming|PDM" -->
   Activity on node is also called the ___.

   <details><summary>Answer</summary>

   The precedence diagramming method (PDM).

   </details>

3. <!-- q: sketch id="7e05c3a8" -->
   Draw the AON diagram for this project: K 2 days (no predecessor), L 4 days (after K), M 3 days (after K), N 1 day (after L), O 2 days (after M and N).

   <details><summary>Answer</summary>

   ![An activity-on-node diagram: Start leads to K 2; K leads to L 4 and M 3; L leads to N 1; M and N both lead to O 2, which leads to End](images/ps-aon-quiz.svg)

   What to check:
   - one box per activity, with its duration;
   - K's arrows going to both L and M;
   - O receiving arrows from both M and N, and nothing else;
   - a Start and an End, so the diagram has one beginning and one finish.

   </details>

## Check your understanding: worked problems
<!-- bite: 79a2499d-3f3a-413b-818c-eeba5a746188 -->

Work each one out on paper first, then type your answer. Every question carries its own project.

1. <!-- q: exact id="9961a713" answer="7" -->
   A project has: A, 2 days, no predecessor; B, 3 days, after A; C, 4 days, after A; D, 1 day, after B and C. What is the length, in days, of the longest start-to-finish path?

   <details><summary>Answer</summary>

   Path A-B-D is $2 + 3 + 1 = 6$ days. Path A-C-D is $2 + 4 + 1 = \mathbf{7}$ **days**. The longest path is 7 days.

   </details>

2. <!-- q: exact id="65913002" answer="3" -->
   In an AON diagram, activity Z has three immediate predecessors, P, Q and R. How many arrows go into Z?

   <details><summary>Answer</summary>

   **3** arrows: one from each immediate predecessor. No arrow comes from anything earlier than P, Q and R.

   </details>

3. <!-- q: exact id="62572328" answer="1" -->
   A project has: A, 2 days, no predecessor; B, 3 days, after A; C, 4 days, after A; D, 1 day, after B and C. How many days longer is the longest path than the shorter path?

   <details><summary>Answer</summary>

   The paths are $2 + 3 + 1 = 6$ days and $2 + 4 + 1 = 7$ days. Difference: $7 - 6 = \mathbf{1}$ day.

   </details>

## Before moving on
<!-- bite: 0f0f4db1-0d89-4078-ac2d-85226801a860 -->

You can define the terms, draw a project as boxes, read a full box and find the longest path. **Next:** [[planning-and-scheduling/09-network-diagrams-2|09 — Network Diagrams 2: Activity on Arrow and the Two Methods Compared]], because the same project can also be drawn with each activity as an arrow, and the critical path method runs on both kinds of picture.

## Related
<!-- bite: f19b7b07-0999-4096-b809-c64f761734d0 -->

- Previous: [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]] — planning the near work in detail before putting it in order here.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[operations-research/06-network-models|Network Models]]: shortest paths, flows and the critical path from the operations research side.

## About this lesson
<!-- bite: e974063b-c0cf-4c05-86d3-e9ace0ecf31e -->

**Level:** Beginner. **Covers:** activity, event, predecessor, successor, path and critical path, the fence drawn as an activity-on-node diagram, the seven fields of a full box, and path lengths summed in two worked examples.

**Where it sits:** in part 3 (network diagrams). Part 1 of 3 on network diagrams.

**Source:** the author's own SSG 513 study notes, section 3, and Class Exercise 2. The diagrams come from `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, three path-length worked examples (the fence in boxes and in arrows, and a small two-rival project) with every sum asserted in the diagram script, pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged. Split on 2026-12-16: activity on arrow and the comparison of the two methods moved to Network Diagrams 2. The lesson exercise is Class Exercise 1 (AON half); its picture is checked by `class_exercises()` in the same script.
