---
id: 02f64a5b-01d9-4606-bf8c-c231526da29d
---

# Precedence Relationships 2: A Worked Example

**This worked example takes one past-paper network and finds its project time twice: once with plain finish-to-start links, and once with the precedence relationships the question gives.**

## Before you start
<!-- bite: 0c0c4066-7c18-4349-89b0-cfa0d1d44fe5 -->

You should have read [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]]. It helps to have met paths, but the forward pass is explained here step by step.

After this lesson you will be able to:

1. find each activity's start and finish under FS, SS, FF and SF links with lags;
2. find the new project time and critical path;
3. explain why the answer differs from plain CPM.

## What this example does
<!-- bite: 4ec2415f-39e5-4a3d-a508-049329ffa154 -->

Same network, two answers — 15 days plain, 18 with relationships. Which links move it, and in which direction?

The 2020/21 paper gives this network, with durations in days:

1. **A**: 3 days, no predecessor.
2. **B**: 1 day, after A.
3. **C**: 2 days, after A.
4. **D**: 4 days, after B.
5. **E**: 1 day, after C.
6. **F**: 1 day, after C.
7. **G**: 4 days, after D and E.
8. **H**: 3 days, after G and F.

It asks for the project time twice: once with plain finish-to-start (FS) logic, once with a list of relationships. Comparing the two answers is the point.

## Think of it like this
<!-- bite: 74e2bb49-f03a-448e-88c8-6b81c4a1ef43 -->

Think of a recipe written two ways. The plain version says "mix, then bake, then ice, in that order, full stop" — and the cake takes exactly as long as all the steps added together. The real recipe says "the icing can start mixing two minutes after the cake goes in, and the cake must not come out until five minutes after the oven timer ends". Same steps, but now some waits are gaps and some work runs side by side.

This lesson does that to one network: first the plain recipe, then the real one, and the finish time moves because the rules moved.

**Where the analogy stops working.** A recipe's timings are tastes; a relationship's gap is a constraint with a direction. An SS link pulls a start earlier, an FF or SF link can push a finish later, and a single network can do both at once — which is why the answer can move either way.

## Terms used in the forward pass with relationships
<!-- bite: 014f1b02-51de-48d2-a5c4-4c9a6d63bda3 -->

1. **Forward pass**: This is working through the activities in order, applying each relationship's rule to fix the successor's start or finish, and taking the latest result where several predecessors constrain it.
2. **Finish-fixing rule**: This is an FF or SF link, which fixes the successor's *finish* first. Subtract the successor's duration to get its start.
3. **Start-fixing rule**: This is an FS or SS link, which fixes the successor's *start* first. Add its duration to get its finish.
4. **Critical path (with relationships)**: This is the chain of activities and links whose rules actually set the final finish when traced backwards. It need not be the longest plain path.

## Worked example 1: the 2020/21 network, plain then linked
<!-- bite: e7174ad5-0e6e-496c-89af-37f4b9ea8339 -->

One network, scheduled twice. First every link is plain FS with no lag, so the project time is the longest path. Then the paper's seven relationships replace the plain links, and the forward pass follows each rule in turn. The steps below are that working, row by row.

## Step 1: plain FS logic
<!-- bite: 00eba441-f2ef-4257-9509-d86afa67735c -->

With plain FS, an activity starts when its predecessors finish, so the project time is the length of the longest path. List the paths:

1. A-B-D-G-H = 3 + 1 + 4 + 4 + 3 = **15**
2. A-C-E-G-H = 3 + 2 + 1 + 4 + 3 = 13
3. A-C-F-H = 3 + 2 + 1 + 3 = 9

The project takes **15 days**, along A-B-D-G-H.

## Step 2: the given relationships
<!-- bite: cec24297-d44b-4c49-b9be-6ad12f8196e8 -->

Now each link carries its own rule:

1. **FS(A,B) = 2**: B starts 2 days after A finishes.
2. **SS(A,C) = 4**: C starts 4 days after A starts.
3. **SS(B,D) = 2**: D starts 2 days after B starts.
4. **SF(C,E) = 3**: E can't finish until 3 days after C starts.
5. **FF(C,F) = 5**: F can't finish until 5 days after C finishes.
6. **SS(D,G) = 1**: G starts 1 day after D starts.
7. **SF(F,H) = 8**: H can't finish until 8 days after F starts.

The trick for the forward pass: each rule fixes *either* the successor's start *or* its finish. If it fixes the finish, subtract the duration to get the start.

## The forward pass, row by row
<!-- bite: 6d8ead23-fa8d-430c-b95d-da4ca4dbc9a7 -->

Pause before each row and predict it from the rule.

1. **A** starts the project: start 0, finish 0 + 3 = **3**.
2. **B**, FS 2 after A finishes: start 3 + 2 = 5, finish **6**.
3. **C**, SS 4 after A starts: start 0 + 4 = 4, finish **6**.
4. **D**, SS 2 after B starts: start 5 + 2 = 7, finish **11**.
5. **E**, SF 3: E can't finish before C starts + 3 = 4 + 3 = 7. So finish 7, start 7 − 1 = **6**.
6. **F**, FF 5: F can't finish before C finishes + 5 = 6 + 5 = 11. So finish 11, start 11 − 1 = **10**.
7. **G**, SS 1 after D starts: start 7 + 1 = 8, finish **12**. (E's finish at 7 is earlier, so it doesn't hold G back.)
8. **H**, SF 8: H can't finish before F starts + 8 = 10 + 8 = 18. So finish 18, start 18 − 3 = **15**. (G's finish at 12 is earlier.)

## The new schedule
<!-- bite: 5b852d6f-8d91-49c5-9497-a64da178c718 -->

The project now takes **18 days**.

![A bar chart of the 2020/21 schedule with precedence relationships from day 0 to 18: A 0 to 3, B 5 to 6, C 4 to 6, D 7 to 11, E 6 to 7, F 10 to 11, G 8 to 12 and H 15 to 18, with A, C, F and H highlighted as the new critical path](images/ps-precedence-example.svg)

Follow the chain that sets the finish backwards from H. H's finish was fixed by F's start (SF). F's start was fixed by C's finish (FF). C's start was fixed by A's start (SS). So the new critical path is **A-C-F-H**, a path that was the *shortest* one under plain logic, at 9 days.

## Why the answer changed
<!-- bite: f094918c-ac10-4141-9474-7490d4def149 -->

Two things happened at once.

1. **Some links pulled activities earlier.** D and G now start before their predecessors finish (SS links), so the old critical path A-B-D-G-H no longer drives the finish.
2. **Some links pushed activities later.** The FF on F and the big SF on H force waits that plain logic didn't have.

The 3-day increase, from 15 to 18, is the net effect of all the relationships together. That is why an exam question on precedence relationships always wants both answers: the change tells the story.

That completes the network. Part 4 turns the forward pass into the full critical path method, with a backward pass and float, starting from the fence.

## Worked example 2: links that pull the finish earlier
<!-- bite: 86160965-5441-4d79-b0f6-541720206452 -->

**The rule in words.** An SS link lets the successor start before the predecessor finishes, so work that plain FS held in a queue now overlaps.

**Knowns:** A takes $3$ days. B takes $4$ days with SS(A,B) $= 1$. C takes $2$ days with FS(B,C) $= 0$. Under plain FS the chain A-B-C would take $3 + 4 + 2 = 9$ days.

**Want:** each activity's linked start and finish, and the project time $=$ ?

| Activity | Rule applied | Runs |
|---|---|---|
| A | Starts the project | Day $0$ to $3$ |
| B | Starts $0 + 1 = 1$ ($2$ days before A finishes) | Day $1$ to $5$ |
| C | Starts when B finishes: $5 + 0$ | Day $5$ to $\mathbf{7}$ |

## Seeing worked example 2
<!-- bite: 76a3e6a8-4341-490b-93aa-e048701984bc -->

![A bar chart of the mini network with SS(A,B) = 1 and FS(B,C) = 0: A (3) runs 0 to 3, B (4) runs 1 to 5 overlapping A, and C (2) runs 5 to 7, finishing in 7 days instead of the plain 9](images/ps-precedence-mini1.svg)

The project falls from $9$ to $\mathbf{7}$ **days**: the SS link bought two days of overlap, and nothing pushed back.

## Worked example 3: links that push the finish later
<!-- bite: 32ab4dca-2167-4091-b146-4457520030a8 -->

**The rule in words.** An FS lag inserts a compulsory wait, and an FF link can hold a successor's finish past what plain logic allowed — both push later.

**Knowns:** A takes $2$ days. B takes $3$ days with FS(A,B) $= 2$. C takes $4$ days with FF(A,C) $= 6$. D takes $2$ days with FS(B,D) $= 0$. Under plain FS the longest path A-B-D would take $2 + 3 + 2 = 7$ days.

**Want:** each activity's linked start and finish, and the project time $=$ ?

| Activity | Rule applied | Runs |
|---|---|---|
| A | Starts the project | Day $0$ to $2$ |
| B | Starts $2 + 2 = 4$ | Day $4$ to $7$ |
| C | Finish at least $2 + 6 = 8$; start $8 - 4 = 4$ | Day $4$ to $8$ |
| D | Starts when B finishes: $7 + 0$ | Day $7$ to $\mathbf{9}$ |

## Seeing worked example 3
<!-- bite: 6fadecf9-0ae0-4f0b-a820-43cb419ddb5f -->

![A bar chart of the mini network with FS(A,B) = 2, FF(A,C) = 6 and FS(B,D) = 0: A (2) runs 0 to 2, B (3) and C (4) both run from day 4, C finishing on day 8, and D (2) runs 7 to 9; A, B and D are highlighted as the driving chain](images/ps-precedence-mini2.svg)

The project rises from $7$ to $\mathbf{9}$ **days**. The FF link on C finished on day $8$, inside the finish, so the lengthening came from the FS lag on B pushing D's start to day $7$.

## Common pitfalls
<!-- bite: 7aa50094-5a0f-4054-8118-b5891119edbd -->

1. **Forgetting to subtract the duration** when a rule fixes the finish (SF and FF).
2. **Measuring from the wrong end.** SS(A,C) counts from A's start, not its finish.
3. **Ignoring the other predecessors.** Check each one still allows the start you found, as for G and H above.
4. **Assuming the old critical path stays critical.** Here it doesn't.
5. **Carrying the plain answer into the linked answer.** The relationships replace the plain links; an activity constrained only by an SS or FF rule must not also wait for a plain FS finish.
6. **Subtracting the duration for start-fixing rules.** FS and SS fix the start directly — subtract only for FF and SF, where the rule fixes the finish.

## Limits: what this forward pass does not do
<!-- bite: 879321fe-65d0-429e-b353-608331a415c4 -->

- **No backward pass here.** This lesson finds earliest times and the new finish under the given links. Latest times and float under relationships need the pass logic matched to each link type, which is beyond this lesson's plain-CPM sequence.
- **Trace the driving chain, do not assume it.** With mixed links, "the critical path" is found by tracing which rule set each start or finish backwards from the end — as worked example 1 does for A-C-F-H — not by adding durations along a plain path.
- **Over-constraining is easy.** Giving an activity both a plain network arrow and a relationship for the same wait double-counts the constraint. Each real wait gets one rule.

## Check your understanding
<!-- bite: 0b8f0d44-f90a-4c61-9020-f3731f9600e5 -->

Try each one before you open the answer.

1. <!-- q: exact id="2a7e9c14" answer="7" -->
   A takes 4 days and starts on day 0. C takes 2 days, linked by FF(A,C) = 3. On what day does C finish at the earliest?

   <details><summary>Answer</summary>

   Day 7: C can't finish before A finishes (4) + 3. Its start is 7 − 2 = 5.

   </details>

2. <!-- q: exact id="d81b5f3e" answer="3" -->
   A takes 4 days and starts on day 0. E takes 2 days, linked by SF(A,E) = 5. On what day does E start at the earliest?

   <details><summary>Answer</summary>

   Day 3. E can't finish before A starts (0) + 5 = 5, so it starts at 5 − 2 = 3.

   </details>

3. <!-- q: exact id="6c04a2e8" answer="9" -->
   A 4 days starts the project. B 3 days follows by SS(A,B) = 2. C 2 days follows by FF(A,C) = 3. D 3 days follows B by FS(B,D) = 1. Nothing follows C or D. How long does the project take?

   <details><summary>Answer</summary>

   9 days. B runs 2 to 5; C must finish by 4 + 3 = 7, so it runs 5 to 7; D starts 5 + 1 = 6 and runs 6 to 9. The finish is the later of 7 and 9.

   </details>

4. <!-- q: exact id="f5e19b73" answer="10" -->
   The same network with plain finish-to-start logic and no lags: A 4 days; B 3 days after A; C 2 days after A; D 3 days after B. How long does it take?

   <details><summary>Answer</summary>

   10 days, along A-B-D (4 + 3 + 3). With the relationships it was 9, because the SS link let B start before A finished.

   </details>

5. <!-- q: open id="9b3d6f21" -->
   A project takes 15 days under plain CPM and 18 days once the given precedence relationships are added. Explain how adding relationships can make a project longer.

   <details><summary>Answer</summary>

   Plain CPM assumes every link is finish to start with no lag. The real relationships can add waits it ignored: lags (a delay after a finish), and FF or SF links that stop an activity finishing until some time after another activity's finish or start. If those waits sit on a long chain, the finish moves later, even if SS links elsewhere let some work overlap.

   </details>

## Check your understanding: worked problems
<!-- bite: 953e6bf3-9454-49b2-9bb7-594f00acb8c1 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="d37d481f" answer="12" -->
   A takes 4 days and starts on day 0. B takes 6 days, linked by SS(A,B) = 2. C takes 3 days, linked by FS(B,C) = 1. How long does the project take?

   <details><summary>Answer</summary>

   **12 days**. B starts at $0 + 2 = 2$ and finishes at $8$. C starts at $8 + 1 = 9$ and finishes at $12$.

   </details>

2. <!-- q: exact id="e2b3e75d" answer="5" -->
   Activity A starts on day 1. Activity C takes 2 days and is linked by SF(A,C) = 6. On what day does C start at the earliest?

   <details><summary>Answer</summary>

   Day **5**. C cannot finish before $1 + 6 = 7$, so it starts at $7 - 2 = 5$.

   </details>

## Before moving on
<!-- bite: ff227ab0-930b-4c3c-89f3-da92659b2cc8 -->

You can run a forward pass under all four relationships and explain why the answer moves. **Next:** [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1: The Forward Pass]].

## Related
<!-- bite: 02e2e07c-ed78-4ba0-8644-4bbf940fcf3b -->

- Previous: [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]] — the four links and gaps this pass applies.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 5fbc22a3-281b-4419-85bc-d4565121c3d8 -->

**Level:** Intermediate. **Covers:** the 2020/21 precedence-relationship question worked in full: plain FS, the forward pass under each relationship, and the new critical path, plus two mini networks showing links pulling the finish earlier and pushing it later.

**Where it sits:** in part 3 (network diagrams). Part 2 of 2 on precedence relationships.

**Source:** the author's own SSG 513 study notes, section 3 (the 2020/21 paper, Question 3). The bar chart comes from `scripts/diagrams/planning_scheduling.py`, which also checks every start and finish. Brought to standard on 2026-12-13: the 2020/21 network labelled as worked example 1, two further asserted mini-network examples with bar-chart pictures, an everyday picture, a terms list, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
