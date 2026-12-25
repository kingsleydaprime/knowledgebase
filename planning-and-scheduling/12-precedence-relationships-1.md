---
id: 4c6f0966-ae36-4899-9c5c-fb49f88813f3
---

# Precedence Relationships 1: The Four Links, Leads and Lags

**A precedence relationship ties one end of an activity to one end of the next — finish-to-start, start-to-start, finish-to-finish or start-to-finish — with an optional lead or lag.**

## Before you start
<!-- bite: c02cc6c8-1d7d-49c6-931d-938e7462d9d4 -->

You should have read [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]].

After this lesson you will be able to:

1. state the rule for each of the four relationships;
2. draw each one as two bars on a timeline;
3. explain lead and lag with examples;
4. say why relationships with lead and lag are more realistic than plain CPM.

## What a precedence relationship is
<!-- bite: 2414fb4f-0762-40ab-ae9b-81b13eefb1c5 -->

The painter need not wait for all 40 metres — how can a plan tie two activities start-to-start, finish-to-finish, or with a gap?

Every wait so far has been the same shape: the first activity finishes, then the next one starts. But real work isn't always like that. On a long fence, the painter doesn't have to wait until all 40 metres are up. They can start painting the first section two days after building starts, and keep a few metres behind the builders.

A precedence relationship lets the plan say exactly that. Call the first activity A (the predecessor) and the one that follows B (the successor). The relationship ties one *end* of A to one *end* of B. That's all four come from: two ends of A, two ends of B.

These are drawn on an activity-on-node diagram, which is why AON is called the precedence diagramming method (PDM). They are asked in 2019/20, 2020/21, 2023/24 and 2024/25.

## Think of it like this
<!-- bite: 03d7a097-2565-4dfa-8b8c-fef7ef2e90e0 -->

Think of connecting trains at a station. Sometimes you must wait until the first train has arrived before boarding the second — finish to start. Think instead of a relay race: the second runner sets off a set time after the first runner starts, while the first is still running — start to start. And a connecting bus may need to *leave* by a fixed time after the train arrives, however long the ride — finish to finish.

**Where the analogy stops working.** Trains run on fixed timetables, but a project's activities move: a lag of two days is a rule you choose and can renegotiate, and a lead means deliberately starting before the predecessor has finished, which no sane train passenger does with a connection they still need.

## Terms used in precedence relationships
<!-- bite: 5dd5df11-c5e1-4eb6-82ae-cf354a470bea -->

1. **Predecessor**: This is the first activity, A, whose start or finish controls the other activity.
2. **Successor**: This is the following activity, B, whose start or finish is being controlled.
3. **Relationship**: This is the tie between one end of A and one end of B, written with two letters such as FS, SS, FF or SF, plus any gap in days.
4. **Lag**: This is a delay added to a relationship. FS with a lag of 2 means B starts 2 days after A finishes.
5. **Lead**: This is an overlap subtracted from a relationship. FS with a lead of 2 means B starts 2 days before A finishes.

## The four relationships
<!-- bite: a8f2afed-ad82-4cdc-a2a5-f22195bb6929 -->

![Four pairs of bars on a timeline: finish to start has B beginning when A ends; start to start has B beginning when A begins; finish to finish has B ending when A ends; and start to finish has B ending when A begins](images/ps-precedence-types.svg)

## The rule for each relationship
<!-- bite: 6bd58161-2ec6-45ec-a722-088bded7da16 -->

Here is what each of the four pictures above means, in words.

1. **Finish to start (FS)**: B cannot start until A finishes. This is the most common one, and it is the only one plain CPM uses. Pour the concrete, then build on it.
2. **Start to start (SS)**: B cannot start until A has started. The two can begin together, or B a set time after. Start painting once fence-building has started.
3. **Finish to finish (FF)**: B cannot finish until A has finished. Testing can't finish until coding finishes.
4. **Start to finish (SF)**: B cannot finish until A has started. This is the rarest. The night guard's shift can't end until the day guard's shift starts.

Remember this one: the **first letter** is about A, the **second letter** is about B. SF means A's **S**tart controls B's **F**inish.

## Lead and lag
<!-- bite: 2ce245d3-5dc8-462a-aba8-e9b83d8534a4 -->

A relationship can carry a number of days with it.

1. **Lag**: This is a delay added to a relationship. "FS with a lag of 2" means B starts 2 days after A finishes. Example: wait 2 days for concrete to cure before building on it.
2. **Lead**: This is an overlap, the opposite of a lag. "FS with a lead of 2" means B starts 2 days *before* A finishes. Example: start ordering the gate 2 days before the holes are finished, because you already know the size.

In exam tables a relationship is often written like **SS(A,C) = 4**: C cannot start until 4 days after A starts. Read it as "relationship type (from, to) = gap in days".

## Why bother with them?
<!-- bite: d19aaa2d-9a23-449e-acba-ead5a77c8ff2 -->

In ordinary CPM every relationship is finish to start with zero lag. That is simple, but it is often wrong about real work.

1. **Real work has gaps that must happen.** Concrete must cure; paint must dry. A lag puts that wait in the plan.
2. **Real work overlaps.** Painters follow builders down a long fence. SS with a lag shows that, and it usually shortens the project.
3. **It removes fake activities.** Without lag, the planner adds a made-up "wait for concrete" activity just to hold time.

So using lead and lag is more realistic. But a relationship can also *lengthen* a project, when a gap the plain plan ignored turns out to be needed. The next lesson works one full example and shows the answer moving.

## Worked example 1: concrete curing, FS with a lag
<!-- bite: 32e5b60b-4885-41c3-9e98-f97eee6180ae -->

**The rule in words.** With FS and a lag, the successor starts its lag after the predecessor finishes. In symbols, if $F_A$ is A's finish day and the lag is $g$, then B's start is $F_A + g$.

**Knowns:** A pours a slab from day $0$ for $4$ days, finishing on day $4$. B builds on it, linked FS(A,B) with a lag of $g = 2$ days for curing. B takes $3$ days.

**Want:** B's earliest start and finish $=$ ?

## Worked example 1 continued: curing on the timeline
<!-- bite: a11d92e4-1d06-495d-b5e0-28107b6c0efd -->

| Activity | Working | Runs |
|---|---|---|
| A Pour slab | Starts day $0$, takes $4$ days | Day $0$ to $4$ |
| B Build on slab | Starts $4 + 2 = 6$, takes $3$ days | Day $6$ to $\mathbf{9}$ |

![Three pairs of timeline bars over days 0 to 10: finish to start with a lag of 2 has B starting on day 6 after A finishes on day 4; finish to start with a lead of 2 has B starting on day 6 while A runs to day 8; and start to start with a gap of 2 has B starting on day 2 while A runs to day 8](images/ps-lead-lag.svg)

The top row of the picture is this example: the two-day gap between the bars is the curing wait, written into the plan instead of hidden inside a made-up activity.

## Worked example 2: painters following builders, SS
<!-- bite: 81763869-f5bd-446c-9a33-764875a2f226 -->

**The rule in words.** With SS, the successor starts a set gap after the predecessor *starts*, whether or not the predecessor has finished.

**Knowns:** A builds the long fence from day $0$ for $8$ days. B paints sections with SS(A,B) $= 2$, taking $3$ days.

**Want:** B's earliest start and finish $=$ ?

| Activity | Working | Runs |
|---|---|---|
| A Build fence | Starts day $0$ | Day $0$ to $8$ |
| B Paint sections | Starts $0 + 2 = 2$, takes $3$ days | Day $2$ to $\mathbf{5}$ |

B is painting while A is still building — the middle row of the picture above is the lead version of the same overlap, and the bottom row is this SS gap drawn to the same scale. Plain FS logic would have held B until day $8$.

## Worked example 3: testing tied to coding, FF
<!-- bite: 022342e0-cdca-483d-a037-bbec8f322829 -->

**The rule in words.** With FF, the successor cannot *finish* until a set gap after the predecessor finishes — so work backwards from that earliest finish to get its start.

**Knowns:** A codes from day $0$ for $6$ days, finishing on day $6$. B tests for $4$ days, linked FF(A,B) with a gap of $1$ day.

**Want:** B's earliest finish and start $=$ ?

| Activity | Working | Runs |
|---|---|---|
| A Code | Starts day $0$, takes $6$ days | Day $0$ to $6$ |
| B Test | Earliest finish $6 + 1 = 7$; start $7 - 4 = 3$ | Day $\mathbf{3}$ to $\mathbf{7}$ |

Testing starts on day $3$, three days before coding finishes, yet cannot finish until day $7$. That is exactly what FF says and plain FS cannot.

## Worked example 4: ordering the gate early, FS with a lead
<!-- bite: 5f3e7c25-f3f0-4c4b-a886-b6bf88ab46a6 -->

**The rule in words.** With FS and a lead, the successor starts *before* the predecessor finishes, by the lead amount — because enough of the predecessor's result is already known.

**Knowns:** A digs a long trench from day $0$ for $8$ days. B orders the gate, taking $1$ day, linked FS(A,B) with a lead of $2$ days. The gate size is known on day $0$.

**Want:** B's earliest start $=$ ?

| Activity | Working | Runs |
|---|---|---|
| A Dig trench | Starts day $0$, takes $8$ days | Day $0$ to $8$ |
| B Order gate | Starts $8 - 2 = 6$, takes $1$ day | Day $\mathbf{6}$ to $7$ |

The gate is ordered while digging is still going — the middle row of the timeline picture. A lead is a deliberate, stated overlap, not an accident in the plan.

## Worked example 5: handover notes, the rare SF link
<!-- bite: a6730021-92e7-40c7-bcb3-364a09ee6ed6 -->

**The rule in words.** With SF, the successor cannot finish until a set gap after the predecessor *starts* — the first letter is about A, the second about B.

**Knowns:** A (day guard) starts on day $3$. B (handover notes) takes $2$ days, linked SF(A,B) $= 2$.

**Want:** B's earliest finish and start $=$ ?

| Activity | Working | Runs |
|---|---|---|
| A Day guard starts | Given | Day $3$ |
| B Handover notes | Earliest finish $3 + 2 = 5$; start $5 - 2 = 3$ | Day $\mathbf{3}$ to $\mathbf{5}$ |

SF is rare because tying a finish to a start is unusual — the night-guard handover in the rule list above is the standard picture. When a question gives it, read the letters in order and the arithmetic follows.

## Common pitfalls
<!-- bite: 118cf52a-729f-4680-a2a9-d56b62c65f5c -->

1. **Reading the letters the wrong way round.** First letter belongs to the predecessor, second to the successor.
2. **Treating every link as FS.** If the question gives SS, FF or SF, the plain CPM answer is wrong.
3. **Confusing lead and lag.** Lag adds a wait; lead overlaps.
4. **Thinking relationships always shorten a project.** Lags and SF or FF links can make it longer.
5. **Reading SF backwards.** SF means A's Start controls B's Finish. Reading it as "A starts after B finishes" reverses the link and wrecks the pass.
6. **Attaching the lag to the wrong end.** The gap sits on the relationship: FS lag counts from A's finish, SS lag from A's start. Measuring SS from A's finish silently changes the question.

## Limits: what four letters cannot say
<!-- bite: 46c4b479-2f7e-43e2-9c4b-870e1513aa44 -->

- **One gap per link.** A relationship carries one number of days. Work that needs "start after A starts *and* finish after B finishes" needs two links, and the later of the two results governs.
- **Leads are promises, not magic.** Starting B before A finishes assumes the part of A that B needs really is ready early. If it is not, the lead was optimism written into the plan.
- **Plain CPM passes assume FS.** The forward and backward passes of [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] and [[planning-and-scheduling/15-critical-path-method-2|lesson 15]] are the FS special case; with leads, lags and SF links the pass logic must follow each rule, as the next lesson does.

## Check your understanding
<!-- bite: 5601f35a-05cf-44a5-9728-49c1cafc2791 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7f2a0c58" -->
   "Testing cannot finish until coding has finished." Which relationship is this?

   - [ ] Finish to start
   - [ ] Start to start
   - [x] Finish to finish
   - [ ] Start to finish

   <details><summary>Answer</summary>

   Finish to finish: the successor's finish is tied to the predecessor's finish.

   </details>

2. <!-- q: exact id="e3b6d1a4" answer="7" -->
   Activity A finishes on day 5. Activity B follows A by FS with a lag of 2 days. On what day can B start at the earliest?

   <details><summary>Answer</summary>

   Day 7: A's finish (5) plus the lag (2).

   </details>

3. <!-- q: exact id="0c9f5e17" answer="6" -->
   Activity P starts on day 3. Activity Q is linked by SS(P,Q) = 3. On what day can Q start at the earliest?

   <details><summary>Answer</summary>

   Day 6: P's start (3) plus 3.

   </details>

4. <!-- q: mcq id="a58e3b2d" -->
   Which relationship is the rarest, and is described as "the predecessor starting releases the successor's finish"?

   - [ ] Finish to start
   - [ ] Start to start
   - [ ] Finish to finish
   - [x] Start to finish

   <details><summary>Answer</summary>

   Start to finish.

   </details>

5. <!-- q: open id="4d1c7f90" -->
   Explain lead and lag with one example of each, and say why using them makes a schedule more realistic.

   <details><summary>Answer</summary>

   A lag is a delay on a relationship: after pouring a floor slab, wait 3 days for it to cure before laying blocks (FS with lag 3). A lead is an overlap: start tiling one room 2 days before the plastering of the whole floor finishes (FS with lead 2). They are more realistic because real work has compulsory waits and natural overlaps that plain finish-to-start logic with zero lag ignores.

   </details>

## Check your understanding: worked problems
<!-- bite: 136f466f-356d-4944-9685-ff8dcecffcb6 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="899dce9b" answer="8" -->
   Activity A runs from day 0 to day 5. Activity C takes 2 days and is linked by FF(A,C) = 3. On what day does C finish at the earliest?

   <details><summary>Answer</summary>

   Day **8**: C cannot finish before A finishes ($5$) plus the gap ($3$). Its start would be $8 - 2 = 6$.

   </details>

2. <!-- q: exact id="0f9e4572" answer="7" -->
   Activity P starts on day 4. Activity Q is linked by SS(P,Q) = 3. On what day can Q start at the earliest?

   <details><summary>Answer</summary>

   Day **7**: $4 + 3$, counted from P's start, not its finish.

   </details>

3. <!-- q: exact id="927e1007" answer="7" -->
   Activity A finishes on day 10. Activity B follows A by FS with a lead of 3 days. On what day can B start at the earliest?

   <details><summary>Answer</summary>

   Day **7**: $10 - 3$. A lead overlaps, so it comes off the finish day instead of adding to it.

   </details>

## Before moving on
<!-- bite: 206a7a79-4aab-4e41-b27d-512adbfbe2ee -->

You can state and draw the four relationships and explain lead and lag. **Next:** [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2: A Worked Example]].

## Related
<!-- bite: 17e6d6e5-6b32-4486-b8c2-26fa310563e9 -->

- Previous: [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]] — why activities wait, before how the waits are written.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 8d858dc9-34d3-4bfc-8dfc-94db8693d7c1 -->

**Level:** Beginner to intermediate. **Covers:** FS, SS, FF and SF, lead and lag, and why they are more realistic than plain CPM, with five worked timing examples (a curing lag, an SS overlap, an FF tie, an FS lead and the rare SF link).

**Where it sits:** in part 3 (network diagrams). Part 1 of 2 on precedence relationships.

**Source:** the author's own SSG 513 study notes, section 3. The bars come from `scripts/diagrams/planning_scheduling.py`, which also asserts every worked-example and worked-problem day count. Brought to standard on 2026-12-13: an everyday picture, a terms list, five formula-first worked examples with the lead/lag timeline picture, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
