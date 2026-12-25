---
id: c1e2b9ad-f5b8-4c1b-8604-d592e6c16e91
---

# Priority Rules 1: ACTRES, ROT, TIMRES, GENRES, RAF and SAF

**A priority rule is a rule of thumb that decides which activity gets scarce resources first when several want to start at once.**

## Before you start
<!-- bite: 579b087a-a400-46f1-8b3d-50cc957c4f0c -->

You should have read [[planning-and-scheduling/28-resources-2|28 — Resources 2]] and [[planning-and-scheduling/19-pert-1|19 — PERT 1]] (for the standard deviation).

After this lesson you will be able to:

1. define ACTRES, ROT, TIMRES, GENRES, RAF and SAF and write each formula;
2. compute each one for a given activity;
3. explain what each rule is trying to favour.

## What a priority rule is
<!-- bite: aad2f4ee-f14e-4a68-ab99-88350026ac52 -->

Day 3, three workers, two activities both wanting to start — which rule decides who goes first?

On day 3 of the fence, with only 3 workers, B (2 workers) and C (2 workers) both want to start. Only one can. Which? Smoothing solved the fence because C had float. In a bigger, resource-constrained project, float runs out, and you need a rule that decides, every time there's a clash, who gets the workers.

These rules are called **heuristics**: rules of thumb that give a good schedule quickly, but not always the best one. All the ones below come from the 2019/20 and 2020/21 papers, and the 2019/20 paper asks you to define them for 10 marks.

## Think of it like this
<!-- bite: 30887beb-8262-462c-bcca-cee0f264f32f -->

Think of a hospital waiting room. Every patient needs the doctor, and the nurse must decide who goes next: the sickest first, the longest-waiting first, the one whose treatment will free the bed soonest? Each triage rule is a priority rule — a score computed from what is known about the patient, applied the same way every time, so the decision is fast and defensible even when it is not perfect.

**Where the analogy stops working.** A nurse can see the patient; a priority rule sees only the numbers it was given — duration, resource needs, spread — and nothing about urgency that those numbers missed. Choose the rule that measures what the project actually cares about, or the queue will be consistently, confidently wrong.

## Terms used in priority rules
<!-- bite: d99a3e4a-5a6b-4c4c-b802-709397110832 -->

1. **Priority rule**: This is a formula scoring each ready activity, higher score first when resources are scarce. The rule is fixed before scheduling starts.
2. **Heuristic**: This is a rule of thumb giving a good schedule quickly without guaranteeing the best one. All six rules here are heuristics.
3. **Resource share**: This is the fraction $x_{ij}/y_j$ of an available resource $j$ that activity $i$ needs. Shares, not raw counts, feed RAF.
4. **Coefficient of variation**: This is $s/t$, the standard deviation as a fraction of duration, used in SAF to reward uncertain activities.

## The symbols
<!-- bite: 17457d19-f2ee-4107-860e-06c9685732f2 -->

1. **t**: This is the activity's duration (for a PERT activity, its expected time).
2. **$x_{ij}$**: This is how much of resource $j$ activity $i$ needs. "Task A needs 4 Type 1 workers" means $x$ for A and Type 1 is 4.
3. **$y_j$**: This is the most of resource $j$ available at any time.
4. **s**: This is the activity's standard deviation, (b − a)/6 from PERT.
5. **w**: This is a weight between 0 and 1, chosen by the planner.

The running example is one activity: t = 4 weeks, needing 3 workers in total, 2 of the 4 available Type 1 workers and 3 of the 6 available Type 2 workers, with s = 4/3.

## Worked example 1: the running activity through all six rules
<!-- bite: 469296dc-bd21-46fe-ac8e-decf209e8f77 -->

**Formula.** ACTRES $= t \times \text{resources}$, ROT $=$ resources$/t$, TIMRES $= 0.5t + 0.5\,\text{ACTRES}$, GENRES $= w \cdot t + (1-w)\,\text{ACTRES}$, RAF $= (1/t)\sum_j x_{ij}/y_j$, SAF $= t + s/t$.

**Knowns:** the running activity above — $t = 4$, resources $3$, shares $2/4$ and $3/6$, $s = 4/3$, $w = 0.3$ where needed.

**Want:** all six scores $=$ ?

## The simple rules
<!-- bite: 099549d1-d64b-4020-a3d2-e8e38e5c3693 -->

1. **ACTRES** (activity times resources): t × (resources required). It favours long activities that need a lot. Example: 4 × 3 = **12**.
2. **ROT** (resource over time): (resources required) / t. It favours activities that need a lot of resource for a short time. Example: 3 / 4 = **0.75**.
3. **TIMRES** (time and resources): 0.5 × t + 0.5 × ACTRES, an equal mix of duration and ACTRES. Example: 0.5 × 4 + 0.5 × 12 = **8**.
4. **GENRES** (general resources): w × t + (1 − w) × ACTRES. It is the general form, and TIMRES is GENRES with w = 0.5. Example with w = 0.3: 0.3 × 4 + 0.7 × 12 = **9.6**.

## RAF: the resource allocation factor
<!-- bite: 4b40bf9d-71d5-4235-aa61-c8b7ee32e573 -->

**RAF measures what share of the available resources an activity uses, per unit of its time.** For each resource, divide what the activity needs by what is available, add the shares up, and divide by the duration.

$$RAF_i = \frac{1}{t_i} \sum_j \frac{x_{ij}}{y_j}$$

Example: the activity needs 2 of 4 Type 1 (a share of 0.5) and 3 of 6 Type 2 (also 0.5). RAF = (1/4) × (0.5 + 0.5) = **0.25**.

A high RAF means a short activity that grabs a big share of what's available: it blocks others, so it's worth getting out of the way.

## Seeing why RAF and SAF need scaling
<!-- bite: 1fdd8413-9b9f-4c33-8ea5-8572d5331a95 -->

![Why RAF and SAF cannot be added raw, shown for two activities: activity P has RAF 0.075 against SAF 6.33, and activity Q has RAF 0.5 against SAF 2.25, the RAF bars drawn at one scale and the SAF bars at another so neither number swamps the other in the picture](images/ps-priority-rules.svg)

Look at the two rows: RAF lives below $1$ by construction (a share per week), while SAF sits near the duration itself. Adding them raw would let SAF's weeks drown RAF's fractions — which is why [[planning-and-scheduling/31-priority-rules-2|lesson 31]] scales both to $0$–$100$ before blending.

## SAF: the stochastic allocation factor
<!-- bite: 7e0570dc-716f-418f-9c12-049a005cc386 -->

**SAF adds a measure of how uncertain an activity is to its duration.** "Stochastic" means random: the rule cares about the spread, not just the length.

$$SAF_i = t_i + \frac{s_i}{t_i}$$

Here s/t is the standard deviation as a fraction of the duration, called the coefficient of variation. Example: SAF = 4 + (4/3)/4 = 4 + 0.333 = **4.333**.

A high SAF means a long or unpredictable activity, one that could cause trouble late if it's left to the end.

RAF is a small decimal (0.25) while SAF is a number of weeks (4.333). Put them in one formula as they are, and SAF would swamp RAF. The next lesson scales them to the same range and combines them into the CAF, the score used in the exam's big question.

## Worked example 2: when the rules disagree
<!-- bite: 68df9e69-5322-40a0-8a02-eab855d46fa9 -->

**Formula.** All six formulas from worked example 1, applied to two competing activities.

**Knowns:** availability is $8$ Type 1 and $10$ Type 2. Activity P: $t = 6$, needs $(2, 2)$, total resources $4$, $s = 2$. Activity Q: $t = 2$, needs $(4, 5)$, total resources $9$, $s = 0.5$.

**Want:** every score for P and Q, and who each rule puts first $=$ ?

| Rule | P | Q | First |
|---|---|---|---|
| ACTRES ($t \times$ resources) | $6 \times 4 = 24$ | $2 \times 9 = 18$ | **P** |
| ROT (resources$/t$) | $4/6 = 0.667$ | $9/2 = 4.5$ | **Q** |
| RAF ($(1/t)\sum x/y$) | $(1/6)(2/8 + 2/10) = 0.075$ | $(1/2)(4/8 + 5/10) = 0.5$ | **Q** |
| SAF ($t + s/t$) | $6 + 2/6 = 6.33$ | $2 + 0.5/2 = 2.25$ | **P** |

Meaning: ACTRES and SAF favour the long, uncertain P; ROT and RAF favour the short, hungry Q. There is no "correct" first activity until the planner says what the project values — clearing blockers fast, or starting risky long work early. That choice *is* the priority rule.

## Worked example 3: GENRES and the planner's weight
<!-- bite: 823db2db-7a74-419a-bd20-c8cb6797a5c9 -->

**Formula.** GENRES $= w \cdot t + (1 - w) \times \text{ACTRES}$.

**Knowns:** the running activity of worked example 1: $t = 4$, ACTRES $= 12$.

**Want:** its GENRES at $w = 0.3$ and at $w = 0.8$ $=$ ?

| Weight $w$ on $t$ | Working | GENRES |
|---|---|---|
| $0.3$ | $0.3 \times 4 + 0.7 \times 12$ | $\mathbf{9.6}$ |
| $0.5$ (this is TIMRES) | $0.5 \times 4 + 0.5 \times 12$ | $8$ |
| $0.8$ | $0.8 \times 4 + 0.2 \times 12$ | $\mathbf{5.6}$ |

Raising $w$ tilts the score toward duration and away from resource appetite: the same activity, the same work, a score nearly halved. GENRES makes that tilt explicit — TIMRES is just its equal-weight case — and an exam answer should state the $w$ it used.

## Common pitfalls
<!-- bite: 76beaacd-bd28-4dbc-96b4-d1c1e98cae53 -->

1. **Mixing up ROT and ACTRES.** ACTRES multiplies by t; ROT divides by t.
2. **Forgetting to divide by $y_j$ in RAF.** RAF uses shares of what's available, not raw counts.
3. **Using variance instead of s in SAF.** SAF uses the standard deviation.
4. **Calling the rules optimal.** They are heuristics: quick and usually good, not guaranteed best.
5. **Scoring activities that are not ready.** Priorities only choose among activities whose predecessors are done; a high score never overrides logic.
6. **Hiding the weight.** GENRES and CAF answers change with $w$ (worked example 3); state the weight you used, or the score cannot be checked.

## Limits: a score is a preference, not a proof
<!-- bite: 5dcf6467-0260-472e-9cbb-a76e41ee1ce9 -->

- **Rules disagree by design.** Worked example 2 puts different activities first under different rules, all computed correctly. The rule encodes a management preference; exam marks follow the rule the question names.
- **Heuristics can leave idle resources.** A high-priority activity that does not fit is held while lower ones run (Brooks' algorithm, [[planning-and-scheduling/32-brooks-algorithm-1|lesson 32]]) — the schedule is feasible, not necessarily shortest.
- **Units must travel together.** RAF shares are dimensionless and SAF carries weeks; combining unscaled scores lets SAF swamp RAF, which [[planning-and-scheduling/31-priority-rules-2|lesson 31]]'s scaling exists to prevent.

## Check your understanding
<!-- bite: 5500814b-c969-4099-922d-1c78335fdc7e -->

Try each one before you open the answer.

1. <!-- q: exact id="6f1c8a3e" answer="15" -->
   An activity takes 5 days and needs 3 workers. What is its ACTRES?

   <details><summary>Answer</summary>

   15: 5 × 3.

   </details>

2. <!-- q: exact id="0b9e4d27" answer="0.6" accept="3/5" -->
   An activity takes 5 days and needs 3 workers. What is its ROT?

   <details><summary>Answer</summary>

   0.6: 3 / 5.

   </details>

3. <!-- q: exact id="e2d75a90" answer="10" -->
   An activity takes 5 days and needs 3 workers. What is its TIMRES?

   <details><summary>Answer</summary>

   10: 0.5 × 5 + 0.5 × 15, where ACTRES = 15.

   </details>

4. <!-- q: exact id="8a3f61c4" answer="0.2" accept="1/5" -->
   An activity takes 5 weeks and needs 4 of the 8 available Type 1 workers and 5 of the 10 available Type 2 workers. What is its RAF?

   <details><summary>Answer</summary>

   0.2: (1/5) × (4/8 + 5/10) = (1/5) × 1.

   </details>

5. <!-- q: exact id="c5b0e819" answer="6.1" -->
   An activity has expected time 6 weeks and standard deviation 0.6 weeks. What is its SAF?

   <details><summary>Answer</summary>

   6.1: 6 + 0.6 / 6 = 6 + 0.1.

   </details>

6. <!-- q: open id="1d47f3b6" -->
   Why can't RAF and SAF be combined into one score without scaling?

   <details><summary>Answer</summary>

   They are on very different scales: RAF is a small decimal (a fraction of resources per unit time), while SAF is roughly a number of weeks. Added or weighted directly, SAF would dominate and RAF would hardly affect the result. Scaling both to a common range, such as 0 to 100, lets each count as intended.

   </details>

## Check your understanding: worked problems
<!-- bite: 0ed4b728-35b4-448e-a1ae-1a6f25b7aee9 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f1568eef" answer="0.1875" sigfigs="3" -->
   An activity takes 4 weeks and needs 3 of 6 available Type 1 workers and 2 of 8 available Type 2 workers. What is its RAF?

   <details><summary>Answer</summary>

   **0.1875**: $RAF = (1/4)(3/6 + 2/8) = (1/4)(0.5 + 0.25) = 0.75/4 = 0.1875$.

   </details>

2. <!-- q: exact id="61870b97" answer="8.2" sigfigs="2" -->
   An activity has expected time 8 weeks and standard deviation 1.6 weeks. What is its SAF?

   <details><summary>Answer</summary>

   **8.2**: $SAF = 8 + 1.6/8 = 8 + 0.2 = 8.2$ weeks.

   </details>

## Before moving on
<!-- bite: acb91161-9102-4e93-8fdc-4d127a971249 -->

You can define and compute the six rules. **Next:** [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2: Scaling and the Composite Allocation Factor]].

## Related
<!-- bite: 0e69bf18-43d4-40e6-b47b-b67c0f608228 -->

- Previous: [[planning-and-scheduling/29-smoothing-and-levelling|29 — Resource Smoothing and Levelling]] — float-based moves, before score-based ones.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[operations-research/13-heuristics-and-metaheuristics|Heuristics and Metaheuristics]]: why rules of thumb are used when the best answer is too hard to find.

## About this lesson
<!-- bite: 2aeb3c9d-938c-442b-9105-b499a793506e -->

**Level:** Intermediate. **Covers:** ACTRES, ROT, TIMRES, GENRES, RAF and SAF, with their formulas and what each favours, through the running activity, a two-activity disagreement case, and a weight-sensitivity case.

**Where it sits:** in part 7 (resources). Part 4 of 7 on resources; part 1 of 2 on priority rules.

**Source:** the author's own SSG 513 study notes, section 7 (the 2019/20 and 2020/21 papers). The running example and the "what it favours" lines are added for this lesson. Brought to standard on 2026-12-13: an everyday picture, a terms list, the running activity labelled as worked example 1, a scale-mismatch picture sitting between the RAF and SAF formulas, two further asserted examples, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
