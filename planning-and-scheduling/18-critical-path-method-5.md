---
id: 5b3de2cb-bac0-4447-83ef-41a0b8d6420f
---

# Critical Path Method 5: A Past-Paper Network From Start to Finish

**A full CPM exam answer is the network diagram, the forward and backward passes, the float table, the critical path and the project duration, laid out in that order.**

## Before you start
<!-- bite: 63958285-50d5-4cd8-a64b-d2aa0f747d13 -->

You should have read [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]].

After this lesson you will be able to:

1. lay out a full CPM answer in the order examiners expect;
2. check your answer three ways;
3. solve a new network of ten activities without help.

## What this lesson does
<!-- bite: 471d141f-6139-4bec-b35b-40db0ed81d23 -->

Ten activities, 10 to 15 marks for one question — in what order do you lay out the diagram, the passes and the checks so no mark escapes?

You have the pieces: draw the network ([[planning-and-scheduling/08-network-diagrams-1|lesson 08]]), forward pass ([[planning-and-scheduling/14-critical-path-method-1|lesson 14]]), backward pass and float ([[planning-and-scheduling/15-critical-path-method-2|lesson 15]]). In the exam they come as one question worth 10 to 15 marks, and the marks are spread over the diagram, the times table, the critical path and the duration. A good layout makes sure you collect every one.

## Think of it like this
<!-- bite: a0966fbd-c160-48b6-b14f-843d17e2c304 -->

Think of presenting a finished building to its owner on handover day. You do not just point and say "done": you walk the rooms in order, show the drawings, the measurements and the checklist, and end by naming the one thing that sets the handover date. A full CPM answer is that walkthrough on paper — diagram first, then the times that prove the date, then the path that causes it.

**Where the analogy stops working.** A building walkthrough is persuasion; an exam answer is evidence. Every number in the table must be recomputable from the diagram by the examiner, and the checks at the end exist because one arithmetic slip, repeated confidently, costs the whole question.

## Terms used in a full CPM answer
<!-- bite: a9035c97-5f94-4445-bf41-22ccfa94e98c -->

1. **Start node**: This is the box activities with no predecessor hang from, so the diagram has one beginning even when several activities start the project.
2. **End node**: This is the box activities that nothing waits for lead into, so several finishing activities still give one project finish.
3. **Critical path**: This is the chain of zero-float activities whose total duration equals the project time. State it with its length.
4. **Side path**: This is a route through the network shorter than the critical path. On a simple side path, each activity's float equals how much shorter that path is.

## Worked example 1: the 2024/25 software network, start to finish
<!-- bite: 335cffe5-88f5-46e6-b78b-d126f491e977 -->

**Formula.** Forward pass ($ES = \max$ predecessor EF, $EF = ES + t$), then backward pass ($LF = \min$ successor LS, $LS = LF - t$), float $= LS - ES$, checked three ways at the end.

**Knowns:** the ten-activity software project in weeks given in the next section.

**Want:** the diagram, the paths, the full times table, the duration and the critical path $=$ ?

## The question
<!-- bite: 0065b34c-92e8-445f-a534-42ee64362c61 -->

This is the network you'll solve, step by step.

The question is 2024/25 Question 4b, a software development project, in weeks:

1. **A**: 3 weeks, no predecessor.
2. **B**: 5 weeks, no predecessor.
3. **C**: 7 weeks, no predecessor.
4. **D**: 8 weeks, after A.
5. **E**: 5 weeks, after B.
6. **F**: 5 weeks, after C.
7. **G**: 4 weeks, after E.
8. **H**: 5 weeks, after F.
9. **I**: 6 weeks, after D.
10. **J**: 4 weeks, after G and H.

## Step 1: draw the network
<!-- bite: a91fa512-c8cd-46b7-ae96-af39b916c018 -->

Three activities start the project, so they all hang off a Start node. I and J are the two activities nothing waits for, so both lead to End.

![The software project as an activity-on-node diagram: Start leads to A 3, B 5 and C 7; A leads to D 8 and then I 6; B leads to E 5 and then G 4; C leads to F 5 and then H 5; G and H both lead to J 4; I and J lead to End, with the critical path C, F, H, J drawn in orange](images/ps-software-network.svg)

## Step 2: list the paths
<!-- bite: 7e63e250-371f-4b09-a568-590e0f8d3f4d -->

This is a fast check that the passes will confirm. There are three ways through:

1. A-D-I = 3 + 8 + 6 = 17
2. B-E-G-J = 5 + 5 + 4 + 4 = 18
3. C-F-H-J = 7 + 5 + 5 + 4 = **21**

So expect a project time of **21 weeks**, along C-F-H-J. On a big network listing paths takes too long (the 2024/25 refinery has eight), but on ten activities it is quick and catches mistakes.

## Step 3: both passes in one table
<!-- bite: 682398af-500d-467c-a6b9-caa5c3373bad -->

Forward pass for ES and EF (take the maximum at a merge, such as J: max(G's 14, H's 17) = 17). Then backward pass for LF and LS from 21 (take the minimum).

| Task | t | After | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 3 | - | 0 | 3 | 4 | 7 | 4 |
| B | 5 | - | 0 | 5 | 3 | 8 | 3 |
| C | 7 | - | 0 | 7 | 0 | 7 | 0 |
| D | 8 | A | 3 | 11 | 7 | 15 | 4 |
| E | 5 | B | 5 | 10 | 8 | 13 | 3 |
| F | 5 | C | 7 | 12 | 7 | 12 | 0 |
| G | 4 | E | 10 | 14 | 13 | 17 | 3 |
| H | 5 | F | 12 | 17 | 12 | 17 | 0 |
| I | 6 | D | 11 | 17 | 15 | 21 | 4 |
| J | 4 | G, H | 17 | 21 | 17 | 21 | 0 |

## Step 4: state the answer, then check it
<!-- bite: 1fa84298-8bdf-4595-b442-76ed82445d6c -->

Write the answer in a sentence: the project takes **21 weeks**, and the critical path is **C-F-H-J**.

Then check it three ways before moving on:

1. **The path list agrees.** C-F-H-J was the longest path at 21.
2. **Float is the same both ways.** For every row, LS − ES equals LF − EF. For D: 7 − 3 = 4 and 15 − 11 = 4.
3. **Floats along a side path make sense.** A, D and I all have float 4, because their path is 21 − 17 = 4 weeks short. B, E and G have 3, because theirs is 21 − 18 = 3 short.

The third check is worth knowing: on a simple side path, every activity's float equals how much shorter that path is than the critical one.

## CPM on one page
<!-- bite: 4396e6aa-d642-4d78-ab95-88811e9a7b26 -->

1. **Draw the network**, neat and labelled with durations. If it is small, list every path and its length: the longest is the critical path, a quick check for later.
2. **Forward pass, left to right:** $ES = 0$ for an activity with no predecessor, $ES = \max(EF \text{ of predecessors})$, $EF = ES + t$. The last EF is the project time.
3. **Backward pass, right to left:** the last LF is the project time, $LF = \min(LS \text{ of successors})$, $LS = LF - t$.
4. **Float (slack):** $LS - ES$, checked by $LF - EF$. Free float $= \min(ES \text{ of successors}) - EF$.
5. **Answer:** the tabular method ([[planning-and-scheduling/15-critical-path-method-2|lesson 15]]), one table of ES, EF, LS, LF and float; the critical path is every activity with float $0$. State the duration and the path in words, and mark the path on the diagram.

**Shortcuts and traps:** forward takes the **max**, backward the **min**. Forward slips happen where arrows merge into a box, backward slips where arrows burst out of one. There can be more than one critical path.

That completes deterministic CPM. Its weakness is the one number per activity: real durations are uncertain. PERT, next, uses three numbers and answers a question CPM can't: what is the chance we finish on time?

## Worked example 2: the same layout on a fresh network
<!-- bite: 2175bb50-a1a6-4dd8-b5e9-bbbc372ec955 -->

**Formula.** The same layout as worked example 1: diagram, paths, one times table, stated answer, three checks.

**Knowns:** A takes $3$ weeks with no predecessor. B takes $2$ weeks with no predecessor. C takes $4$ weeks after A. D takes $6$ weeks after B. E takes $3$ weeks after C and D. F takes $5$ weeks after E. G takes $2$ weeks after C.

**Want:** the full answer in exam layout $=$ ?

## Worked example 2 continued: paths, table and checks
<!-- bite: 98219476-37d3-4f3c-ac94-903874ecb81f -->

Paths first: A-C-E-F is $3 + 4 + 3 + 5 = 15$ weeks, A-C-G is $9$, and B-D-E-F is $2 + 6 + 3 + 5 = \mathbf{16}$ weeks. Expect $16$ weeks along B-D-E-F.

| Task | $t$ | ES | EF | LS | LF | Float |
|---|---|---|---|---|---|---|
| A | $3$ | $0$ | $3$ | $1$ | $4$ | $1$ |
| B | $2$ | $0$ | $2$ | $0$ | $2$ | $0$ |
| C | $4$ | $3$ | $7$ | $4$ | $8$ | $1$ |
| D | $6$ | $2$ | $8$ | $2$ | $8$ | $0$ |
| E | $3$ | $8$ | $11$ | $8$ | $11$ | $0$ |
| F | $5$ | $11$ | $16$ | $11$ | $16$ | $0$ |
| G | $2$ | $7$ | $9$ | $14$ | $16$ | $7$ |

## Seeing worked example 2 continued
<!-- bite: e1c53885-9884-4453-9deb-2d345a8ec4d3 -->

![A full CPM answer on seven activities: Start leads to A (3) and B (2); A leads to C (4), B leads to D (6), C and D lead to E (3), E leads to F (5), C also leads to G (2), and both F and G lead to End, with the critical path B-D-E-F drawn in orange at zero float, A and C showing float 1, and G showing float 7](images/ps-cpm-exam.svg)

The project takes $\mathbf{16}$ **weeks** along **B-D-E-F**. Checks: the longest path agrees; for C, $LS - ES = 4 - 3 = 1$ and $LF - EF = 8 - 7 = 1$; and G's float is $16 - 9 = 7$, exactly how much shorter its $9$-week path is than the critical $16$.

## Worked example 3: a tie you must report, not break
<!-- bite: fb15f637-31aa-4955-b564-e990b9f13b38 -->

**The rule in words.** If two paths share the longest length, both are critical. Listing one and hiding the other loses the point of the question.

**Knowns:** P takes $3$ days with no predecessor. Q takes $4$ days after P. R takes $7$ days with no predecessor. S takes $2$ days after Q and R.

**Want:** the paths, the floats, and the critical path or paths $=$ ?

| Path | Working | Length |
|---|---|---|
| P-Q-S | $3 + 4 + 2$ | $\mathbf{9}$ days |
| R-S | $7 + 2$ | $\mathbf{9}$ days |

Every activity comes out with zero float — P and Q feed S's start at day $7$ exactly as R does — so **both** paths are critical and the project takes $9$ days. A delay to P, Q *or* R now delays the finish: a tie doubles the watch-list, it does not halve it.

## Lesson exercise: a nine-activity project, full layout
<!-- bite: c73f6a2b-c72b-4c0c-9d29-dbdb04a230b8 -->

Give the full answer: paths, one table of times and float, the critical path and the duration in days. A takes $2$ and B $3$, with no predecessors. C $4$ after A and B. D $5$ after C. E $2$ and F $3$ after D. G $4$ after E. H $2$ after F. I $2$ after G and H.

<details><summary>Check</summary>

Paths: B-C-D-E-G-I $= \mathbf{20}$; A-C-D-E-G-I $= 19$; B-C-D-F-H-I $= 19$; A-C-D-F-H-I $= 18$.

| Activity | t | ES | EF | LS | LF | Float |
|---|---|---|---|---|---|---|
| A | 2 | 0 | 2 | 1 | 3 | 1 |
| B | 3 | 0 | 3 | 0 | 3 | 0 |
| C | 4 | 3 | 7 | 3 | 7 | 0 |
| D | 5 | 7 | 12 | 7 | 12 | 0 |
| E | 2 | 12 | 14 | 12 | 14 | 0 |
| F | 3 | 12 | 15 | 13 | 16 | 1 |
| G | 4 | 14 | 18 | 14 | 18 | 0 |
| H | 2 | 15 | 17 | 16 | 18 | 1 |
| I | 2 | 18 | 20 | 18 | 20 | 0 |

The critical path is **B-C-D-E-G-I, 20 days**. C starts at $\max(2, 3) = 3$, so B, not A, is critical.

![Class Exercise 4 with all four times and float on each box; the critical path B, C, D, E, G, I of 20 days is orange](images/ps-cx4.svg)

</details>

## Common pitfalls
<!-- bite: a341078b-6e47-4771-8ef7-0240f682fbdb -->

1. **Forgetting a Start or End node** when several activities start or finish the project.
2. **Rounding or skipping the table.** The table carries most of the marks.
3. **Stating the duration without the path**, or the path without the duration. Both are asked.
4. **Breaking a tie by preference.** If two paths share the longest length, both are critical (worked example 3); naming only the first you found throws away marks and understates the risk.
5. **Dropping the units.** Weeks and days are both in this subject's papers. Write the unit beside every time in the table's heading and in the final sentence.
6. **Checking only the arithmetic.** The path-length check, the $LS - ES = LF - EF$ check and the side-path float check catch different slips; do all three before moving on.

## Limits: laying out is not the same as being right about the world
<!-- bite: f4a53f82-3d05-4523-a9af-3fe241224d17 -->

- **Listing all paths stops scaling.** On ten activities the path list is a fast check; on a refinery-sized network it explodes. The passes are the method — the list is only a small-network safety net.
- **A correct table assumes certain durations and available workers.** Both assumptions are relaxed later (PERT for uncertainty, resource scheduling for workers). The layout stays; the inputs grow up.
- **Checks catch slips, not wrong logic.** All three checks pass happily on a network drawn with the wrong predecessors. Read the question's "after" list once more before computing anything.

## Check your understanding
<!-- bite: b1ea15cc-81cf-4aaf-9e89-4e22257c2c32 -->

Try each one before you open the answer.

1. <!-- q: exact id="4b1c8e37" answer="16" -->
   A project in days: K 4 (no predecessor), L 6 (no predecessor), M 5 (after K), N 3 (after L), O 7 (after M and N), P 2 (after N). How long does it take?

   <details><summary>Answer</summary>

   16 days. Paths: K-M-O = 16, L-N-O = 16, L-N-P = 11. Two paths tie at 16, so both are critical.

   </details>

2. <!-- q: exact id="e7a20f5c" answer="5" -->
   A project in days: K 4 (no predecessor), L 6 (no predecessor), M 5 (after K), N 3 (after L), O 7 (after M and N), P 2 (after N). What is P's float?

   <details><summary>Answer</summary>

   5. P's path L-N-P is 11 days, 16 − 11 = 5 short. Check: P's ES = 9, LF = 16, LS = 14, float = 14 − 9 = 5.

   </details>

3. <!-- q: mcq id="0d6e93a1" -->
   A network's paths are 22, 25, 19 and 25 days long. Which is true?

   - [ ] The project takes 22 days
   - [ ] The project takes 91 days
   - [x] The project takes 25 days and has two critical paths
   - [ ] There is no critical path because two paths tie

   <details><summary>Answer</summary>

   The longest path sets the duration, and both 25-day paths are critical. A network can have more than one critical path.

   </details>

4. <!-- q: open id="8f4b2d96" -->
   On a simple side path that joins the critical path only at the end, every activity has a float of 4. What does that tell you about the path's length?

   <details><summary>Answer</summary>

   The path is 4 time units shorter than the critical path. On a side path like that, each activity's total float equals the gap between the critical path's length and the side path's length, and the activities share it: using it on one uses it up for the others.

   </details>

## Check your understanding: worked problems
<!-- bite: e9d01284-9fe2-408b-9c9e-5a72fb128091 -->

Work each one out on paper first, then type your answer. Lay each out in exam order: paths, table, stated answer.

1. <!-- q: exact id="7cc99c9d" answer="18" -->
   A project in days: K 2 (no predecessor), L 7 (no predecessor), M 4 (after K), N 5 (after L), O 3 (after M and N), P 6 (after N). How long does the project take?

   <details><summary>Answer</summary>

   **18 days**. Paths: K-M-O $= 2 + 4 + 3 = 9$, L-N-O $= 7 + 5 + 3 = 15$, L-N-P $= 7 + 5 + 6 = 18$. The critical path is L-N-P.

   </details>

2. <!-- q: exact id="3f4bfb74" answer="9" -->
   In the project of question 1 (K 2; L 7; M 4 after K; N 5 after L; O 3 after M and N; P 6 after N; 18 days), what is M's float?

   <details><summary>Answer</summary>

   **9 days**. M's path K-M-O is $9$ days, $18 - 9 = 9$ short. Check: M's ES is $2$, its LF is O's LS, $15$, so LS $= 11$ and float $= 11 - 2 = 9$.

   </details>

## Before moving on
<!-- bite: 8a35f7aa-f7ac-45e2-a19b-885242644a42 -->

You can solve and check a full network question. **Next:** [[planning-and-scheduling/19-pert-1|19 — PERT 1: The Three-Point Estimate]].

## Related
<!-- bite: 2b4ad80a-72f2-45b5-bb11-52d6b598b1ad -->

- Previous: [[planning-and-scheduling/17-critical-path-method-4|17 — Critical Path Method 4]] — the event method practised on small arrow networks.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[planning-and-scheduling/ssg-513-question-bank|SSG 513 question bank]]: the Laralek, Craneburg, refinery and large construction networks to practise on.

## About this lesson
<!-- bite: 8cd154f3-f9d6-4ce1-befc-2b24b6dcca03 -->

**Level:** Intermediate. **Covers:** a full CPM answer for 2024/25 Question 4b, three checks, and the exam layout, applied to a fresh seven-activity network and to a tied-critical-paths case.

**Where it sits:** in part 4 (the critical path method). Part 5 of 5 on CPM.

**Source:** the author's own SSG 513 study notes, section 9.2. The diagram comes from `scripts/diagrams/planning_scheduling.py`, which also checks the table. Brought to standard on 2026-12-13: an everyday picture, a terms list, the software network labelled as worked example 1, two further asserted examples (one fully laid out with its own diagram), pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged. The lesson exercise is Class Exercise 4, asserted by `class_exercises()`.
