---
id: 7e77fff1-fcbc-497e-8a96-19175d551264
---

# Priority Rules 2: Scaling and the Composite Allocation Factor

**Scaling puts different priority scores on the same 0 to 100 range, so they can be weighted and added into one composite allocation factor (CAF).**

## Before you start
<!-- bite: fb3d6383-bc13-42e7-a06b-399b7db984a8 -->

You should have read [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]].

After this lesson you will be able to:

1. scale RAF and SAF to a range out of 100;
2. combine them into CAF with a weight, and scale CAF;
3. rank a set of activities by priority, as in the 2019/20 exam question.

## What scaling does
<!-- bite: d9c93a59-8541-44da-b749-f0df86ba3f1c -->

RAF is 0.25 and SAF is 4.33 — how do you blend two scores on wildly different scales into one ranking?

Last lesson ended with a problem: RAF is a small decimal, SAF is a number of weeks. Scaling fixes it by turning each into "how big is this compared with the biggest one", on the same 0 to 100 range. Then a weight decides how much each matters.

## Think of it like this
<!-- bite: 24a9b9bf-0d3f-4229-b496-4f59bf77b92d -->

Think of converting currencies before a trip. Naira amounts and dollar amounts cannot be added as raw numbers — the larger-looking pile is not necessarily the larger value. You convert both at the exchange rate into one currency, and *then* compare. Exam marks work the same way: a raw score out of $10$ and a raw score out of $100$ are scaled to percentages before they can be averaged sensibly.

Scaling RAF and SAF is the currency conversion: each becomes "percent of the biggest one in this set", on a common $0$ to $100$ range, and only then does the weight $w$ blend them fairly.

**Where the analogy stops working.** Exchange rates are set by a market; scaling divisors are set by the activities themselves — the largest RAF in *this* set. Add one bigger activity to the set and every scaled score shrinks, even though nobody's work changed. Scaled scores rank within a set, never across different projects.

## Terms used in scaling and CAF
<!-- bite: 4895afd1-e148-4f44-a401-bbaca7b3765d -->

1. **Scaled RAF**: This is $RAF_i / \max RAF \times 100$, so the biggest RAF in the set scores $100$ and the rest are percentages of it.
2. **Scaled SAF**: This is SAF scaled in two halves of $50$: duration against the longest duration, plus $s/t$ against the largest $s/t$.
3. **CAF (composite allocation factor)**: This is the weighted blend $w \times \text{Scaled RAF} + (1 - w) \times \text{Scaled SAF}$, with $w$ the planner's weight on resource share.
4. **Scaled CAF**: This is $CAF_i / \max CAF \times 100$, the final ranking score out of $100$. Higher means scheduled earlier when ready.

## Priority rules on one page
<!-- bite: dcce19c5-0278-4567-9db4-87b05a1ebfe9 -->

1. **Raw scores** for every activity, from [[planning-and-scheduling/30-priority-rules-1|lesson 30]]: $RAF = \frac{1}{t}\sum_j \frac{x_j}{y_j}$ and $SAF = t + \frac{s}{t}$, with $s = \frac{b - a}{6}$.
2. **Scaled RAF** $= \frac{RAF}{\max RAF} \times 100$. The largest RAF scores $100$.
3. **Scaled SAF** has two halves worth $50$ each: $\frac{t}{\max t} \times 50 + \frac{s/t}{\max (s/t)} \times 50$.
4. **CAF** $= w \times \text{Scaled RAF} + (1 - w) \times \text{Scaled SAF}$, with the weight $w$ on RAF.
5. **Scaled CAF** $= \frac{CAF}{\max CAF} \times 100$. The highest scaled CAF is the highest priority; that order goes into Brooks' algorithm.

**Shortcuts and traps:** each "max" is over every activity in the question. The top activity on each scale scores exactly $100$ (or $50$ per SAF half), a quick check. SAF uses $s$, not the variance. Always state the $w$ you used.

## Seeing the ranking CAF produces
<!-- bite: a8530c3a-c47c-4ce4-8a07-790f905c9bfc -->

![Scaled CAF ranking of the eight 2019/20 tasks: D and H tie at 100, then E 71.2, C 68.5, B 62.3, G 58.4, F 53.4 and A 48.1](images/ps-caf-rank.svg)

That bar chart is the finished ranking of worked example 1 below — every value computed from the raw RAF and SAF scores by steps 2 to 5 above. Read it after working task A through by hand.

## Worked example 1: the 2019/20 eight-task ranking
<!-- bite: a348392f-1929-48c4-85a4-785f1aff5c97 -->

**Formula.** Scaled RAF, two-part Scaled SAF, CAF with $w = 0.6$ on RAF, then Scaled CAF — each as in the formulas above.

**Knowns:** the eight tasks with $a, m, b$, staff needs, availability $(8, 10)$ and $w = 0.6$, in the next section.

**Want:** every scaled score and the priority order $=$ ?

## The worked example: the data
<!-- bite: 4a62c3a2-6c13-44ba-bbba-4ea825df90dd -->

The 2019/20 paper (Question 1c) gives eight development tasks with PERT times in weeks and two types of staff: Type 1 technical (8 available) and Type 2 supportive (10 available). The weight is w = 0.6 on RAF.

| Task | After | a, m, b | t | s | Type 1 | Type 2 |
| --- | --- | --- | --- | --- | --- | --- |
| A Hardware selection | - | 4, 6, 7 | 5.83 | 0.50 | 4 | 5 |
| B Software design | - | 3, 4, 7 | 4.33 | 0.67 | 6 | 3 |
| C Install hardware | A | 2, 3, 4 | 3.00 | 0.33 | 4 | 5 |
| D Code and test | B | 1, 2, 4 | 2.17 | 0.50 | 5 | 4 |
| E File take-on | B | 1, 3, 4 | 2.83 | 0.50 | 3 | 5 |
| F Write user manual | - | 8, 10, 14 | 10.33 | 1.00 | 6 | 6 |
| G User training | E, F | 3, 3, 3 | 3.00 | 0.00 | 5 | 4 |
| H Install and test | C, D | 1, 2, 4 | 2.17 | 0.50 | 5 | 4 |

## Following task A through
<!-- bite: bd04af65-9ed3-454a-8550-d4ea01601ee1 -->

1. **RAF**: (1/5.83) × (4/8 + 5/10) = 1/5.83 = **0.171**. The largest RAF is 0.473 (D and H), so scaled RAF = 0.171 / 0.473 × 100 = **36.2**.
2. **Scaled SAF**: the duration part is 5.83 / 10.33 × 50 = 28.2 (F is longest at 10.33). s/t = 0.50 / 5.83 = 0.086; the largest s/t is 0.231 (D and H), so the second part is 0.086 / 0.231 × 50 = 18.6. Together: 28.2 + 18.6 = **46.8**.
3. **CAF**: 0.6 × 36.2 + 0.4 × 46.8 = **40.5**.
4. **Scaled CAF**: the largest CAF is 84.2 (D and H), so 40.5 / 84.2 × 100 = **48.1**.

## All eight tasks
<!-- bite: ec360dde-4abd-4021-ad37-02daa8a5a79e -->

| Task | RAF | Scaled RAF | Scaled SAF | CAF | Scaled CAF |
| --- | --- | --- | --- | --- | --- |
| A | 0.171 | 36.2 | 46.8 | 40.5 | 48.1 |
| B | 0.242 | 51.2 | 54.3 | 52.5 | 62.3 |
| C | 0.333 | 70.5 | 38.6 | 57.7 | 68.5 |
| D | 0.473 | 100.0 | 60.5 | 84.2 | 100.0 |
| E | 0.309 | 65.3 | 51.9 | 59.9 | 71.2 |
| F | 0.131 | 27.6 | 71.0 | 45.0 | 53.4 |
| G | 0.342 | 72.2 | 14.5 | 49.1 | 58.4 |
| H | 0.473 | 100.0 | 60.5 | 84.2 | 100.0 |

The priority order is **D and H (tied at 100), E, C, B, G, F, A**. The tie doesn't matter: H can't start until C and D are both done, so they never compete.

## Reading the ranking
<!-- bite: 1b4d73fa-540b-4b5a-a76e-538496dcf709 -->

Look at what the score rewards. D and H are short tasks that grab a big share of the staff and are fairly uncertain: get them done and out of the way. F, the 10-week manual, has the highest scaled SAF (71.0) but the lowest RAF, so with w = 0.6 favouring RAF it ranks near the bottom. Change w and the order changes: that's the planner's choice.

The scores are ready. Next lesson uses them to build the actual schedule with Brooks' algorithm.

## Worked example 2: two tasks, scaled and blended from scratch
<!-- bite: bc7aa7a3-92c7-4240-87a0-00ca40433d6a -->

**Formula.** $RAF = (1/t)\sum x/y$; Scaled RAF against the set's largest RAF; Scaled SAF in two halves of $50$; $CAF = w \times \text{Scaled RAF} + (1-w) \times \text{Scaled SAF}$ at $w = 0.5$; then Scaled CAF.

**Knowns:** availability $(4, 6)$ of the two staff types, $w = 0.5$. Task P: $a,m,b = 2,3,10$, needs $(2, 3)$. Task Q: $a,m,b = 4,4,4$, needs $(4, 1)$.

**Want:** $t$, $s$, RAF, both scaled scores, CAF and Scaled CAF for each, and the ranking $=$ ?

## Worked example 2 continued: P wins on uncertainty, Q on appetite
<!-- bite: e914c12c-bb34-4ec0-ad60-bc4187f5b33b -->

$t_P = (2 + 12 + 10)/6 = 4$, $s_P = (10 - 2)/6 = 1.333$. $t_Q = 4$, $s_Q = 0$. Then:

| Task | RAF | Scaled RAF | Scaled SAF | CAF | Scaled CAF |
|---|---|---|---|---|---|
| P | $(1/4)(2/4 + 3/6) = 0.25$ | $0.25/0.2917 \times 100 = 85.7$ | $(4/4)50 + (0.333/0.333)50 = 100$ | $0.5(85.7) + 0.5(100) = \mathbf{92.9}$ | $\mathbf{100}$ |
| Q | $(1/4)(4/4 + 1/6) = 0.2917$ | $100$ | $(4/4)50 + 0 = 50$ | $0.5(100) + 0.5(50) = 75$ | $75/92.857 \times 100 = 80.8$ |

P ranks first under an even weight, carried by its uncertainty half of Scaled SAF. Q grabs more resources (higher RAF) but is perfectly certain, so its SAF half collapses to the duration part alone.

## Worked example 3: change the weight, change the winner
<!-- bite: b85029b4-0053-404d-9f8c-50ff2c8b9ca9 -->

**Formula.** The same blend with $w = 0.8$ on RAF instead of $0.5$; Scaled CAF recomputed against the new largest CAF.

**Knowns:** worked example 2's scaled scores — P: Scaled RAF $85.7$, Scaled SAF $100$; Q: $100$ and $50$.

**Want:** both CAFs and the new ranking $=$ ?

| Task | CAF at $w = 0.8$ | Scaled CAF |
|---|---|---|
| P | $0.8(85.7) + 0.2(100) = 88.6$ | $88.6/90 \times 100 = 98.4$ |
| Q | $0.8(100) + 0.2(50) = \mathbf{90}$ | $\mathbf{100}$ |

The ranking flips: favouring resource appetite at $w = 0.8$ puts Q first. Nothing about the tasks changed — only the planner's stated preference, carried by one weight. That is why an exam answer must always name its $w$.

## Common pitfalls
<!-- bite: 1600cd4e-e66b-4cae-9587-84b1745f1d4a -->

1. **Scaling SAF in one piece.** It is two parts, each scaled to 50.
2. **Putting w on the wrong term.** Read the question: here w = 0.6 is on RAF.
3. **Forgetting the final scaling of CAF.** The exam asks for scaled CAF.
4. **Rounding too early.** Keep three decimals until the end.
5. **Scaling against the wrong maximum.** Each score divides by the largest *of that same score* in the set — Scaled RAF by max RAF, Scaled SAF parts by max $t$ and max $s/t$, Scaled CAF by max CAF.
6. **Reusing last question's scaled values at a new weight.** Changing $w$ changes every CAF and the final scaling divisor (worked example 3); recompute the blend, do not rescale the old answer.

## Limits: scaled scores rank a set, nothing more
<!-- bite: b9564af2-17f6-4707-937d-ead873028270 -->

- **Scaling is relative to the set.** Adding one huge activity rescales every score in the set, though no task changed. Scaled CAF compares activities, never projects across different sets.
- **The weight is a preference, declared.** Worked example 3 flips a ranking by moving $w$ from $0.5$ to $0.8$. There is no correct $w$ in the arithmetic; the question or the planner supplies it.
- **A ranking is not a schedule.** Scores decide among *ready* activities only; Brooks' algorithm (next lessons) turns the ranking into start times under the actual staff limits.

## Check your understanding
<!-- bite: 22ce187b-356c-40f4-b88e-92f3525af041 -->

Try each one before you open the answer.

1. <!-- q: exact id="4c7e9b21" answer="85.7143" sigfigs="3" -->
   Two activities have RAF 0.25 and 0.2917. What is the scaled RAF of the first?

   <details><summary>Answer</summary>

   85.7: 0.25 / 0.2917 × 100.

   </details>

2. <!-- q: exact id="a90d3f65" answer="100" -->
   Two activities, each 4 weeks long. P has s/t = 0.333; Q has s/t = 0. What is P's scaled SAF?

   <details><summary>Answer</summary>

   100: (4/4) × 50 + (0.333/0.333) × 50. P has both the longest time and the largest s/t.

   </details>

3. <!-- q: exact id="2e58c1b7" answer="92.8571" sigfigs="3" -->
   An activity has scaled RAF 85.71 and scaled SAF 100. With w = 0.5 on RAF, what is its CAF?

   <details><summary>Answer</summary>

   92.9: 0.5 × 85.71 + 0.5 × 100.

   </details>

4. <!-- q: exact id="f6a14e08" answer="80.7692" sigfigs="3" -->
   Two activities have CAF 92.86 and 75.0. What is the scaled CAF of the second?

   <details><summary>Answer</summary>

   80.8: 75.0 / 92.86 × 100.

   </details>

5. <!-- q: open id="7b3d0c92" -->
   Two tasks tie at a scaled CAF of 100, but one of them has the other's predecessor among its own predecessors. Why doesn't the tie matter when scheduling?

   <details><summary>Answer</summary>

   Priority only matters when two activities are ready at the same moment and compete for resources. If one can't start until the other's chain is finished, they are never ready together, so they never compete, and the tie never has to be broken.

   </details>

## Check your understanding: worked problems
<!-- bite: 3a55abc2-e8a4-45ba-8be9-b26e71d48889 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="fd221f01" answer="75" -->
   Two activities have RAF 0.18 and 0.24. What is the scaled RAF of the first?

   <details><summary>Answer</summary>

   **75**: $0.18 / 0.24 \times 100 = 75$.

   </details>

2. <!-- q: exact id="84873941" answer="82.5" sigfigs="3" -->
   An activity has scaled RAF 60 and scaled SAF 90. With w = 0.25 on RAF, what is its CAF?

   <details><summary>Answer</summary>

   **82.5**: $0.25 \times 60 + 0.75 \times 90 = 15 + 67.5 = 82.5$.

   </details>

## Before moving on
<!-- bite: 290514c7-33cb-4bbe-b119-ac1f137d5238 -->

You can scale RAF and SAF, build CAF and rank activities. **Next:** [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1: Serial Priority Scheduling]].

## Related
<!-- bite: 8619225d-e4fe-4278-ac1e-91707ce4ba0c -->

- Previous: [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]] — the raw RAF and SAF scores scaled here.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 2ab88a48-c2e5-44a4-bb18-1db9d06ea967 -->

**Level:** Intermediate to advanced. **Covers:** scaled RAF, scaled SAF, CAF and scaled CAF, worked in full for the 2019/20 question, plus a fresh two-task blend and a weight-change ranking flip.

**Where it sits:** in part 7 (resources). Part 5 of 7 on resources; part 2 of 2 on priority rules.

**Source:** the author's own SSG 513 study notes, section 7. Every value in the table is recomputed in `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, a ranking bar chart beside the scaling formulas, the 2019/20 table labelled as worked example 1, two further asserted examples (a fresh blend and a weight flip), pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
