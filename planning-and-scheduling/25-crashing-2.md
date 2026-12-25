---
id: c663eb58-0e2a-4eb3-a0f7-0c1b476fa3bf
---

# Crashing 2: The Crashing Algorithm

**The crashing algorithm shortens a project one day at a time, each time crashing the cheapest critical activity, and stops when a day saved costs more than the daily overhead it saves or nothing more can be crashed.**

## Before you start
<!-- bite: cbcad4fd-c0be-47c9-8e2f-f123e706e0f5 -->

You should have read [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]].

After this lesson you will be able to:

1. follow the six steps of the crashing algorithm;
2. handle the moment a second path becomes critical;
3. find the normal cost, the cost slopes and the cheapest duration for a small table.

## What the algorithm does
<!-- bite: a467289d-5dad-47d0-af6a-72ca74d99133 -->

You need the fence two days sooner. Which activity do you pay to speed up first — and when do you stop paying?

[[planning-and-scheduling/24-crashing-1|Lesson 24]] gave two rules: crash only critical activities, and only while the slope is below the daily overhead. The algorithm is those rules in order, applied one day at a time, because each day you cut can change which path is critical.

## Think of it like this
<!-- bite: b547c5aa-9901-4841-99ae-b3fdda07a8b8 -->

Think of buying yams at a market stall by stall. You need two yams before the price rises at noon. Each stall offers the next yam at its own price, some stalls are on your way to the exit at all (critical), and some are down a side path you would not walk anyway. The sensible shopper buys the cheapest next yam that is actually on the way out, then looks again — because after buying, the cheapest remaining option may be a different stall, and at some point every yam costs more than the noon rise it avoids.

Crashing is that shopping, one day at a time: cheapest critical day first, recheck the paths after each purchase, stop when the next day costs more than the overhead it saves.

**Where the analogy stops working.** Yams stay bought; paths move. Cutting one day can make a second path tie for critical, after which a single purchase shortens nothing unless it lies on both paths — the tie step that makes this algorithm more than shopping.

## Terms used in the crashing algorithm
<!-- bite: 6daf227a-53a3-4135-bac6-bcb832b41957 -->

1. **Tie**: This is the moment two or more paths share the longest length after a crash. The next day must then come off every tied path: one shared activity, or one activity on each path.
2. **Normal total cost**: This is direct cost at normal times plus indirect cost per day times the normal duration — the starting row of every crash table.
3. **Optimum duration**: This is the duration with the lowest total cost in the crash table. It is usually neither the normal nor the fully crashed duration.
4. **Crash limit**: This is an activity's crash time $T_c$. No day can be bought past it, however cheap its slope looks.

## Crashing on one page
<!-- bite: d8ef56bb-e559-420c-ab97-5c995920c4b2 -->

1. **Normal plan:** find the critical path and duration with normal times. Total cost $=$ sum of normal costs $+$ indirect cost per day $\times$ duration.
2. **Cost slope** of every activity: $\frac{C_c - C_n}{T_n - T_c}$. If $T_n = T_c$ it cannot be crashed.
3. **Crash one day** off the **critical** activity with the lowest slope.
4. **Recompute every path.** If two paths are now critical, the next day must come off both: one activity on each, or one they share. Pay the cheapest way.
5. **Stop** when the cheapest day costs more than the indirect cost it saves, or when nothing critical can be crashed further.
6. **Optimum:** total cost $=$ direct $+$ indirect $\times$ duration at each duration; the lowest total wins.

**Shortcuts and traps:** a day pays only when its slope is **less** than the indirect cost per day. Crashing a non-critical activity buys float, not time. No activity goes below its crash time.

## Worked example 1: the three-paper table where crashing never pays
<!-- bite: 82dd55b4-6e5b-4171-8c4b-a07995b32dfd -->

**Formula.** Slope $= (C_c - C_n)/(T_n - T_c)$ per activity; normal total $=$ sum of normal costs $+$ indirect per day $\times$ normal duration; then compare the cheapest *critical* slope with the indirect cost.

**Knowns:** activities A to D in the table below, indirect cost ₦3,500 per day.

**Want:** the normal duration and total, and whether any crash day pays $=$ ?

## The worked table
<!-- bite: 23d8e58a-8551-40ea-b5fb-6b2c8f7fcd20 -->

This table appears in 2019/20, 2023/24 and 2024/25. Four activities: A starts, B and C follow A, D follows C. The 2023/24 and 2024/25 numbers:

| Activity | After | Tn | Tc | Cn (N) | Cc (N) | Slope (N/day) |
| --- | --- | --- | --- | --- | --- | --- |
| A | - | 4 | 2 | 4,000 | 14,000 | 5,000 |
| B | A | 8 | 5 | 1,000 | 11,000 | 3,333 |
| C | A | 5 | 4 | 4,000 | 18,000 | 14,000 |
| D | C | 5 | 3 | 2,000 | 13,000 | 5,500 |

Check B's slope: (11,000 − 1,000) / (8 − 5) = 10,000 / 3 = 3,333.

## Normal duration and normal cost
<!-- bite: e77e874f-8558-405b-9b76-b311d9fe812d -->

The two paths are A-B = 4 + 8 = 12 days and A-C-D = 4 + 5 + 5 = **14 days**. So the normal duration is **14 days**, critical path A-C-D.

The normal direct cost is the sum of the normal costs: 4,000 + 1,000 + 4,000 + 2,000 = **N11,000**. With a fixed cost of N3,500 per day, the normal total cost is 11,000 + 3,500 × 14 = **N60,000**.

## Should we crash it?
<!-- bite: 6d55e211-e948-4229-a61a-d005a47b2f38 -->

Run step 3. The critical activities are A, C and D, with slopes 5,000, 14,000 and 5,500. The cheapest is A at N5,000 a day. But a day of overhead saves only N3,500. Every critical day costs more than it saves, so **crashing never pays here**: the cheapest plan is the normal 14 days at N60,000.

B has the cheapest slope of all (3,333), and it would pay, but B isn't critical. Crashing it would only add float to A-B.

If the owner insisted on 13 days anyway, you'd crash A by one day (the cheapest critical), and the total would be 60,000 + 5,000 − 3,500 = N61,500.

## Worked example 2: the 2019/20 table where crashing pays
<!-- bite: 45ec392c-d8aa-4d36-9356-b1b8e129b96b -->

**Formula.** The same six steps on the 2019/20 numbers below: recompute slopes, the normal total, then buy days while the cheapest critical slope stays below ₦4,500 per day, rechecking paths after each day.

**Knowns:** the same four activities with crash times A $1$, B $3$, C $2$, D $2$ days and the same normal and crash costs, at ₦4,500 per day indirect.

**Want:** the cheapest duration and its total cost $=$ ?

## The 2019/20 version: crashing pays
<!-- bite: eb0f0897-a0ad-45ba-ab98-3e55d0006f73 -->

The 2019/20 paper uses the same four activities with different numbers: A 3 to 1, B 7 to 3, C 4 to 2, D 5 to 2, the same normal and crash costs, and a fixed cost of **N4,500** per day.

1. **Slopes**: A 10,000/2 = 5,000; B 10,000/4 = 2,500; C 14,000/2 = 7,000; D 11,000/3 = 3,667.
2. **Normal**: A-B = 10, A-C-D = **12 days**. Total = 11,000 + 4,500 × 12 = **N65,000**.
3. **Day 1**: the cheapest critical slope is D at 3,667, below 4,500. Crash D: 11 days, A-C-D = 11, A-B = 10. Total = 65,000 + 3,667 − 4,500 = N64,167.
4. **Day 2**: crash D again: 10 days, and now both paths are 10. Total = **N63,333**.
5. **Day 3**: both paths must shorten. The cheapest way is A (on both) at 5,000, above 4,500. **Stop.**

The cheapest plan is **10 days at N63,333**, N1,667 less than doing nothing. Same table shape, different overhead, opposite answer. That's why the comparison between slope and overhead is the heart of the method.

## Worked example 3: a tie from the start, crashed on the shared activity
<!-- bite: cb4db3c0-7ec6-4a19-9f5c-ddb4ad83671a -->

**Formula.** The six steps, with step 4 doing the work here: after day 1 the paths tie, so each following day must shorten both — and the shared activity D, lying on both paths, is usually the cheapest way to do that.

**Knowns:** A ($T_n 4$, $T_c 2$; ₦1,000 → ₦1,200, slope $100$) starts the project. B ($3 \to 1$; ₦500 → ₦600, slope $50$) and C ($3 \to 1$; ₦400 → ₦560, slope $80$) follow A. D ($2 \to 1$; ₦300 → ₦360, slope $60$) follows both B and C. Indirect cost is $₦200$ per day, throughout in naira.

**Want:** the full crash table and the optimum duration $=$ ?

## Worked example 3 continued: day by day to the limit
<!-- bite: e0df53a4-2e65-4050-9620-841c78c2c524 -->

| Duration | Day bought | Direct | Indirect | Total |
|---|---|---|---|---|
| $9$ (normal) | — | $₦2{,}200$ | $₦1{,}800$ | $₦4{,}000$ |
| $8$ | D (shared, $60$) | $₦2{,}260$ | $₦1{,}600$ | $₦3{,}860$ |
| $7$ | A, on both paths ($100$) | $₦2{,}360$ | $₦1{,}400$ | $₦3{,}760$ |
| $6$ | A again ($100$) | $₦2{,}460$ | $₦1{,}200$ | $₦3{,}660$ |
| $5$ | B and C together ($50 + 80$) | $₦2{,}590$ | $₦1{,}000$ | $₦3{,}590$ |
| $4$ (full crash) | B and C again ($130$) | $₦2{,}720$ | $₦800$ | $\mathbf{₦3{,}520}$ |

## Seeing worked example 3 continued
<!-- bite: 336471e8-ef3e-40b3-95c1-e2f397b4b73e -->

![Total cost in thousands of naira against duration for a four-activity project crashed from 9 to 4 days, falling at every step from 4.0 to 3.52, so the optimum is the shortest duration reached](images/ps-crash-mini.svg)

Both paths start tied at $9$ days (A-B-D and A-C-D), so day 1 goes to D — on both paths at once for $60$, cheaper than B-plus-C at $130$. Every later day also pays, because each slope ($60$, $100$, then $130$ for the pair) stays below the $₦200$ daily overhead. The optimum is full crash at $4$ days: unusually, the U here is still falling when the activities run out of crash room, so the limit, not the overhead, stops the algorithm.

## Common pitfalls
<!-- bite: 36f519aa-eb97-4b70-a4f4-ef6775446bfd -->

1. **Crashing the cheapest activity overall instead of the cheapest critical one.** B in the first table is the trap.
2. **Forgetting to recheck the paths after each day.** Ties appear, and step 4 then changes the cost of a day.
3. **Stopping at the normal total cost when asked for the optimum.** Run the algorithm and show the total at each duration.
## Common pitfalls continued
<!-- bite: fba12291-003d-4304-baed-b2e8e7e4cb67 -->

4. **Crashing one tied path only.** After a tie, shortening a single path leaves the other setting the finish; the money buys no day. Compare one shared activity against one activity on each path (worked example 3).
5. **Buying days past a crash limit because the slope is cheap.** $T_c$ caps every activity, critical or not; check it before each purchase, as with B and D in [[planning-and-scheduling/26-crashing-3|lesson 26]].
6. **Stopping at the first expensive day without showing the table.** The optimum is read off the totals at every duration — including the day that turns upward, which proves where the bottom was.

The next lesson runs the algorithm on a bigger network, where three paths end up tied, and builds the full cost table.

## Limits: greedy day-by-day is a heuristic with a table for a proof
<!-- bite: fdbb7729-63f3-4923-a4c4-fe945ec6818c -->

- **Cheapest-first is greedy.** Buying the cheapest day each time is the exam's method and usually lands on the optimum for hand-sized networks, but the algorithm's guarantee comes from the full table of totals, not from greed alone.
- **Slopes are assumed constant.** Each activity's per-day price is one straight line from normal to crash; real crashing often dearens day by day, which would bend the totals upward sooner.
- **Indirect cost must be per day.** If the fixed cost were a lump sum, no day bought would save overhead and crashing would never pay — state the per-day reading, as [[planning-and-scheduling/26-crashing-3|lesson 26]] does.

## Check your understanding
<!-- bite: 78c2197f-1b9b-48f0-a6d0-1edc138c39e1 -->

Try each one before you open the answer.

1. <!-- q: exact id="3c8e5a17" answer="6250" accept="6,250" -->
   X (5 days, N1,000; crash 3 days, N1,600) starts the project. Y (4 days, N500; crash 3 days, N700) and Z (6 days, N900; crash 4 days, N1,700) both follow X. Indirect cost is N350 per day. What is the normal total cost, in naira?

   <details><summary>Answer</summary>

   6,250. Normal duration is X-Z = 11 days (X-Y is 9). Direct cost 1,000 + 500 + 900 = 2,400. Total = 2,400 + 350 × 11 = 6,250.

   </details>

2. <!-- q: exact id="a1f704d9" answer="300" -->
   X (5 days, N1,000; crash 3 days, N1,600) starts the project. Y and Z both follow X; Z is on the critical path. What is X's cost slope, in naira per day?

   <details><summary>Answer</summary>

   300: (1,600 − 1,000) / (5 − 3).

   </details>

3. <!-- q: exact id="e0b9c362" answer="9" -->
   X (5 days, N1,000; crash 3 days, N1,600) starts the project. Y (4 days, N500; crash 3 days, N700) and Z (6 days, N900; crash 4 days, N1,700) both follow X. Indirect cost is N350 per day. What duration gives the lowest total cost?

   <details><summary>Answer</summary>

   9 days. Slopes: X 300, Y 200, Z 400. Critical path X-Z. Crash X (300 < 350) twice: 11 → 9 days, total 6,250 − 2 × 50 = 6,150. Next, only Z can shorten X-Z, at 400 > 350, so stop. (Y is never critical, so its cheap slope doesn't matter.)

   </details>

4. <!-- q: mcq id="7e2d5f80" -->
   After crashing, two paths are both critical at 15 days. You want 14 days. What must you do?

   - [ ] Crash the cheapest activity on either path by one day
   - [x] Shorten both paths by a day: one activity on each, or one activity they share, whichever is cheaper
   - [ ] Stop, because a tie can't be crashed
   - [ ] Crash a non-critical activity

   <details><summary>Answer</summary>

   Both paths must come down, or the other still sets 15 days. Compare the cost of one shared activity against the sum of one on each.

   </details>

5. <!-- q: open id="4b6c9e1f" -->
   In a crash table, the activity with the lowest cost slope of all is not on the critical path. Why shouldn't you crash it?

   <details><summary>Answer</summary>

   The project's duration is set by the critical path. Shortening a non-critical activity only increases its float; the project still takes as long as before, so the extra money buys nothing.

   </details>

## Check your understanding: worked problems
<!-- bite: e8d94a40-e9a3-4b03-90a0-2360884fb4d4 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9ff2ea90" answer="8000" accept="8,000" -->
   A project: A costs N1,500 normally and takes 4 days. B (2,500) and C (1,000) both follow A; B takes 3 days and C takes 6 days. Indirect cost is N300 per day. What is the normal total cost, in naira?

   <details><summary>Answer</summary>

   **N8,000**. Paths are A-B $= 7$ and A-C $= 10$ days, so the duration is $10$. Direct cost is $1{,}500 + 2{,}500 + 1{,}000 = 5{,}000$; total $= 5{,}000 + 300 \times 10 = 8{,}000$.

   </details>

2. <!-- q: exact id="af9a6930" answer="8" -->
   A project takes 10 days with total cost N8,000. Indirect cost is N400 per day. The cheapest critical day costs N250 per day and can be bought twice; the next day would cost N600 per day. What duration gives the lowest total cost?

   <details><summary>Answer</summary>

   **8 days**. Each of the two cheap days saves $400 - 250 = 150$, taking the total to $8{,}000 - 300 = 7{,}700$ at $8$ days. The next day costs $600$ to save $400$, so stop there.

   </details>

## Before moving on
<!-- bite: 78a857b2-4917-4c45-8787-fc166afbf728 -->

You can run the algorithm, handle ties and find the cheapest duration. **Next:** [[planning-and-scheduling/26-crashing-3|26 — Crashing 3: A Software Project, Step by Step]].

## Related
<!-- bite: 245d1df2-9f4f-4512-bb8e-ea6f16f9320c -->

- Previous: [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]] — the slopes and the two rules this algorithm applies.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 0692ba9b-3c92-4766-9c30-7cb7ba510cd1 -->

**Level:** Intermediate. **Covers:** the six-step algorithm, ties between paths, and the A to D crash table in both versions, plus a fresh tied-from-the-start network crashed to its limit.

**Where it sits:** in part 6 (crashing). Part 2 of 3 on crashing.

**Source:** the author's own SSG 513 study notes, section 6. The full crashing run on the 2019/20 numbers (10 days, N63,333) is added for this lesson; the notes stop at the normal cost. Every figure is checked in `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, both paper tables labelled as worked examples 1 and 2, a third asserted example (tied paths crashed on the shared activity, with its cost curve), pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
