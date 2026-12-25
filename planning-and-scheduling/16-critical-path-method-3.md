---
id: 94f3def5-7e4c-4ffa-8647-41d5e63adfdc
---

# Critical Path Method 3: Arrow Diagrams and Event Times

**On an arrow diagram the passes are run on the events: each event gets an earliest and a latest time, and each activity's times are read off the events at its two ends.**

## Before you start
<!-- bite: 21fcf67b-2836-40ee-89ba-11955cd63ac2 -->

You should have read [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]] and [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3]].

After this lesson you will be able to:

1. find the earliest and latest time of every event in an arrow diagram;
2. read each activity's ES, EF, LS, LF and float from its events;
3. find the critical path of an arrow diagram, dummies included.

## What changes on an arrow diagram
<!-- bite: 2233becb-d4a1-4be9-afaf-742d8780a991 -->

On a box diagram the times live on the boxes — on an arrow diagram, where do they live, and how do you read an activity's times off?

Last lesson the times lived on the boxes. On an arrow diagram the activities are arrows, and the circles are events, instants with no duration. So the passes are run on the events instead. The ideas are exactly the same; only the bookkeeping moves.

1. **Earliest event time**: This is the soonest an event can happen, meaning the soonest every arrow coming into it can be finished.
2. **Latest event time**: This is the latest an event can happen without delaying the project, meaning late enough that every arrow leaving it can still finish on time.

## Think of it like this
<!-- bite: d965af34-dcf1-4765-a137-9761f3931117 -->

Think of a train timetable printed for a whole line. Each station has two numbers that matter: the earliest any train can possibly reach it, working forwards from the first departure, and the latest it can be reached while every onward connection still works, working backwards from the final arrival. A train's own timing is then read off its two stations: it cannot leave before its start station's earliest time, and must arrive by its end station's latest time.

**Where the analogy stops working.** Trains on a line mostly follow one path; an arrow network branches and merges, so an event's earliest time is the *largest* arrival into it and its latest time the *smallest* departure requirement out of it. And the timetable has dummy connections — arrows carrying logic but no travel — which still pass times through unchanged.

## Terms used in arrow-diagram CPM
<!-- bite: 920c3703-34ff-414e-9ccf-e8011676c6cd -->

1. **Earliest event time**: This is the soonest an event can happen, the largest of (tail event's earliest time + duration) over all arrows entering it. The first event is at $0$.
2. **Latest event time**: This is the latest an event can happen without delaying the project, the smallest of (head event's latest time − duration) over all arrows leaving it. The last event's latest time is the project time.
3. **Tail event**: This is the event where an activity's arrow starts. The activity's ES comes from its tail event's earliest time.
4. **Head event**: This is the event where an activity's arrow ends. The activity's LF comes from its head event's latest time.
5. **Event float**: This is the gap between an event's latest and earliest times. An event on the critical path has none.

## CPM on arrow diagrams, on one page
<!-- bite: 4f99ca76-e009-437e-b764-e38f5b151aaf -->

The times now sit on the **events** (circles), and the activities read them off.

1. **Forward pass:** the first event is at $0$. Each event's earliest time is the **largest** of (tail event's earliest time $+ t$) over the arrows coming in.
2. **Backward pass:** the last event's latest time is the project time. Each event's latest time is the **smallest** of (head event's latest time $- t$) over the arrows going out.
3. **Each activity** from event i to event j: $ES$ = earliest time of i, $EF = ES + t$; $LF$ = latest time of j, $LS = LF - t$; float $= LS - ES$.
4. **Critical path:** the arrows with float $0$.

**Shortcuts and traps:** a dummy is an arrow with $t = 0$, passed through like any other. Critical events have equal earliest and latest times, but an arrow between two critical events can still have float, so check the arrow itself.

## Worked example 1: Craneburg, both passes on the events
<!-- bite: e86ea691-15f3-4cb2-8c9a-d31be2169761 -->

**Formula.** Forward: each event's earliest time is the largest arrival (tail earliest time + duration) over arrows entering it. Backward: each event's latest time is the smallest requirement (head latest time − duration) over arrows leaving it. Then $ES$ comes from the tail, $LF$ from the head, and $\text{Float} = LS - ES$.

**Knowns:** the fourteen Craneburg arrows with durations listed below, including the $1$-$2$ dummy of duration $0$.

**Want:** every event time, every activity's float, the project time and the critical path $=$ ?

## The worked example: Craneburg
<!-- bite: b383aa0d-ada0-4b20-aaec-bd6b235c3d85 -->

The 2023/24 paper (Question 3c) gives this arrow network. The arrows, with durations in days:

1-2 = 0 (a dummy), 1-3 = 11, 1-4 = 6, 2-4 = 5, 3-5 = 7, 3-6 = 5, 4-6 = 9, 4-7 = 10, 4-8 = 12, 5-6 = 2, 6-8 = 8, 6-9 = 12, 7-8 = 4, 8-9 = 8.

![The Craneburg arrow network with nine events, each labelled with its earliest and latest time: event 1 0 and 0, event 2 0 and 6, event 3 11 and 11, event 4 6 and 11, event 5 18 and 18, event 6 20 and 20, event 7 16 and 24, event 8 28 and 28, event 9 36 and 36; the critical path 1, 3, 5, 6, 8, 9 is drawn in orange and the dummy 1-2 is dashed](images/ps-aoa-craneburg.svg)

## The forward pass on events
<!-- bite: e21129f6-0ccf-42e5-9f25-c161c259c9c7 -->

Go event by event, in number order.

1. **Event 1**: 0.
2. **Event 2**: only the dummy 1-2 comes in: 0 + 0 = **0**.
3. **Event 3**: only 1-3: 0 + 11 = **11**.
4. **Event 4**: 1-4 gives 0 + 6 = 6, and 2-4 gives 0 + 5 = 5. Largest: **6**.
5. **Event 5**: 3-5 gives 11 + 7 = **18**.
6. **Event 6**: 3-6 gives 16, 4-6 gives 15, 5-6 gives 20. Largest: **20**.
7. **Event 7**: 4-7 gives 6 + 10 = **16**.
8. **Event 8**: 4-8 gives 18, 6-8 gives 28, 7-8 gives 20. Largest: **28**.
9. **Event 9**: 6-9 gives 32, 8-9 gives 36. Largest: **36**.

The project takes **36 days**.

## The backward pass on events
<!-- bite: 1f1ddbce-839b-4972-b8b9-7cbb73b24365 -->

Now right to left, starting with event 9 at 36. Predict event 6 before reading: it has two arrows going out.

1. **Event 9**: 36.
2. **Event 8**: 8-9 gives 36 − 8 = **28**.
3. **Event 7**: 7-8 gives 28 − 4 = **24**.
4. **Event 6**: 6-8 gives 28 − 8 = 20, and 6-9 gives 36 − 12 = 24. Smallest: **20**.
5. **Event 5**: 5-6 gives 20 − 2 = **18**.
6. **Event 4**: 4-6 gives 11, 4-7 gives 14, 4-8 gives 16. Smallest: **11**.
7. **Event 3**: 3-5 gives 11, 3-6 gives 15. Smallest: **11**.
8. **Event 2**: 2-4 gives 11 − 5 = **6**.
9. **Event 1**: 1-2 gives 6, 1-3 gives 0, 1-4 gives 5. Smallest: **0**.

## Reading off the activities
<!-- bite: 9e5bb6af-6484-481a-8052-06824d6d6998 -->

Each activity takes ES from its tail event's earliest time and LF from its head event's latest time.

## Reading off the activities continued: the Craneburg table
<!-- bite: f4798cbd-2683-4271-b32f-7e3a758c151e -->

| Activity | t | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- |
| 1-2 (dummy) | 0 | 0 | 0 | 6 | 6 | 6 |
| 1-3 | 11 | 0 | 11 | 0 | 11 | 0 |
| 1-4 | 6 | 0 | 6 | 5 | 11 | 5 |
| 2-4 | 5 | 0 | 5 | 6 | 11 | 6 |
| 3-5 | 7 | 11 | 18 | 11 | 18 | 0 |
| 3-6 | 5 | 11 | 16 | 15 | 20 | 4 |
| 4-6 | 9 | 6 | 15 | 11 | 20 | 5 |
| 4-7 | 10 | 6 | 16 | 14 | 24 | 8 |
| 4-8 | 12 | 6 | 18 | 16 | 28 | 10 |
| 5-6 | 2 | 18 | 20 | 18 | 20 | 0 |
| 6-8 | 8 | 20 | 28 | 20 | 28 | 0 |
| 6-9 | 12 | 20 | 32 | 24 | 36 | 4 |
| 7-8 | 4 | 16 | 20 | 24 | 28 | 8 |
| 8-9 | 8 | 28 | 36 | 28 | 36 | 0 |

## The critical path of Craneburg
<!-- bite: 6f92ac36-4451-4ef8-aa3d-5482b88c7dcd -->

The float column picks out the critical path.

The zero-float activities give the critical path **1-3-5-6-8-9**: 11 + 7 + 2 + 8 + 8 = 36 days.

## A quick check: critical events
<!-- bite: 14a26719-7ca3-4471-99bd-180f510923b3 -->

On the critical path, every event has its earliest time equal to its latest time (events 1, 3, 5, 6, 8 and 9 here). That's a fast way to spot the path on a diagram. But be careful: equal times at both ends of an arrow are necessary, not enough. Arrow 3-6 joins two critical events (3 and 6) yet has 4 days of float, because 11 + 5 = 16 falls short of 20. Always check float = 0 for the arrow itself.

The next lesson practises the same method on smaller networks, one with a dummy in the middle and one with a short arrow like 3-6.

## Check your understanding
<!-- bite: 846ea621-1ab2-4a44-ab40-a559235545a5 -->

Try each one before you open the answer.

1. <!-- q: exact id="2d9f6b81" answer="12" -->
   An arrow network has activities 1-2 = 4, 1-3 = 6, 2-3 = 0 (dummy), 2-4 = 5, 3-4 = 2, 4-5 = 3 (days). How long does the project take?

   <details><summary>Answer</summary>

   12 days. Event 2 at 4; event 3 at max(6, 4 + 0) = 6; event 4 at max(4 + 5, 6 + 2) = 9; event 5 at 12.

   </details>

2. <!-- q: exact id="a64c0e93" answer="7" -->
   An arrow network has activities 1-2 = 4, 1-3 = 6, 2-3 = 0 (dummy), 2-4 = 5, 3-4 = 2, 4-5 = 3 (days). What is the latest time of event 3?

   <details><summary>Answer</summary>

   7. Backwards: event 5 at 12, event 4 at 9, and event 3 at 9 − 2 = 7.

   </details>

3. <!-- q: exact id="f08b3d27" answer="1" -->
   An arrow network has activities 1-2 = 4, 1-3 = 6, 2-3 = 0 (dummy), 2-4 = 5, 3-4 = 2, 4-5 = 3 (days). What is the float of activity 1-3?

   <details><summary>Answer</summary>

   1 day. ES = 0 (event 1), LF = 7 (event 3's latest time), so LS = 7 − 6 = 1 and float = 1 − 0 = 1.

   </details>

4. <!-- q: mcq id="5b7e2c40" -->
   In an arrow diagram, where does an activity's earliest start come from?

   - [x] The earliest time of its tail event, where the arrow starts
   - [ ] The earliest time of its head event, where the arrow ends
   - [ ] The latest time of its tail event
   - [ ] The sum of all durations before it

   <details><summary>Answer</summary>

   The tail event's earliest time. LF comes from the head event's latest time.

   </details>

5. <!-- q: open id="c93a1f6e" -->
   An arrow joins two events whose earliest and latest times are equal. Must that arrow be critical? Explain.

   <details><summary>Answer</summary>

   No. Equal times at both ends are necessary but not enough. The arrow is critical only if its tail's earliest time plus its duration equals its head's latest time, which means float zero. A short arrow between two critical events, like 3-6 in Craneburg, can have float.

   </details>

## Before moving on
<!-- bite: 6263b461-1ab8-4730-8519-b80715ed596c -->

You can run both passes on events and read off every activity's times and float. **Next:** [[planning-and-scheduling/17-critical-path-method-4|17 — Critical Path Method 4: Arrow-Diagram Practice With Dummies and Short Arrows]], because a dummy left out of a pass and a short arrow between critical events are where event-time answers most often go wrong.

## Related
<!-- bite: 568fd088-7ec3-48f5-84a1-7d17c5dcc98d -->

- Previous: [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]] — the same passes with times on the boxes.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 6d654aa8-d60c-471a-828d-d1295e9e1e5a -->

**Level:** Intermediate. **Covers:** earliest and latest event times, reading activity times from events, and the critical path of an arrow diagram, worked through on the Craneburg network.

**Where it sits:** in part 4 (the critical path method). Part 3 of 5 on CPM.

**Source:** the author's own SSG 513 study notes, section 4 and section 9.2 (the 2023/24 Craneburg network). The diagram comes from `scripts/diagrams/planning_scheduling.py`, which also checks every event time. Brought to standard on 2026-12-13: an everyday picture, a terms list, Craneburg labelled as worked example 1 with its activities table split into its own bite, two further asserted arrow-network examples (one pictured), pitfalls extended from three to six, a limits section, and a worked-problems set including a sketch. Existing quiz ids are unchanged. Split on 2026-12-16: the two smaller worked examples, pitfalls, limits and worked problems moved to Critical Path Method 4.
