---
id: 3c1d589b-4a85-4352-88e0-9f6e9a005cdc
---

# Critical Path Method 4: Arrow-Diagram Practice With Dummies and Short Arrows

**On an arrow diagram, a dummy passes event times through with zero duration, and an arrow joining two critical events is critical only if its own float is zero.**

## Before you start
<!-- bite: b3eb89a7-27a2-4f63-b9e7-77c1608a027b -->

You should have read [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]].

After this lesson you will be able to:

1. time a small arrow network that has a dummy in it;
2. test whether an arrow between two critical events is really critical;
3. avoid the common mistakes of arrow-diagram CPM.

## What a dummy is
<!-- bite: 23699ccb-038c-4c76-8e9e-874866d1613e -->

Why draw an arrow that takes no time? On an arrow diagram, two activities can't share both a start event and an end event, and some waiting logic can't be drawn with real arrows alone. A **dummy** is the fix: a dashed arrow with zero duration that carries only "this must finish first".

In the forward and backward passes a dummy adds nothing. It just passes an event time across, so the event at its head can't happen before the event at its tail.

## Worked example 1: a four-event arrow network
<!-- bite: af738e28-388c-472d-8dc3-3c05166e9adf -->

Craneburg showed the method on a big network. Does it hold on a small one with a dummy in the middle?

**Formula.** The same event rules as the Craneburg network in [[planning-and-scheduling/16-critical-path-method-3|lesson 16]]: forward takes the largest arrival, backward takes the smallest requirement, then read each activity off its two events.

**Knowns:** arrows $1$-$2 = 2$, $1$-$3 = 6$, $2$-$3 = 0$ (a dummy), $2$-$4 = 5$ and $3$-$4 = 2$ days.

**Want:** every event time, the project time, the floats, and the critical path $=$ ?

## Worked example 1 continued: events first, then arrows
<!-- bite: 31f313eb-496c-4026-bfb3-c0fb8033d687 -->

Forward: event $1$ is $0$; event $2$ is $0 + 2 = 2$; event $3$ is $\max(0 + 6,\ 2 + 0) = 6$; event $4$ is $\max(2 + 5,\ 6 + 2) = \mathbf{8}$. Backward from $8$: event $3$ is $8 - 2 = 6$; event $2$ is $\min(6 - 0,\ 8 - 5) = 3$; event $1$ is $\min(3 - 2,\ 6 - 6) = 0$.

| Activity | ES | EF | LS | LF | Float |
|---|---|---|---|---|---|
| $1$-$2$ | $0$ | $2$ | $1$ | $3$ | $1$ |
| $2$-$3$ dummy | $2$ | $2$ | $6$ | $6$ | $4$ |
| $1$-$3$ | $0$ | $6$ | $0$ | $6$ | $0$ |
| $2$-$4$ | $2$ | $7$ | $3$ | $8$ | $1$ |
| $3$-$4$ | $6$ | $8$ | $6$ | $8$ | $0$ |

## Seeing worked example 1 continued
<!-- bite: fad97502-5556-4096-9bc1-79f27efe1b04 -->

![A mini arrow network: 1-2 runs 2 days, 1-3 runs 6, a dummy runs 2 to 3, 2-4 runs 5 and 3-4 runs 2; event times are 0 and 0, 2 and 3, 6 and 6, and 8 and 8; the critical arrows 1-3 and 3-4 are drawn in orange](images/ps-aoa-mini.svg)

The project takes $\mathbf{8}$ **days** along $1$-$3$-$4$. Notice the dummy $2$-$3$: it carries day $2$ into event $3$, where the direct arrow already arrives on day $6$, so the dummy simply has float — but skip it and event $3$'s backward time, and hence event $2$'s, come out wrong.

## Worked example 2: two critical events, one non-critical arrow
<!-- bite: 775eda22-a5d5-45a5-8a54-369ed5086710 -->

**The rule in words.** Equal earliest and latest times at both ends of an arrow are necessary for it to be critical, but not enough: the tail's earliest time plus the duration must also reach the head's latest time.

**Knowns:** arrows $1$-$2 = 5$, $2$-$4 = 5$, $1$-$3 = 9$, $3$-$4 = 1$ and a short arrow $1$-$4 = 3$ days.

**Want:** the event times, and the float of arrow $1$-$4$ $=$ ?

## Worked example 2 continued: the event times
<!-- bite: b751be30-42d9-4703-a301-a92d193c4f21 -->

| Event | Earliest | Latest |
|---|---|---|
| $1$ | $0$ | $0$ |
| $2$ | $5$ | $5$ |
| $3$ | $9$ | $9$ |
| $4$ | $\max(10, 10, 3) = 10$ | $10$ |

Every event is critical — both routes $1$-$2$-$4$ and $1$-$3$-$4$ take $10$ days — yet arrow $1$-$4$ joins critical events $1$ and $4$ with float $LF - EF = 10 - 0 - 3 = \mathbf{7}$ **days**, because $0 + 3$ falls seven days short of event $4$'s latest time. Always compute the arrow's own float before calling it critical.

## Lesson exercise: an arrow network with a dummy
<!-- bite: 9294c9ff-c816-44bb-89aa-102f265aa343 -->

Draw the arrow diagram, find every event's earliest and latest time, and give the critical path and duration. Durations in days: 0-1 $= 4$, 0-2 $= 1$, 0-3 $= 2$, 1-2 $= 0$ (a dummy), 1-4 $= 3$, 2-4 $= 3$, 2-5 $= 2$, 3-6 $= 4$, 4-5 $= 1$, 4-6 $= 12$, 5-6 $= 3$.

<details><summary>Check</summary>

Forward (largest arrival): event 0 $= 0$, 1 $= 4$, 2 $= \max(1, 4 + 0) = 4$, 3 $= 2$, 4 $= \max(4 + 3, 4 + 3) = 7$, 5 $= \max(4 + 2, 7 + 1) = 8$, 6 $= \max(2 + 4, 7 + 12, 8 + 3) = \mathbf{19}$.

Backward (smallest requirement): event 6 $= 19$, 5 $= 16$, 4 $= \min(16 - 1, 19 - 12) = 7$, 3 $= 15$, 2 $= \min(7 - 3, 16 - 2) = 4$, 1 $= \min(7 - 3, 4 - 0) = 4$, 0 $= 0$.

Two paths tie at **19 days**: 0-1-4-6 $= 4 + 3 + 12$ and 0-1-2-4-6 $= 4 + 0 + 3 + 12$. The dummy 1-2 is critical, with float $0$.

![Class Exercise 5 arrow network with each event labelled earliest and latest time; the 19-day critical arrows 0-1, 1-4, 1-2 (dummy), 2-4 and 4-6 are orange](images/ps-cx5.svg)

</details>

## Common pitfalls
<!-- bite: 76329b8a-63d5-4a51-998b-17c5328bca0e -->

1. **Taking ES from the head event.** ES comes from the tail (where the arrow starts), LF from the head (where it ends).
2. **Skipping the dummy.** In Craneburg, the dummy 1-2 carries event 1's time to event 2 and must be in both passes.
3. **Calling every arrow between two critical events critical.** Check the arrow's own float, as with Craneburg's 3-6.
4. **Numbering events right to left, or skipping numbers at a merge.** Number so every arrow runs from a smaller to a larger event; the backward pass then reads cleanly in reverse order.
5. **Giving the dummy a duration to "make it visible".** A dummy is $0$ in both passes. Inventing a duration moves real event times downstream.
6. **Reading float off the events alone.** An activity's float comes from its two event times *and* its duration, $LS - ES$ with $LS = LF - t$ — two critical events can still hide a floaty short arrow (worked example 2).

## Limits: arrow bookkeeping has its own costs
<!-- bite: 018dd029-c101-4af2-b86e-4daff8ebb655 -->

- **AOA shows only finish-to-start logic.** Overlaps and finish-ties need the precedence relationships of [[planning-and-scheduling/12-precedence-relationships-1|lesson 12]] and [[planning-and-scheduling/13-precedence-relationships-2|lesson 13]] on an AON diagram; no event-time pass can draw them.
- **Dummies are a naming cost.** They keep AOA logic correct but add arrows a reader must trace in both passes. Fewer, well-placed dummies beat a thicket.
- **Event times do not remove the worker question.** Earliest and latest event times still assume resources are available when needed; part 7 revisits that assumption.

## Check your understanding: worked problems
<!-- bite: 66b0acc7-e93c-49d5-94b6-9958fdf7a56d -->

Work each one out on paper first, then compare your answer. Every question carries its own network.

1. <!-- q: exact id="ecf08882" answer="11" -->
   An arrow network has activities 1-2 = 3, 2-4 = 4, 1-3 = 8, 3-4 = 1 and 4-5 = 2 (days). How long does the project take?

   <details><summary>Answer</summary>

   **11 days**. Event $2$ is at $3$ and event $3$ at $8$, so event $4$ is $\max(3 + 4,\ 8 + 1) = 9$ and event $5$ at $9 + 2 = 11$.

   </details>

2. <!-- q: exact id="61cd791f" answer="2" -->
   In the same network as question 1 (1-2 = 3, 2-4 = 4, 1-3 = 8, 3-4 = 1, 4-5 = 2 days; project time 11 days), what is the float of activity 2-4?

   <details><summary>Answer</summary>

   **2 days**. Event $4$'s latest time is $9$, so activity $2$-$4$ has LF $= 9$ and LS $= 9 - 4 = 5$. Its ES is event $2$'s earliest time, $3$. Float $= 5 - 3 = 2$.

   </details>

3. <!-- q: sketch id="50f420d9" -->
   Draw the arrow diagram for activities 1-2 = 2, 2-3 = 4 and 1-3 = 7 (days), with each event's earliest and latest time, and mark the critical path.

   <details><summary>Answer</summary>

   ![A sketch answer: 1-2 runs 2 days, 2-3 runs 4 days and the direct arrow 1-3 runs 7 days; event times are 0 and 0, 2 and 3, and 7 and 7, and the direct arrow 1-3 is critical in orange](images/ps-aoa-sketch.svg)

   What to check:
   - three numbered events, arrows running from smaller to larger numbers;
   - the route 1-2-3 reaching event 3 at day $6$, its earliest time $\max(2 + 4,\ 7) = 7$ coming from the direct arrow;
   - event 2's latest time $7 - 4 = 3$ from the backward pass;
   - the direct arrow 1-3 marked critical, with zero float.

   </details>

## Before moving on
<!-- bite: 67963650-2870-4778-991f-eac9097550c4 -->

You can time a small arrow network through a dummy and test whether an arrow between critical events is really critical. **Next:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5: A Past-Paper Network From Start to Finish]], which puts the whole method together in one full answer.

## Related
<!-- bite: d93129da-d6fb-4e8f-a903-d58049da2aef -->

- Previous: [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]] — both passes on the events of the Craneburg network.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 8252d162-e7e4-48b7-9dc7-f7fba6125e17 -->

**Level:** Intermediate. **Covers:** a four-event arrow network timed through a dummy, two critical events joined by a non-critical arrow, common pitfalls, the limits of arrow bookkeeping, and worked problems including a sketch.

**Where it sits:** in part 4 (the critical path method). Part 4 of 5 on CPM.

**Source:** the author's own SSG 513 study notes, section 4. The diagrams come from `scripts/diagrams/planning_scheduling.py`, which also checks every event time. Split from Critical Path Method 3 on 2026-12-16; its sections keep their bite ids and its quiz questions keep their ids. The lesson exercise is Class Exercise 5 (also Assignment 1 Q1), asserted by `class_exercises()`.
