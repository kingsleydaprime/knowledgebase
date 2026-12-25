---
id: 3df92a65-8133-4fb2-a610-a224ea1d2b69
---

# Critical Path Method 1: The Forward Pass

**The critical path method (CPM) finds how long a project takes and which activities cannot slip, using one fixed duration per activity; its forward pass finds each activity's earliest start and finish.**

## Before you start
<!-- bite: 9ac30efc-6cbe-4bff-98fc-bb93fd0d9400 -->

You should have read [[planning-and-scheduling/08-network-diagrams-1|08 — Network Diagrams 1]].

After this lesson you will be able to:

1. say what CPM is for and where it came from;
2. define earliest start (ES) and earliest finish (EF);
3. run a forward pass on an AON network and read off the project time.

## What the critical path method is
<!-- bite: abf881f8-4bdd-4460-96e6-ada11ffb40e6 -->

"How long will the fence take — and if the gate is a day late, does it matter?" Which pass answers the first question?

Look at the fence network again. The owner asks two questions: "how long will it take?" and "if the gate arrives a day late, does that matter?" A network diagram shows the order, but not the answers. CPM gives both.

It treats each activity's duration as one fixed number, which is why it is called **deterministic**. It was developed by Du Pont in 1957 for planning chemical plant construction and shutdowns, and it also includes a method for trading time against cost (crashing, [[planning-and-scheduling/24-crashing-1|lesson 24]] to [[planning-and-scheduling/26-crashing-3|lesson 26]]).

CPM runs in two passes over the network:

1. The **forward pass**, left to right, finds the earliest times. This lesson.
2. The **backward pass**, right to left, finds the latest times and the float. Next lesson.

## Think of it like this
<!-- bite: ecba313e-735f-48cd-86c2-84994b725832 -->

Think of a relay race. Each runner can only set off when the baton reaches them, so a runner's earliest start is set by the *slowest* handover arriving — the last baton in, not the first. Chain the handovers together and the earliest finish of the whole team is simply when the line finally runs out.

The forward pass is that handover logic on a network: work left to right, and at every merge wait for the latest-arriving predecessor.

**Where the analogy stops working.** Runners wait for one baton; an activity can wait for several predecessors and takes the maximum finish among them. And the race analogy says nothing about how late anyone may start — that is the backward pass, next lesson.

## Terms used in the forward pass
<!-- bite: e52cd8b5-695b-4dbe-b9b8-27a2b0f3a8c5 -->

1. **Earliest start (ES)**: This is the soonest an activity can begin, given that every predecessor must finish first. An activity with no predecessor has ES $= 0$.
2. **Earliest finish (EF)**: This is the soonest an activity can end, its earliest start plus its duration.
3. **Forward pass**: This is the left-to-right pass that computes every ES and EF, taking the maximum predecessor finish at each merge.
4. **Deterministic**: This describes CPM's treatment of each duration as one fixed, known number, with no allowance for uncertainty.
5. **Project time**: This is the largest EF in the network — when the last activity can finish at the earliest.

## The two earliest times
<!-- bite: ceeb0fe8-ea68-4662-9db8-958380b501d6 -->

1. **Earliest start (ES)**: This is the soonest an activity can begin, given that every one of its predecessors must be finished first. An activity with no predecessor has ES = 0.
2. **Earliest finish (EF)**: This is the soonest it can end: its earliest start plus its duration.

The rule for ES in words: an activity can start only when the **last** of its predecessors is finished. So its earliest start is the **largest** earliest finish among its predecessors.

$$ES = \max(EF \text{ of predecessors}), \qquad EF = ES + t$$

Here t is the activity's duration. Remember this one: forward pass, take the **maximum**.

## Seeing the earliest-times rule
<!-- bite: 12454113-f54e-4803-92f8-e7a3f9e0ccf5 -->

![The fence AON network with earliest start and earliest finish written on each node: A 0 to 3, B 3 to 5, C 3 to 4, D 5 to 8, E 4 to 5, F 8 to 9, G 9 to 11 and H 11 to 12; the merge at F takes the larger of 8 and 5](images/ps-fence-forward.svg)

Read the merge at F in the picture: two arrows carry finishes of $8$ and $5$ into F, and F's earliest start is the larger one, $8$. Every node works that way — the formula above, applied box by box.

## Worked example 1: the fence forward pass
<!-- bite: 5b829ea4-3ad7-4c35-8913-a2b35c02cc91 -->

**Formula.** $ES = \max(EF \text{ of predecessors})$, with $ES = 0$ for an activity with no predecessor, and $EF = ES + t$.

**Knowns:** the fence table above — A $3$, B $2$ after A, C $1$ after A, D $3$ after B, E $1$ after C, F $1$ after D and E, G $2$ after F, H $1$ after G.

**Want:** every ES and EF, and the project time $=$ ?

## The fence: first steps
<!-- bite: 97c6447c-cd60-4da6-a3f6-9fd15f6ad22e -->

Here is the fence table from [[planning-and-scheduling/08-network-diagrams-1|lesson 08]] again: A Dig holes 3 (no predecessor); B Buy wood 2 (after A); C Buy gate 1 (after A); D Erect fence 3 (after B); E Buy paint 1 (after C); F Erect gate 1 (after D and E); G Paint fence 2 (after F); H Paint gate 1 (after G).

Start at the left.

1. **A** has no predecessor, so ES = 0 and EF = 0 + 3 = **3**.
2. **B** waits only for A. ES = 3, EF = 3 + 2 = **5**.
3. **C** waits only for A. ES = 3, EF = 3 + 1 = **4**.
4. **D** waits for B. ES = 5, EF = 5 + 3 = **8**.
5. **E** waits for C. ES = 4, EF = 4 + 1 = **5**.

## The fence: the merge at F
<!-- bite: 948e7d7b-dc0c-421a-8202-09d2f2513543 -->

Now F, which waits for both D and E. Before reading on, predict: when can F start?

D finishes at 8 and E finishes at 5. F needs both done, so it waits for the later one: ES = max(8, 5) = **8**, EF = **9**. The paint (E) is bought by day 5 and then sits waiting.

Then the rest is a straight line:

6. **G** waits for F. ES = 9, EF = **11**.
7. **H** waits for G. ES = 11, EF = **12**.

The project time is the largest EF of all: **12 days**.

## Worked example 1 continued: the full forward table
<!-- bite: bb514425-16b8-4290-bd09-eb0fcb1f17d5 -->

| Activity | $t$ | Predecessors | ES | EF |
|---|---|---|---|---|
| A Dig holes | $3$ | — | $0$ | $3$ |
| B Buy wood | $2$ | A | $3$ | $5$ |
| C Buy gate | $1$ | A | $3$ | $4$ |
| D Erect fence | $3$ | B | $5$ | $8$ |
| E Buy paint | $1$ | C | $4$ | $5$ |
| F Erect gate | $1$ | D, E | $\max(8, 5) = 8$ | $9$ |
| G Paint fence | $2$ | F | $9$ | $11$ |
| H Paint gate | $1$ | G | $11$ | $\mathbf{12}$ |

Meaning: the project takes $\mathbf{12}$ **days**, set by H's earliest finish. The merge at F waited for D (day $8$), not for E (day $5$) — the paint was bought early and simply waited.

## The forward pass on the diagram
<!-- bite: 307d79f0-8677-4439-a7a0-2e476f0b9e67 -->

![The fence AON network with earliest start and earliest finish written on each node: A 0 to 3, B 3 to 5, C 3 to 4, D 5 to 8, E 4 to 5, F 8 to 9, G 9 to 11 and H 11 to 12; the merge at F takes the larger of 8 and 5](images/ps-fence-forward.svg)

Look at F: two arrows come in, carrying 8 and 5, and F takes the 8. Every merge point works like that. Notice too that nothing in the forward pass has yet told us which activities are allowed to slip. C finishes at 4, but could it finish at 5 or 6 without harm? To answer that we need the latest times, and that's the backward pass.

## Worked example 2: a fresh five-activity project
<!-- bite: fc58b9b3-9789-4fb5-a315-2f63b69e70d9 -->

**Formula.** The same two rules: $ES = \max(EF \text{ of predecessors})$, then $EF = ES + t$.

**Knowns:** A takes $2$ days with no predecessor. B takes $4$ days after A. C takes $1$ day after A. D takes $3$ days after B and C. E takes $5$ days after D.

**Want:** every ES and EF, and the project time $=$ ?

## Worked example 2 continued: the merge at D
<!-- bite: 50a31c65-2112-42ca-9688-31fd19ec912b -->

| Activity | $t$ | ES | EF |
|---|---|---|---|
| A | $2$ | $0$ | $2$ |
| B | $4$ | $2$ | $6$ |
| C | $1$ | $2$ | $3$ |
| D | $3$ | $\max(6, 3) = 6$ | $9$ |
| E | $5$ | $9$ | $\mathbf{14}$ |

![A forward-pass diagram: Start leads to A (2) ES 0 EF 2; A leads to B (4) ES 2 EF 6 and C (1) ES 2 EF 3; B and C both lead to D (3) ES 6 EF 9, taking the merge maximum of 6 and 3; D leads to E (5) ES 9 EF 14, then End](images/ps-forward-mini.svg)

The project takes $\mathbf{14}$ **days**. C finished on day $3$ and waited three days for B — at a merge, only the latest predecessor matters, and the others simply wait.

## Worked example 3: one merge, three predecessors
<!-- bite: b86eb9e5-e906-4c83-9141-62eb97b59e52 -->

**The rule in words.** With several predecessors, the earliest start is the largest of their earliest finishes — the other two numbers do not add, and do not average.

**Knowns:** activity M takes $2$ days. Its three predecessors finish at days $4$, $9$ and $7$.

**Want:** M's ES and EF $=$ ?

| Predecessor finish | Running maximum |
|---|---|
| $4$ | $4$ |
| $9$ | $\max(4, 9) = 9$ |
| $7$ | $\max(9, 7) = \mathbf{9}$ |

M starts on day $\mathbf{9}$ and finishes on day $9 + 2 = \mathbf{11}$. Summing the finishes ($4 + 9 + 7 = 20$) would be the classic error: predecessors run in parallel, so only the last one to finish holds M up.

## Lesson exercise: an eight-activity project
<!-- bite: 5170d1df-af60-43ac-8f7e-1a46d78542fd -->

Draw the network, run the forward pass, and find the critical path and the project duration in days. A takes $2$ with no predecessor. B $2$ after A. C $4$ after A. D $1$ after B. E $3$ after C and D. F $2$ after C and D. G $4$ after E. H $5$ after F and G.

<details><summary>Check</summary>

Forward pass: A $0$–$2$; B $2$–$4$; C $2$–$6$; D $4$–$5$; E starts at $\max(6, 5) = 6$, ends $9$; F $6$–$8$; G $9$–$13$; H starts at $\max(8, 13) = 13$, ends $\mathbf{18}$.

Paths: A-C-E-G-H $= 2 + 4 + 3 + 4 + 5 = \mathbf{18}$; A-B-D-E-G-H $= 17$; A-C-F-H $= 13$; A-B-D-F-H $= 12$. The critical path is **A-C-E-G-H, 18 days**.

![Class Exercise 3 with earliest start and finish on each box; the critical path A, C, E, G, H of 18 days is orange](images/ps-cx3.svg)

</details>

## Common pitfalls
<!-- bite: 085e7754-0493-4632-86a6-bbc526625f3b -->

1. **Taking the minimum at a merge.** An activity waits for its *slowest* predecessor, so it is always the maximum.
2. **Adding the durations of all predecessors.** ES comes from the predecessors' finish times, not their total duration.
3. **Starting at 1 instead of 0.** In this subject the project starts at time 0, so A runs from 0 to 3.
4. **Reading the project time from the last row.** It is the largest EF, which is not always the last activity listed.
5. **Taking a successor's EF as the predecessor's ES.** The arrow carries the predecessor's *finish* into the successor's *start*; mixing the two ends shifts everything by one duration.
6. **Forgetting a second start.** Activities with no predecessor — not only the first listed — begin at ES $= 0$. Missing one delays its whole branch in your table.

## Limits: earliest is not a promise
<!-- bite: 8c0fefcb-1ef5-41ee-acf0-3a965115ef1d -->

- **One fixed duration each.** The forward pass treats every $t$ as certain. Real durations vary — that uncertainty is PERT's territory in part 5, and an earliest finish is a planning figure, not a guarantee.
- **Plain FS logic only.** These passes assume every predecessor must finish. Links that overlap or tie finishes ([[planning-and-scheduling/12-precedence-relationships-1|lesson 12]]) change the rule at that arrow.
- **No resources yet.** Earliest times assume workers and machines are there when needed. Fitting the plan to real resources comes in part 7 and can push finishes later.

## Check your understanding
<!-- bite: 47eb6692-1a2b-44b1-aef0-9d4624900650 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c1f74e2a" -->
   Activity M has three predecessors with earliest finishes of 6, 11 and 9. What is M's earliest start?

   - [ ] 6
   - [ ] 9
   - [x] 11
   - [ ] 26

   <details><summary>Answer</summary>

   11. M must wait for the last of its predecessors, so ES is the largest EF.

   </details>

2. <!-- q: exact id="8b3e0d65" answer="5" -->
   A project: P 4 days (no predecessor), Q 1 day (after P), R 5 days (after P), S 3 days (after Q), T 2 days (after R and S). What is S's earliest start?

   <details><summary>Answer</summary>

   5. P runs 0 to 4, Q runs 4 to 5, so S can start at 5.

   </details>

3. <!-- q: exact id="4f9a2c17" answer="11" -->
   A project: P 4 days (no predecessor), Q 1 day (after P), R 5 days (after P), S 3 days (after Q), T 2 days (after R and S). How long does the project take?

   <details><summary>Answer</summary>

   11 days. R finishes at 9 and S at 8, so T starts at max(9, 8) = 9 and finishes at 11.

   </details>

4. <!-- q: gap id="e5d08b39" answers="Du Pont|DuPont;1957" -->
   CPM was developed by ___ in the year ___.

   <details><summary>Answer</summary>

   Du Pont, 1957, for plant construction and shutdown work.

   </details>

5. <!-- q: open id="a72c6f40" -->
   Why is CPM called deterministic?

   <details><summary>Answer</summary>

   Because it uses one fixed duration for each activity and treats it as known. It has no allowance for uncertainty; PERT, which uses three estimates, is the probabilistic method.

   </details>

## Check your understanding: worked problems
<!-- bite: bac994ac-9900-4e0d-906c-88d66dda36ed -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="8980e6b1" answer="13" -->
   A project: P 3 days (no predecessor), Q 2 days (after P), R 6 days (after P), S 4 days (after Q and R). How long does the project take?

   <details><summary>Answer</summary>

   **13 days**. Q runs $3$ to $5$ and R runs $3$ to $9$, so S starts at $\max(5, 9) = 9$ and finishes at $13$.

   </details>

2. <!-- q: exact id="26777cb9" answer="8" -->
   A project: A 5 days (no predecessor), B 3 days (after A), C 2 days (after A and B). What is C's earliest start?

   <details><summary>Answer</summary>

   **8**. B runs $5$ to $8$, so C waits for the later predecessor finish: $\max(5, 8) = 8$.

   </details>

3. <!-- q: gap id="71fb3d27" answers="11" -->
   An activity has ES $= 7$ and duration $4$ days. Its EF is ___.

   <details><summary>Answer</summary>

   **11**: $EF = ES + t = 7 + 4 = 11$.

   </details>

## Before moving on
<!-- bite: fb67c9cf-d717-4eb8-9e8c-65f061e7bfc7 -->

You can run a forward pass and read off the project time. **Next:** [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2: The Backward Pass and Float]].

## Related
<!-- bite: a5effa57-bbfc-4223-9d4b-81b44d3f2748 -->

- Previous: [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2]] — forward passes under richer links, before the plain two-pass method here.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[operations-research/06-network-models|Network Models]]: the critical path as a longest-path problem.

## About this lesson
<!-- bite: b1245ebf-288a-4b5c-a4c6-f9fbe2d80759 -->

**Level:** Beginner to intermediate. **Covers:** what CPM is, ES and EF, and the forward pass on the fence network, a fresh five-activity project, and a three-predecessor merge.

**Where it sits:** in part 4 (the critical path method). Part 1 of 5 on CPM.

**Source:** the author's own SSG 513 study notes, section 4 (Class Exercise 2). The diagram comes from `scripts/diagrams/planning_scheduling.py`, which also checks the times. Brought to standard on 2026-12-13: an everyday picture, a terms list, a Seeing bite beside the earliest-times formula, the fence pass as worked example 1 with a full table, two further asserted examples (one pictured), pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged. The lesson exercise is Class Exercise 3, asserted by `class_exercises()`.
