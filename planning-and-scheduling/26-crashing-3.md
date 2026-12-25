---
id: ab9548ff-1793-4da3-b143-b57e9542ba21
---

# Crashing 3: A Software Project, Step by Step

**This worked example crashes the 2023/24 software project — seven activities, three paths tied at 12 days — one day at a time to its cheapest total cost.**

## Before you start
<!-- bite: 17fdffe0-d74a-4f0c-b6dc-b35752f3bd54 -->

You should have read [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

After this lesson you will be able to:

1. crash a larger network through several ties;
2. build the table of direct, indirect and total cost at each duration;
3. find the minimum-cost duration and compare it with normal and full crash.

## What this example is
<!-- bite: a0de2331-8f38-4287-9da0-fba277dbff31 -->

Seven activities, three paths ending tied at 12 days — which day do you buy next, and when is the cheapest stopping point?

The 2023/24 paper (Question 1) is the biggest crashing question in the past papers, worth about 20 marks. Costs are in thousands of naira, and the fixed cost is taken as N100 thousand **per day** (see the note at the end).

| Activity | After | Tn | Tc | Cn | Cc | Slope per day |
| --- | --- | --- | --- | --- | --- | --- |
| A | - | 5 | 4 | 100 | 200 | 100 |
| B | A | 3 | 2 | 300 | 350 | 50 |
| C | A | 2 | 1 | 200 | 325 | 125 |
| D | B, C | 2 | 1 | 250 | 300 | 50 |
| E | C | 1 | 1 | 400 | 400 | cannot crash |
| F | D | 4 | 2 | 500 | 900 | 200 |
| G | E | 4 | 2 | 150 | 350 | 100 |

## Think of it like this
<!-- bite: 852680ea-6d33-4342-9fd6-ef928b9cd14c -->

Think of an auction where the lots are days. Each round, the auctioneer offers to sell you one day off the finish — but the price is set by the cheapest activity that shortens *every* path still setting the finish, and the lots run out one activity at a time as each hits its crash limit. Early lots are bargains, cheaper than the overhead they save. Late lots cost more than they save. The skill is knowing which lot is on offer in each round, and stopping while the buying is still winning.

**Where the analogy stops working.** Auction lots do not multiply: here, crashing one activity can create a tie, after which the next lot genuinely becomes a bundle — one activity on each tied path, or the single activity they share. [[planning-and-scheduling/25-crashing-2|Lesson 25]]'s mini example met that bundle; this lesson meets it three paths deep.

## Terms used in a full crashing run
<!-- bite: 52b82e14-b8f7-4015-82f6-8ffaded52201 -->

1. **Full crash**: This is every activity at its crash time. The all-crashed direct cost can exceed the cheapest way to reach that same duration, because unneeded activities need not crash.
2. **Optimum duration**: This is the duration with the lowest total cost in the table. Two durations can tie for it, as $12$ and $11$ days do below.
3. **Crash table**: This is the row-by-row record of duration, direct cost, indirect cost and total cost at each step of the algorithm.
4. **Fixed (indirect) cost per day**: This is the overhead charged per day of project duration. The whole method turns on reading it as per day.

## Worked example 1: the software project, day by day
<!-- bite: 102f0287-b4e3-423c-b2db-b54c18d5bc33 -->

**Formula.** The six steps of [[planning-and-scheduling/25-crashing-2|lesson 25]], with ties handled by crashing a shared activity or one activity per tied path, whichever bundle is cheapest; totals from direct $+$ $₦100$k per day $\times$ duration.

**Knowns:** the seven-activity table above, a 20-mark 2023/24 question.

**Want:** the normal plan, the day-by-day totals, the optimum duration, and the full-crash comparison $=$ ?

## The normal plan
<!-- bite: add8cea0-c147-4090-bb54-89bd077a5dda -->

1. **Normal direct cost**: 100 + 300 + 200 + 250 + 400 + 500 + 150 = **N1,900k**.
2. **Paths**: A-B-D-F = 5 + 3 + 2 + 4 = **14**; A-C-D-F = 13; A-C-E-G = 12.
3. **Critical path**: A-B-D-F, normal duration **14 days**.
4. **Normal total cost**: 1,900 + 100 × 14 = **N3,300k**.

## Days 1 and 2
<!-- bite: 7d132c31-43e3-49ca-bcb3-4672eb4756b1 -->

**Day 1.** Critical: A, B, D, F with slopes 100, 50, 50, 200. B and D tie at 50; take B. Crash B by one day (B is now at its crash time, 2).

Paths now: A-B-D-F = 13, A-C-D-F = 13, A-C-E-G = 12. **Two critical paths.** Total = 1,950 + 1,300 = N3,250k.

**Day 2.** Both 13-day paths must shorten. D lies on both, at 50. Crash D by one day (D is now at its crash time, 1).

Paths now: 12, 12, 12. **All three paths are critical.** Total = 2,000 + 1,200 = **N3,200k**.

## Days 3 to 5
<!-- bite: 81ef348a-02c9-42ca-9b18-929acf88046b -->

Pause and predict: with all three paths tied, what is the cheapest way to save another day?

**Day 3.** A lies on all three paths, at 100. Crash A by one day. Total = 2,100 + 1,100 = **N3,200k**. The day cost 100 and saved 100: it only breaks even.

**Day 4.** A is at its limit (4), and B and D are too. Path A-B-D-F can now only shorten through F (200). Path A-C-E-G needs G (100), or C (125) which also shortens A-C-D-F. Cheapest: F + G = 300 for one day. Total = 2,400 + 1,000 = N3,400k.

**Day 5.** The same again, F + G = 300. F and G are now both at their crash times. Total = 2,700 + 900 = N3,600k. Nothing on A-B-D-F can shorten any further, so **9 days is the shortest possible**.

## The cost table
<!-- bite: 21179117-bd15-4690-b2de-405913b34286 -->

| Duration (days) | Direct (N'000) | Indirect at 100/day | Total (N'000) |
| --- | --- | --- | --- |
| 14 (normal) | 1,900 | 1,400 | 3,300 |
| 13 | 1,950 | 1,300 | 3,250 |
| **12** | 2,000 | 1,200 | **3,200** |
| **11** | 2,100 | 1,100 | **3,200** |
| 10 | 2,400 | 1,000 | 3,400 |
| 9 (full crash) | 2,700 | 900 | 3,600 |

## Reading the result
<!-- bite: 514bceab-67a1-499d-85e2-ef7c014a5ad2 -->

![Total, direct and indirect cost against duration for the software project from 9 to 14 days: direct cost rises from 1,900 at 14 days to 2,700 at 9 days, indirect cost falls from 1,400 to 900, and total cost bottoms out at 3,200 at both 11 and 12 days](images/ps-crash-software.svg)

1. **The minimum total cost is N3,200k**, at 12 days (11 days costs the same).
2. **Full crash costs N3,600k**, N400k more than the minimum and N300k more than doing nothing. The fastest plan is not the cheapest plan.
3. **"Crash all" versus "crash what's needed".** Putting every activity at its crash time costs N2,825k direct. But C doesn't need crashing to reach 9 days, so the cheapest way to get 9 days costs N2,700k. If the paper asks for the "all crashed" cost, give N2,825k and add this point.

## Worked example 2: a chain with no ties at all
<!-- bite: 5afd9836-4418-4125-a30f-7d6805b7e7dc -->

**Formula.** The same six steps on a single chain, where step 4 never bites: there is only one path, so each day is simply the cheapest slope among the activities still above their crash times.

**Knowns:** A ($T_n 4 \to T_c 2$; $₦2{,}000 \to ₦2{,}600$, slope $300$), then B ($5 \to 3$; $₦3{,}000 \to ₦3{,}400$, slope $200$), then C ($3 \to 2$; $₦1{,}500 \to ₦2{,}300$, slope $800$), in series. Indirect cost is $₦400$ per day.

**Want:** the crash table and the optimum duration $=$ ?

## Worked example 2 continued: one path, bought day by day
<!-- bite: ef4ac0b2-28cb-48bd-b26a-12803fadc001 -->

| Duration | Day bought | Direct | Indirect | Total |
|---|---|---|---|---|
| $12$ (normal) | — | $₦6{,}500$ | $₦4{,}800$ | $₦11{,}300$ |
| $11$ | B ($200$) | $₦6{,}700$ | $₦4{,}400$ | $₦11{,}100$ |
| $10$ | B again ($200$) | $₦6{,}900$ | $₦4{,}000$ | $₦10{,}900$ |
| $9$ | A ($300$) | $₦7{,}200$ | $₦3{,}600$ | $₦10{,}800$ |
| $8$ | A again ($300$) | $₦7{,}500$ | $₦3{,}200$ | $\mathbf{₦10{,}700}$ |
| $7$ (full crash) | C ($800$) | $₦8{,}300$ | $₦2{,}800$ | $₦11{,}100$ |

## Seeing worked example 2 continued
<!-- bite: dfcdd45a-95fd-4fa5-893a-f82e9c2598dd -->

![Total cost in thousands of naira against duration for a three-activity chain crashed from 12 days, falling to a minimum of 10.7 at 8 days then rising to 11.1 at full crash on day 7](images/ps-crash-chain.svg)

B is bought twice while it is cheapest, then A twice; at $8$ days only C remains, at $800$ against $₦400$ overhead saved, so the algorithm stops even though C could still crash. Contrast worked example 1: one path, no ties, and the optimum is inside the range rather than at its end.

## Worked example 3: crash everything, or crash what's needed
<!-- bite: ac843363-2a75-4372-838e-ad865eee8c09 -->

**The rule in words.** Reaching the shortest duration does not require every activity at its crash time — only the activities on the paths that still set the finish. Crashing the rest spends money for no days.

**Knowns:** the software project's shortest duration is $9$ days. All activities at crash cost sum to $₦2{,}825$k direct. Activity C, crashed or not, is not needed to reach $9$ days: its crash cost exceeds its normal cost by $325 - 200 = ₦125$k. Indirect cost at $9$ days is $9 \times 100 = ₦900$k either way.

**Want:** the total at $9$ days both ways, and the waste $=$ ?

| Way to reach 9 days | Direct | Indirect | Total |
|---|---|---|---|
| Crash everything | $₦2{,}825$k | $₦900$k | $₦3{,}725$k |
| Crash only what's needed | $₦2{,}700$k | $₦900$k | $\mathbf{₦3{,}600}$**k** |

The $₦125$k difference is exactly C's unneeded crash premium. If an exam asks for the "all crashed" cost, report $₦3{,}725$k total ($₦2{,}825$k direct) — then add that the needed-only route reaches the same $9$ days for $₦3{,}600$k.

## The assumption to state
<!-- bite: 516e2e68-b54c-471f-8652-aaa0de3184e2 -->

The paper says "fixed cost of N100,000" without "per day". If it were a one-off lump sum, the normal total would be just 1,900 + 100 = N2,000k and crashing would never pay, since no overhead is saved. That would make the time-cost part pointless, so it is read as per day here. Write your reading in your answer.

That's crashing done: time traded for money. Part 7 turns to the other thing every plan so far has taken for granted, the workers and machines.

## Common pitfalls
<!-- bite: 42763e7b-b469-41e7-aaea-b09c4383179c -->

1. **Crashing B and then crashing B again past its limit.** Check Tc before each day.
2. **Missing the three-way tie.** After day 2 every path is 12, so day 3 must shorten all three.
3. **Calling 11 days "worse" than 12.** They cost the same; say both.
4. **Crashing one tied path and declaring a win.** With paths tied, the finish moves only when every tied path shortens — shared activity, or one from each (days 2 and 4 above).
5. **Quoting the all-crashed direct cost as the cost of the shortest duration.** Crashing only what is needed can reach the same duration cheaper, as C shows above.
6. **Running the algorithm past the overhead turn.** Worked example 2 stops at $8$ days with C still crashable; a slope above the daily indirect cost buys a dearer total, however satisfying the shorter duration looks.

## Limits: what a crash table assumes
<!-- bite: ce0cc9f6-750c-45f5-b970-604bec7c4954 -->

- **Constant slopes, per-day overhead.** Each activity's price per day is one straight line, and overhead is charged per day. [[planning-and-scheduling/24-crashing-1|Lesson 24]] flagged both simplifications; a stepwise slope or a lump-sum overhead changes where the table bottoms out.
- **Crash limits are hard.** Beyond $T_c$ an activity cannot shorten, however much is spent — in worked example 1 that limit, reached by F and G, is what fixes the $9$-day floor.
- **Greedy ties need the bundle comparison.** The cheapest day after a tie is a bundle price (shared activity versus one per path), and the table must show that comparison, as day 4 above does with F + G at $300$.

## Check your understanding
<!-- bite: c6143a16-9395-4c8c-ab6b-87890a5b4300 -->

Try each one before you open the answer.

1. <!-- q: exact id="5e9a3f02" answer="2400" accept="2,400" -->
   A project's direct cost is N1,800k at its normal 12 days. Indirect cost is N50k per day. What is its normal total cost, in thousands of naira?

   <details><summary>Answer</summary>

   2,400: 1,800 + 50 × 12.

   </details>

2. <!-- q: exact id="b27d0c84" answer="150" -->
   Three paths are tied as critical. Activity P (slope 150) lies on all three. Q (slope 60) lies on path 1 only, R (slope 40) on path 2 only and S (slope 70) on path 3 only. What is the cheapest cost to cut one day off the project?

   <details><summary>Answer</summary>

   150, by crashing P. Crashing Q, R and S together would cost 60 + 40 + 70 = 170.

   </details>

3. <!-- q: mcq id="f4c1e826" -->
   A crash table shows totals of 3,300, 3,250, 3,200, 3,200, 3,400 and 3,600 for durations 14 down to 9. What should you report?

   - [ ] 9 days, because it is fastest
   - [x] The minimum total cost, 3,200, at 12 or 11 days
   - [ ] 14 days, because it has the lowest direct cost
   - [ ] 10 days, the middle value

   <details><summary>Answer</summary>

   The minimum total is 3,200, reached at both 12 and 11 days.

   </details>

4. <!-- q: open id="0c6d8a39" -->
   A paper says "fixed cost of N100,000" with no "per day". Why does the reading matter for a crashing question?

   <details><summary>Answer</summary>

   If it is per day, every day cut saves N100,000 of overhead, so crashing can lower the total cost and there is a real minimum to find. If it is a one-off sum, shortening the project saves nothing, so crashing only adds cost and the normal plan is always cheapest. State which reading you use.

   </details>

## Check your understanding: worked problems
<!-- bite: 409ea880-30c7-4e5b-bd49-884146ce2c47 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="d1403b9e" answer="3800" accept="3,800" -->
   A project's normal direct cost is N2,600k at its normal duration of 15 days. Indirect cost is N80k per day. What is its normal total cost, in thousands of naira?

   <details><summary>Answer</summary>

   **3,800**: $2{,}600 + 80 \times 15 = 2{,}600 + 1{,}200 = 3{,}800$.

   </details>

2. <!-- q: exact id="980276f3" answer="9" -->
   A project takes 12 days with total cost N4,700k. Indirect cost is N100k per day. The cheapest critical day costs N60k per day and can be bought three times; the next day would cost N150k per day. What duration gives the lowest total cost?

   <details><summary>Answer</summary>

   **9 days**. Each cheap day saves $100 - 60 = 40$, taking the total to $4{,}700 - 3 \times 40 = 4{,}580$ at $9$ days. The next day costs $150$ to save $100$, so stop at $9$.

   </details>

## Before moving on
<!-- bite: b697e823-8335-43e1-b9bf-93d3ee0651ab -->

You can crash a network through several ties and build the full cost table. **Next:** [[planning-and-scheduling/27-resources-1|27 — Resources 1: Allocation, Loading, Scheduling and Workload]].

## Related
<!-- bite: ed9d7bbd-1546-4c43-a349-0e807777546c -->

- Previous: [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]] — the six steps and ties this lesson runs at full size.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 670e2951-5d6a-4b0a-98c6-f712edbb7548 -->

**Level:** Intermediate to advanced. **Covers:** the 2023/24 software crashing question in full: normal plan, day-by-day crashing, the cost table and the per-day assumption, plus a no-ties chain crashed to its optimum.

**Where it sits:** in part 6 (crashing). Part 3 of 3 on crashing.

**Source:** the author's own SSG 513 study notes, section 6 (worked example 2). The chart comes from `scripts/diagrams/planning_scheduling.py`, which reruns the crashing and checks every row. Brought to standard on 2026-12-13: an everyday picture, a terms list, the software project labelled as worked example 1, a second asserted example (a tie-free chain with its cost curve), pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
