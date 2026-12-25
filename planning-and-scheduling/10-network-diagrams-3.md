---
id: a28c69d2-681e-4107-922e-34c3191747c1
---

# Network Diagrams 3: Dummy Activities

**A dummy activity is a dashed arrow in an arrow diagram that takes no time, workers or money, added only to keep activity names unique or to show a dependency correctly.**

## Before you start
<!-- bite: d8c094da-b8af-448b-90fa-7b44be0af74d -->

You should have read [[planning-and-scheduling/09-network-diagrams-2|09 — Network Diagrams 2]].

After this lesson you will be able to:

1. say the two reasons a dummy is needed;
2. add a dummy to give two activities their own event pairs;
3. add a dummy to show a dependency that ordinary arrows can't;
4. treat a dummy correctly in a calculation.

## What a dummy activity is
<!-- bite: ec9a4dc2-f1fb-44e6-a370-1287f90d5ce6 -->

Two different jobs both run from event 2 to event 3, so both would be called "activity 2-3" — how do you draw them without inventing work that takes no time?

The fence drew cleanly as arrows. But arrow diagrams have a weakness: an activity is named by its two events, and an event means "everything coming in is finished". Sometimes those two rules force a picture that says something false, or that gives two activities the same name. A dummy fixes that.

A dummy is drawn as a dashed arrow. Its duration is **zero**, and it uses no workers and no money. It is not real work; it is a piece of logic.

Two reasons to add one:

1. **Uniqueness**: two activities would otherwise have the same start and end events.
2. **Logic**: a dependency can't be shown correctly with real arrows alone.

## Think of it like this
<!-- bite: 8e11b999-6aaf-462a-a846-ae12292cf86e -->

Think of a railway timetable. Two different trains cannot both be printed as "Train 2–3", or nobody can tell the passengers which one is which. But the timetable also has connections that are not trains at all: a note saying the 2–3 service feeds into the platform where the next train leaves. That note takes no travel time; it only carries the connection.

A dummy is that timetable note drawn as an arrow. It gives activities unique names, or carries a "must also wait for this" message from one event to another, without pretending anybody does work on it.

**Where the analogy stops working.** A timetable note is read by people; a dummy is computed with. In the forward pass it carries an event's earliest time across unchanged, so it can sit on the critical path while still taking zero days — there is no walking along it, only time passing through it.

## Terms used with dummy activities
<!-- bite: f88e85a9-1b8b-496f-a6e6-128fef183448 -->

1. **Dummy activity**: This is a dashed arrow of zero duration that uses no resources. It exists only to keep an AOA diagram's logic and names correct. It is also called a dummy arrow.
2. **Event pair**: This is the two event numbers that name an AOA activity, tail first, such as activity 2-4 leaving event 2 and entering event 4.
3. **Merge event**: This is an event with more than one arrow entering it. Every activity leaving a merge event waits for everything that entered, which is exactly why dummies can change logic.
4. **Uniqueness dummy**: This is a dummy added only so two activities stop sharing one event pair. It changes names, not logic.
5. **Logic dummy**: This is a dummy added only so a dependency is shown correctly. It changes what the arrows say, without adding work.

## Reason 1: giving each activity its own pair
<!-- bite: a728d706-b58d-4b13-a138-434e185e48b4 -->

Say buying the wood (B) and buying the gate (C) both start when the holes are dug (event 2), and both must finish before building starts (event 3). Drawn directly, B and C would both be "activity 2-3". Two different activities with the same name breaks every table and calculation that follows.

The fix: let C end at its own new event, then add a dummy from that event to the merge point.

![Two ways to draw B and C: the wrong drawing, boxed in red, has B and C both running from event 2 to event 3 so both would be called 2-3, while the right drawing, boxed in green, has B running 2 to 4, C running 2 to 3 and a dashed dummy running from 3 to 4, so B is 2-4, C is 2-3 and the dummy is 3-4](images/ps-dummy-unique.svg)

Now B is 2-4, C is 2-3, and the dummy 3-4 carries the message "C must also be finished before event 4". The logic hasn't changed; only the names have.

## Reason 2: showing logic arrows can't
<!-- bite: 19f7eb2a-dd7c-486b-b686-db5e6dda7db0 -->

Here is the classic case. Four activities:

1. **P** and **Q** both start the project.
2. **R** needs only P to be finished.
3. **S** needs both P and Q to be finished.

If P and Q both ended at the same event, R would be forced to wait for Q too, which is false. So P and Q end at separate events, and a dummy from P's end event to S's start event says "S also waits for P".

![P runs from event 1 to event 2 and Q from event 1 to event 3, R leaves event 2, a dashed dummy runs from event 2 to event 3 and S leaves event 3, so R waits only for P while S waits for both P and Q](images/ps-dummy-logic.svg)

## Reading the dummy in the picture
<!-- bite: 7274f77a-80c3-4c3f-a563-7ad0c980e2a7 -->

Follow each activity back to the event it leaves, and the logic comes out right.

Read it: R leaves event 2, so it waits only for P. S leaves event 3, which has two arrows in (Q, and the dummy from P), so it waits for both. Exactly the logic we wanted.

## Dummies in the calculation
<!-- bite: b9c9e867-2de4-472a-ba7c-43cb4a4ea22b -->

Treat a dummy as an activity of duration 0 and do everything else as normal. It passes time from one event to another unchanged.

A dummy can lie on the critical path. In Assignment 1 Q1 (an arrow diagram, events 0 to 6) the dummy 1-2 has zero duration, so both 0-1-4-6 and 0-1-2-4-6 are critical at 19 days. In the 2024/25 refinery question, three of the lettered "activities" (H, J and R) are really dummies of zero duration.

Exam papers sometimes show a dummy's duration as "-". Read that as 0, and say so in your answer.

With the drawing settled, the next question is *why* one activity has to wait for another. There are four kinds of reason, and that's the next lesson.

## Worked example 1: uniqueness, with durations attached
<!-- bite: 5f4de123-1ee5-474c-8d91-fd456436f05e -->

**The rule in words.** Give one of the two same-named activities its own end event, then carry the other one's finish across to the merge event with a zero-time dummy. The merge event still waits for both.

**Knowns:** B and C both leave event 2. B is activity 2-4 and takes $5$ days. C is activity 2-3 and takes $3$ days. The dummy 3-4 takes $0$ days. Event 2 is reached at day $0$.

**Want:** the earliest time of event 4 $=$ ?

## Worked example 1 continued: the merge takes the later arrival
<!-- bite: 65b49b0c-feca-4f60-9de5-6527c8fab66f -->

| Event | How it is reached | Earliest time |
|---|---|---|
| Event 2 | Given | $0$ |
| Event 3 | C finishes: $0 + 3$ | $3$ |
| Event 4 via B | $0 + 5$ | $5$ |
| Event 4 via the dummy | $3 + 0$ | $3$ |
| **Event 4** | The later arrival, $\max(5, 3)$ | $\mathbf{5}$ days |

## Seeing worked example 1 continued
<!-- bite: dcd532b3-e61a-457b-b897-ce519fb39f6d -->

![Two ways to draw B and C: the wrong drawing, boxed in red, has B and C both running from event 2 to event 3 so both would be called 2-3, while the right drawing, boxed in green, has B running 2 to 4, C running 2 to 3 and a dashed dummy running from 3 to 4, so B is 2-4, C is 2-3 and the dummy is 3-4](images/ps-dummy-unique.svg)

B is now 2-4 and C is 2-3, so the names are unique, and event 4 still waits for both finishes. In numbers the dummy changed nothing: it carried day $3$ into a merge that B already reached later, at day $5$.

## Worked example 2: logic, who really waits for whom
<!-- bite: 197dd63c-ad50-48f0-91a6-c2274d9887a7 -->

**The test.** Read each activity back to the event it leaves, then list everything entering that event.

**Knowns:** P and Q start the project. R needs only P finished. S needs both P and Q finished.

**Want:** the events, the dummy, and each successor's waits $=$ ?

## Worked example 2 continued: reading the waits
<!-- bite: ab69175e-c266-4a52-88dd-8adca15528d4 -->

| Activity | Leaves event | Waits for |
|---|---|---|
| P | Event 1 | Nothing — it starts the project |
| Q | Event 1 | Nothing — it starts the project |
| R | Event 2, where only P enters | **P only** |
| S | Event 3, where Q and the dummy from event 2 enter | **P and Q** |

![P runs from event 1 to event 2 and Q from event 1 to event 3, R leaves event 2, a dashed dummy runs from event 2 to event 3 and S leaves event 3, so R waits only for P while S waits for both P and Q](images/ps-dummy-logic.svg)

Without the dummy, P and Q would have to share an end event, and R leaving that event would falsely wait for Q too. The dummy from event 2 to event 3 carries "P is also finished" into S's start, while R, leaving event 2, never sees it.

## Worked example 3: the same network, timed through the dummy
<!-- bite: ecd786b7-7dfc-4790-842e-1971084c1529 -->

**The rule in words.** An event's earliest time is the latest finish arriving into it, and a dummy arrives unchanged: its tail event's time plus $0$.

**Knowns:** P is activity 1-2 taking $4$ days. Q is 1-3 taking $6$ days. The dummy is 2-3 taking $0$ days. R is 2-4 taking $3$ days. S is 3-4 taking $2$ days. Event 1 is at day $0$.

**Want:** every event time, from the front $=$ ?

## Worked example 3 continued: event by event
<!-- bite: e6195cd9-7bdb-4438-bfbb-c254a9624a99 -->

| Event | Arrivals into it | Earliest time |
|---|---|---|
| Event 1 | — | $0$ |
| Event 2 | P: $0 + 4$ | $4$ |
| Event 3 | Q: $0 + 6$; dummy: $4 + 0$ | $\max(6, 4) = \mathbf{6}$ |
| Event 4 | R: $4 + 3 = 7$; S: $6 + 2 = 8$ | $\max(7, 8) = \mathbf{8}$ |

## Seeing worked example 3 continued
<!-- bite: d4c3a260-736b-4fff-bc28-5dad36bd6732 -->

![P 4 runs from event 1 to event 2, Q 6 from event 1 to event 3, a dummy of 0 runs dashed from event 2 to event 3, R 3 runs from event 2 to event 4 and S 2 from event 3 to event 4, and the event circles show times 0, 4, 6 and 8 so event 3 takes the later arrival, day 6 from Q, over the dummy's day 4](images/ps-dummy-times.svg)

Check it by paths: through R, $4 + 3 = 7$ days; through the dummy to S, $4 + 0 + 2 = 6$ days; through Q to S, $6 + 2 = \mathbf{8}$ **days**. The longest is 8, so this dummy is not on the longest path here — but it still had to be drawn and timed, because S's logic needs P's finish carried into event 3.

## Common pitfalls
<!-- bite: 2a6573ac-64d4-4bb1-b3ad-c3a1e431e7cd -->

1. **Giving a dummy a duration.** It is always 0.
2. **Using a dummy where none is needed.** Each extra dummy makes the diagram harder to read. Add one only for uniqueness or for logic.
3. **Pointing the dummy the wrong way.** The arrow points from the activity that must finish to the one that waits.
4. **Leaving dummies out of the forward pass.** They still carry an event's time across; skip them and the times are wrong.
5. **Assuming a dummy is never critical — or always is.** It takes no time, but a path through it can still be the longest one; in worked example 3 it is not, and in this lesson's Assignment 1 case a dummy path ties for critical at 19 days. Compute, do not guess.
6. **Fixing uniqueness by renaming boxes in your head.** Writing "B (2-3)" and "C (2-3)" in a table keeps the collision in every later calculation. The fix is a new event plus a dummy in the drawing (worked example 1).

## Limits: dummies are an arrow-diagram artefact
<!-- bite: d8d0087a-b4f3-477d-9735-a60a037113e2 -->

- **AON needs none.** Because AON draws activities as boxes and arrows only show dependency, no activity is ever named by two events, and any box can link to any other. Dummies exist only to rescue AOA's naming and merge rules.
- **A dummy adds logic, never work.** If a fix seems to add time, cost or a worker, it is not a dummy any more; it is a real activity and should be named and estimated as one.
- **Fewest dummies that work.** Every extra dashed arrow is one more thing a reader must trace. Add one only when uniqueness or logic truly fails without it.

## Check your understanding
<!-- bite: e44c47e9-acb4-4d15-befc-7c85a4abdc1f -->

Try each one before you open the answer.

1. <!-- q: exact id="6e1f9a40" answer="0" accept="zero" -->
   What is the duration of a dummy activity?

   <details><summary>Answer</summary>

   0. It takes no time and uses no resources.

   </details>

2. <!-- q: mcq id="c87b25d3" -->
   Why would an AON diagram never need a dummy?

   - [ ] AON diagrams can't show parallel activities
   - [x] In AON an activity is a box, so arrows only show dependency and no activity is named by its end points
   - [ ] AON diagrams have no critical path
   - [ ] AON only works for small projects

   <details><summary>Answer</summary>

   Dummies exist because AOA names activities by their events and uses events as merge points. AON draws activities as boxes and can link any box to any other directly.

   </details>

3. <!-- q: mcq id="41ad0e6b" -->
   Activities J and K both start at event 4 and both end at event 6. What is wrong, and what fixes it?

   - [ ] Nothing is wrong
   - [x] They would both be called 4-6; end one at a new event and add a dummy from it to event 6
   - [ ] One of them must be deleted
   - [ ] Give one of them a duration of zero

   <details><summary>Answer</summary>

   Two activities can't share an event pair. A new event plus a dummy gives each its own name without changing the logic.

   </details>

4. <!-- q: sketch id="93c4e2f7" -->
   Draw an AOA diagram for: X and Y start the project; Z needs only Y; W needs both X and Y. Use one dummy.

   <details><summary>Answer</summary>

   ![X runs from event 1 to event 3 and Y from event 1 to event 2, Z leaves event 2, a dashed dummy runs from event 2 to event 3 and W leaves event 3, so Z waits only for Y while W waits for both X and Y](images/ps-dummy-quiz.svg)

   What to check:
   - X and Y ending at different events;
   - Z leaving Y's end event, so it doesn't wait for X;
   - a dashed dummy from Y's end event to the event W leaves;
   - W leaving an event that both X and the dummy enter.

   </details>

5. <!-- q: open id="0f5d7b8c" -->
   An exam table lists activity 4-5 with a duration of "-". How should you treat it, and why?

   <details><summary>Answer</summary>

   As a dummy activity with duration 0. It carries only logic, so in the forward and backward passes it passes an event's time across unchanged. State the assumption in the answer.

   </details>

## Check your understanding: worked problems
<!-- bite: ac5aa093-c4ac-472c-a45e-8ec3bd33bf5e -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="0522928c" answer="6" -->
   An activity P takes 4 days, then a dummy of 0 days, then an activity S takes 2 days. What is the length, in days, of this path through the dummy?

   <details><summary>Answer</summary>

   $4 + 0 + 2 = \mathbf{6}$ days. The dummy adds length $0$ to the sum, but the path still passes through its event.

   </details>

2. <!-- q: exact id="c879cb7d" answer="5" -->
   Event 2 is reached at day 5. A dummy runs from event 2 to event 3. Another activity finishes into event 3 at day 4. What is the earliest time of event 3, in days?

   <details><summary>Answer</summary>

   The dummy arrives at $5 + 0 = 5$; the other activity arrives at day $4$. The event takes the later arrival: $\max(5, 4) = \mathbf{5}$ days.

   </details>

3. <!-- q: gap id="b20a7029" answers="dummy" -->
   Activities X and Y would both be named 2-5. To give them unique event pairs without changing the logic, end one at a new event and add a ___ from it to event 5.

   <details><summary>Answer</summary>

   A **dummy** (activity) of duration $0$. X and Y keep their own names, and the merge event still waits for both.

   </details>

## Before moving on
<!-- bite: 9c4ac2df-ec35-4141-a2ed-71bf993f3709 -->

You can say when a dummy is needed, add one for uniqueness or for logic, and use it in a calculation. **Next:** [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]].

## Related
<!-- bite: c63fe887-e310-4639-b6bc-11ac42ea0a67 -->

- Previous: [[planning-and-scheduling/09-network-diagrams-2|09 — Network Diagrams 2]] — the fence drew cleanly without dummies; here is when they are forced.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 742ce0af-0cf5-435b-b0d1-0befd5d40126 -->

**Level:** Beginner. **Covers:** what a dummy is, the uniqueness and logic reasons, and dummies in calculations, timed through a dummy in three worked examples.

**Where it sits:** in part 3 (network diagrams). Part 3 of 3 on network diagrams.

**Source:** the author's own SSG 513 study notes, sections 3 and 4. The P, Q, R, S example is the standard textbook case, added for this lesson. The diagrams come from `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, three worked examples (uniqueness and logic with durations and event times asserted in the diagram script, including a timed-through-the-dummy picture), pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
