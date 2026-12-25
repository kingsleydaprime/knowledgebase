---
id: e0d92b1b-f2d8-4776-a67d-979a8e6e5a89
---

# Critical Path Method 2: The Backward Pass and Float

**The backward pass works right to left through the network to find each activity's latest start and finish, and float is the room an activity has to slip without delaying the project.**

## Before you start
<!-- bite: 0d67fdab-43bf-40b6-b6c3-b0eaf7e16543 -->

You should have read [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1]].

After this lesson you will be able to:

1. define latest finish (LF), latest start (LS) and float;
2. run a backward pass and find every activity's float;
3. find the critical path and explain why it matters;
4. tell total float from free float.

## What the backward pass does
<!-- bite: 685a5f66-8a25-4b8c-9000-70dc99267e4a -->

C on the fence could finish day 4 — but could it finish day 7 without delaying anyone? How much room does each job really have?

The forward pass told us the fence takes 12 days. It didn't tell us which jobs can slip. C (Buy gate) could finish on day 4, but nothing needs the gate until F starts on day 8. Surely C has some room. The backward pass measures that room.

It starts at the end and works right to left, asking for each activity: "what is the latest you can finish and still keep the 12-day finish?"

## Think of it like this
<!-- bite: c505ab74-4a61-445b-a636-29f07d0eb8bb -->

Think of catching the last train home. You can leave the office at various times and still make it, but leave one minute too late and the train — and your evening — is gone. Some errands on the way have slack: a coffee can move, a shop can be skipped, and you still catch the train. Others sit directly on your walking route with no slack at all.

The backward pass walks home backwards from the train. Each activity gets the latest time it can finish and still catch the connection, and the slack it owns is its float. Activities with no slack are on your route; delay one and you miss the train, which here means delaying the whole project.

**Where the analogy stops working.** A train is one deadline; a network has a deadline at every successor, and the binding one is the earliest latest-start among them. And float is usually *shared* along a chain — spending it on one activity spends it for the next, unlike a coffee you simply skip.

## Terms used in the backward pass
<!-- bite: 8ebbb581-de9d-4c1e-98d9-1784c53010de -->

1. **Latest finish (LF)**: This is the latest an activity can finish without delaying the project. The last activity's LF is the project time.
2. **Latest start (LS)**: This is the latest an activity can start, its latest finish minus its duration.
3. **Total float**: This is how long an activity can slip without delaying the *project*: $LS - ES = LF - EF$.
4. **Free float**: This is how long an activity can slip without delaying the *earliest start of any successor*: the smallest successor ES minus its EF.
5. **Critical path**: This is the chain of zero-float activities. It is the longest path in time, and its length is the project time.

## The two latest times
<!-- bite: d232e639-36a5-43d1-9693-8d8e3d793278 -->

1. **Latest finish (LF)**: This is the latest an activity can finish without delaying the project. The last activity's LF is the project time.
2. **Latest start (LS)**: This is the latest it can start: its latest finish minus its duration.

The rule for LF in words: an activity must be finished in time for **every** one of its successors to start on its latest start. So its latest finish is the **smallest** latest start among its successors.

$$LF = \min(LS \text{ of successors}), \qquad LS = LF - t$$

Remember this one: backward pass, take the **minimum**.

## Seeing the latest-times rule
<!-- bite: 371604c4-45af-4ce8-aeee-0c0a3cbeaff2 -->

![The fence AON network with ES, EF, LS and LF on each node and float shown; the critical path A, B, D, F, G, H is drawn in orange with zero float, while C and E show a float of 3](images/ps-fence-cpm.svg)

The finished fence in one picture: the orange chain has no room anywhere (LS equals ES on every box), while C and E each show $3$ days of float between their earliest and latest times.

## Worked example 1: the fence backwards
<!-- bite: b1181f8e-6cee-41c1-8e85-77467365de8e -->

**Formula.** $LF = \min(LS \text{ of successors})$, with the last activity's LF equal to the project time, then $LS = LF - t$ and $\text{Float} = LS - ES$.

**Knowns:** the fence project time of $12$ days from [[planning-and-scheduling/14-critical-path-method-1|lesson 14]], and its ES/EF table.

**Want:** every LF, LS and float, and the critical path $=$ ?

## The fence, backwards
<!-- bite: eb230dfd-2a6f-4b5a-8866-04d87763cc3f -->

Start at H with LF = 12, the project time.

1. **H**: LF = 12, LS = 12 − 1 = **11**.
2. **G**: its only successor is H, so LF = 11, LS = **9**.
3. **F**: LF = 9, LS = **8**.
4. **D**: LF = 8 (F's LS), LS = **5**.
5. **E**: LF = 8 (F's LS), LS = 8 − 1 = **7**.
6. **B**: LF = 5 (D's LS), LS = **3**.
7. **C**: LF = 7 (E's LS), LS = 7 − 1 = **6**.

Now A, which has two successors, B and C. Predict before reading: A's LF is the smaller of B's LS (3) and C's LS (6). So LF = **3** and LS = **0**. If A finished at 6, B would start late and the whole project would slip.

## Float
<!-- bite: a0637236-3faf-4e4d-afed-9336ba7b9d1c -->

**Float** (also called **slack**) is how long an activity can be delayed without delaying the project. It is the gap between when it *can* start and when it *must* start.

$$\text{Float} = LS - ES = LF - EF$$

Both give the same number, which makes a good check. The full fence table:

| Activity | t | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- |
| A Dig holes | 3 | 0 | 3 | 0 | 3 | 0 |
| B Buy wood | 2 | 3 | 5 | 3 | 5 | 0 |
| C Buy gate | 1 | 3 | 4 | 6 | 7 | 3 |
| D Erect fence | 3 | 5 | 8 | 5 | 8 | 0 |
| E Buy paint | 1 | 4 | 5 | 7 | 8 | 3 |
| F Erect gate | 1 | 8 | 9 | 8 | 9 | 0 |
| G Paint fence | 2 | 9 | 11 | 9 | 11 | 0 |
| H Paint gate | 1 | 11 | 12 | 11 | 12 | 0 |

## The critical path
<!-- bite: 1792e2f0-ba51-4b3b-9974-90839a85f85d -->

The activities with **zero float** make the **critical path**: A-B-D-F-G-H, 12 days. It is the longest path through the network, and its length is the project time. The other path, A-C-E-F-G-H, is only 3 + 1 + 1 + 1 + 2 + 1 = 9 days, which is why C and E each have 3 days to spare.

![The fence AON network with ES, EF, LS and LF on each node and float shown; the critical path A, B, D, F, G, H is drawn in orange with zero float, while C and E show a float of 3](images/ps-fence-cpm.svg)

Why it matters: a one-day delay on any critical activity delays the whole project by one day. So these are the activities a manager watches. The non-critical ones (C and E) have float the manager can use, for example to move work and smooth out the number of workers needed ([[planning-and-scheduling/29-smoothing-and-levelling|lesson 29]]). A network can have more than one critical path.

## The tabular method
<!-- bite: 4a71c362-90c9-4050-9687-fb7fa1f930be -->

You can do the whole of CPM in one table, without the diagram. Add a **successors** column, because the backward pass reads it:

| Activity | t | Predecessors | Successors |
|---|---|---|---|
| A | 3 | none | B, C |
| B | 2 | A | D |
| C | 1 | A | E |
| D | 3 | B | F |
| E | 1 | C | F |
| F | 1 | D, E | G |
| G | 2 | F | H |
| H | 1 | G | none |

1. **Forward pass, top to bottom:** ES $=$ largest EF of the predecessors ($0$ if none), EF $=$ ES $+ t$.
2. **Backward pass, bottom to top:** the last LF is the project time; LF $=$ smallest LS of the successors, LS $=$ LF $- t$. C's only successor is E, with LS $7$, so C's LF is $7$ and its LS is $6$.
3. **Float** $=$ LS $-$ ES, checked by LF $-$ EF.
4. **Critical path:** every row with float $0$.

Filled in, it is the fence table under Float above: A-B-D-F-G-H, 12 days.

## Total float and free float
<!-- bite: 0ba9d5cd-a47b-475c-9581-bcbb21fbafa1 -->

LS − ES is sometimes loosely called "slack or free float", but strictly it is **total float**: how long an activity can slip without delaying the **project**. **Free float** is smaller or equal: how long it can slip without delaying the **earliest start of any successor**.

$$\text{Free float} = \min(ES \text{ of successors}) - EF$$

The fence shows the difference. C has total float 3, but its free float is E's ES (4) minus C's EF (4) = **0**. If C slips a day, E must start a day later too, though the project doesn't move. E has free float 8 − 5 = **3**: it can slip three days and nobody else notices.

## Worked example 2: when two paths tie for critical
<!-- bite: fe9ed474-7442-4766-949e-daf2bc1d31ac -->

**Formula.** The same backward rules: $LF = \min(LS \text{ of successors})$, $LS = LF - t$, $\text{Float} = LS - ES$ (or $LF - EF$ as a check).

**Knowns:** A takes $2$ days with no predecessor. B takes $5$ days with no predecessor. C takes $3$ days after A. D takes $4$ days after B and C. E takes $2$ days after D. The forward pass gives a project time of $11$ days.

**Want:** every float, and the critical path or paths $=$ ?

## Worked example 2 continued: every activity critical
<!-- bite: 4799dc8f-5301-43cb-8708-9c25e1a7e0ca -->

| Activity | $t$ | ES | EF | LS | LF | Float |
|---|---|---|---|---|---|---|
| A | $2$ | $0$ | $2$ | $0$ | $2$ | $0$ |
| B | $5$ | $0$ | $5$ | $0$ | $5$ | $0$ |
| C | $3$ | $2$ | $5$ | $2$ | $5$ | $0$ |
| D | $4$ | $5$ | $9$ | $5$ | $9$ | $0$ |
| E | $2$ | $9$ | $11$ | $9$ | $11$ | $0$ |

## Seeing worked example 2 continued
<!-- bite: e66fd419-77f0-4776-9f06-0dd73ffcd387 -->

![A tied critical network: Start leads to A (2) and B (5); A leads to C (3); B and C both lead to D (4), then E (2), then End, every box showing float 0 and drawn orange because paths A-C-D-E and B-D-E both take 11 days](images/ps-cpm-mini.svg)

Both paths are critical: A-C-D-E is $2 + 3 + 4 + 2 = 11$ days and B-D-E is $5 + 4 + 2 = 11$ days, and every activity has zero float. A tie does not remove the critical path — it gives you two, and a delay to *either* branch now delays the project. That is less slack than the fence had, not more.

## Worked example 3: total float against free float, twice
<!-- bite: 5ff72a75-e56a-4668-8897-5c65720ce12b -->

**The rules in words.** Total float allows a slip that delays nobody's *project finish*; free float allows only a slip that delays no *successor's earliest start*. The second is never larger than the first.

$$ \text{Total float} = LS - ES, \qquad \text{Free float} = \min(ES \text{ of successors}) - EF $$

**Knowns:** activity M has ES $= 3$, EF $= 6$, LS $= 8$, and its successor starts earliest on day $6$. Activity K has ES $= 3$, EF $= 5$, LS $= 9$, and its successor starts earliest on day $8$.

**Want:** both floats for M and for K $=$ ?

## Worked example 3 continued: the two readings compared
<!-- bite: a96a52a4-0710-409f-bc55-5de23221811a -->

| Activity | Total float ($LS - ES$) | Free float ($\text{successor ES} - EF$) |
|---|---|---|
| M | $8 - 3 = \mathbf{5}$ | $6 - 6 = \mathbf{0}$ |
| K | $9 - 3 = \mathbf{6}$ | $8 - 5 = \mathbf{3}$ |

Meaning: M can slip five days before the *project* moves, but one day of slip already pushes its successor — like C on the fence. K can slip three days before anyone else even notices. Always say which float you mean.

## Common pitfalls
<!-- bite: f8884e9f-e2f0-4d93-84be-5de71a2140c3 -->

1. **Taking the maximum on the backward pass.** Backwards it is always the minimum.
2. **Starting the backward pass from the wrong number.** The last activity's LF is the project time from the forward pass.
3. **Calling the critical path "the path with the most activities".** It is the *longest in time*.
4. **Thinking float belongs to a path.** Float is per activity; two activities on the same side path share it, so using it on C uses it up for E.
5. **Pairing LS with EF for float.** Float is $LS - ES$ or, as a check, $LF - EF$ — the two starts together or the two finishes together, never crossed.
6. **Assuming a tie means no danger.** Two critical paths (worked example 2) mean two chains with zero room; a slip on either delays the finish.

Now you can run CPM on a box diagram. The next lesson does the same thing on an arrow diagram, where the times live on the events.

## Limits: float is room, not permission
<!-- bite: 19882885-b07f-47a2-9d77-01670bcd9a72 -->

- **Float is shared along a chain.** C and E on the fence each show $3$ days, but together they hold only $3$ days between them. Spending float early in a chain leaves none for the rest of that chain.
- **Latest times assume the finish is fixed.** LS and LF are computed against the forward-pass project time. If the deadline itself moves, every latest time and float must be recomputed.
- **Deterministic durations again.** Float measures room against one set of numbers. Uncertain durations and their chances are PERT's job, in part 5.

## Check your understanding
<!-- bite: 7a32aa95-063e-4585-80b4-1b1e737178bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="3e8d1a76" -->
   Activity K has two successors with latest starts of 14 and 10. What is K's latest finish?

   - [ ] 14
   - [x] 10
   - [ ] 24
   - [ ] 12

   <details><summary>Answer</summary>

   10. K must finish in time for the earlier-needed successor, so LF is the smallest LS.

   </details>

2. <!-- q: exact id="b6f2c039" answer="14" -->
   A project: A 2 days (no predecessor), B 4 days (no predecessor), C 3 days (after A), D 6 days (after A and B), E 2 days (after C), F 3 days (after D and E), G 1 day (after F). How long does it take?

   <details><summary>Answer</summary>

   14 days. D starts at max(2, 4) = 4 and finishes at 10; E finishes at 7; F starts at 10 and finishes at 13; G finishes at 14.

   </details>

3. <!-- q: exact id="7a0e4d58" answer="2" -->
   A project: A 2 days (no predecessor), B 4 days (no predecessor), C 3 days (after A), D 6 days (after A and B), E 2 days (after C), F 3 days (after D and E), G 1 day (after F). What is A's total float?

   <details><summary>Answer</summary>

   2. The project takes 14 days. Backwards: F LS 10, D LS 4, E LS 8, C LS 5. A's LF = min(D's LS 4, C's LS 5) = 4, so LS = 2. A's ES is 0, so float is 2.

   </details>

4. <!-- q: gap id="d9c51e2b" answers="B-D-F-G|B, D, F, G" -->
   A project: A 2 days (no predecessor), B 4 days (no predecessor), C 3 days (after A), D 6 days (after A and B), E 2 days (after C), F 3 days (after D and E), G 1 day (after F). Write the critical path with dashes, like X-Y-Z: ___

   <details><summary>Answer</summary>

   B-D-F-G, 4 + 6 + 3 + 1 = 14 days, the longest path. The others are A-D-F-G (12) and A-C-E-F-G (11).

   </details>

5. <!-- q: exact id="5f13b8e4" answer="0" -->
   In a network, activity C has ES 2 and EF 5. Its only successor, E, has ES 5. C's total float is 3. What is C's free float?

   <details><summary>Answer</summary>

   0. Free float = E's ES (5) − C's EF (5). Any delay to C pushes E later, even though the project has room.

   </details>

6. <!-- q: open id="1c6a9f2d" -->
   Why does a delay on a critical activity delay the whole project, while a delay on a non-critical one may not?

   <details><summary>Answer</summary>

   Critical activities have zero float: they lie on the longest path, so each one's finish feeds straight into the project's finish with no room to spare. A non-critical activity has float, so it can be delayed by up to that amount and its path is still no longer than the critical path.

   </details>

## Check your understanding: worked problems
<!-- bite: bec6883e-6f50-4a8d-9206-9f9a0bbd9bf4 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="47ba2d83" answer="1" -->
   A project: A 3 days (no predecessor), B 4 days (no predecessor), C 2 days (after A), D 5 days (after B and C), E 3 days (after D). The project takes 13 days. What is B's total float?

   <details><summary>Answer</summary>

   **1**. Backwards from $13$: D runs $5$ to $10$, so B's LF is D's LS, $5$, giving LS $= 5 - 4 = 1$. Float $= LS - ES = 1 - 0 = 1$ day. (The other branch A-C-D-E also gives the $13$-day finish.)

   </details>

2. <!-- q: exact id="7e395f9c" answer="4" -->
   An activity has ES 2 and EF 6. Its latest start is 9, and its successor's earliest start is 10. What is the activity's free float?

   <details><summary>Answer</summary>

   **4**: free float $= 10 - 6 = 4$ days. Its total float is larger, $9 - 2 = 7$, because the successor itself has room to spare.

   </details>

## Before moving on
<!-- bite: 7b7da1d0-59bf-4d80-b1bf-aba30b839c0a -->

You can run a backward pass, find float and the critical path, and tell total float from free float. **Next:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3: Arrow Diagrams and Event Times]].

## Related
<!-- bite: c4a88958-656f-48f3-8ff3-9063ea551fc7 -->

- Previous: [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1]] — the earliest times this pass measures float against.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 92a7bf13-5bd8-4896-b65d-68a17fd74951 -->

**Level:** Intermediate. **Covers:** LF and LS, the backward pass, float, the critical path, and total against free float, with a tied-two-critical-paths network and two fresh float comparisons.

**Where it sits:** in part 4 (the critical path method). Part 2 of 5 on CPM.

**Source:** the author's own SSG 513 study notes, section 4 (Class Exercise 2). The free-float worked figures are added for this lesson. The diagram comes from `scripts/diagrams/planning_scheduling.py`, which also checks every time and float. Brought to standard on 2026-12-13: an everyday picture, a terms list, a Seeing bite beside the latest-times formula, the fence pass as worked example 1, a tied-critical-paths example with its own asserted picture, a total-versus-free-float example, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
