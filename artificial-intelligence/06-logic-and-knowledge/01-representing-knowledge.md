---
id: 4b4e36ba-fe93-4cc6-a5a1-eed399e9e47c
---

# Representing Knowledge

**Representing knowledge means writing what a program knows as sentences it can reason with.**

## Before you start
<!-- bite: f42b3847-8076-4c76-8764-7ef92533c214 -->

Read [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]] first: you need its idea of writing a problem as variables and constraints. If the connectives $\neg$, $\wedge$, $\vee$, $\to$ and $\leftrightarrow$ feel rusty, recap them in [[mathematics/02-discrete-math/02-logic|Logic]].

After this lesson you will be able to:

1. say what a knowledge base is, and name four ways to write knowledge down;
2. build sentences from propositions with the five connectives, respecting precedence;
3. evaluate a propositional formula under an assignment, and read its truth table;
4. classify a formula as a tautology, a contradiction or a contingency, with row counts.

## What representing knowledge is
<!-- bite: c38535af-fd4d-4b1f-91b2-4271c6b319bf -->

A program that acts sensibly needs more than code. It needs a **knowledge base**: a set of sentences recording what is known, so that new sentences can be worked out from them. "The ground is wet" and "if it rained, the ground is wet" are knowledge. The program's job is to add new knowledge — "it rained" — without anyone writing that sentence by hand.

Representing knowledge is the choice of notation for those sentences. Change the notation and you change what is easy to say, what is easy to check, and what mistakes the notation lets you make. That choice is the subject of this lesson, and logic is where it lands: the next three lessons build logic up, show why it is a good language for knowledge, and then reason with it.

## Think of it like this
<!-- bite: 794a83f4-6001-450a-9f14-1aa8e3280589 -->

Think of knowledge as the contents of a well-kept notebook. You can write facts as loose jottings, as labelled sections, as arrows between related names, or as precise sentences with rules for combining them. The last notebook is slower to write in, but anyone reading it can check exactly what follows from what — and can catch you when two entries disagree.

**Where the analogy stops working.** A notebook reader brings common sense to fill gaps. A program has none: every sentence must mean exactly one thing, and "what follows from this" must be a mechanical rule, not a reader's judgement. That demand for exact meaning is what logic is for.

## Four ways to write knowledge down
<!-- bite: 07f0e73a-dc33-4279-87ac-4d5d5d0792fb -->

Your outline lists four classic notations. Each says the same small world — rain, wet ground, a person with an umbrella — in its own way:

1. **Rules**: "If it is raining and the person has no umbrella, the person gets wet." Knowledge as condition–action pairs. Natural for choices, but the conditions are informal.
2. **Frames**: a named record for a thing, with slots: `Person { location: outside, hasUmbrella: false }`. Natural for describing objects, silent about how slots interact.
3. **Semantic nets**: boxes and labelled arrows — `rain → causes → wet ground`, `person → holds → umbrella`. Handy for showing relationships, loose about what the arrows guarantee.
4. **Logic**: sentences built from symbols with exact meanings: $\text{Raining} \to \text{WetGround}$. Slower to write, but every sentence has one definite meaning in every possible world, and new sentences can be derived step by step.

The rest of this section uses logic, because it is the only one of the four where "what follows from this" is pinned down completely. The next lesson argues that case in full.

## Propositional sentences
<!-- bite: e54b10ca-1ae0-4c45-ae00-bb93ff194797 -->

The simplest logic uses **propositions**: statements that are simply true or false, written as capital letters.

1. $P$ might mean "it is raining";
2. $Q$ might mean "the ground is wet";
3. $R$ might mean "the person is wet".

Two **connectives** glue them into compound sentences, and there are five in all.

## The five connectives
<!-- bite: 8607dc80-fe34-4e33-8ca1-56ab2271dd62 -->

| Symbol | Reading | True when |
|---|---|---|
| $\neg P$ | not $P$ | $P$ is false |
| $P \wedge Q$ | $P$ and $Q$ | both are true |
| $P \vee Q$ | $P$ or $Q$ | at least one is true |
| $P \to Q$ | if $P$ then $Q$ | $P$ is false, or $Q$ is true |
| $P \leftrightarrow Q$ | $P$ if and only if $Q$ | both have the same truth value |

Precedence matters, as in arithmetic: $\neg$ binds tightest, then $\wedge$ and $\vee$, then $\to$, then $\leftrightarrow$. So $\neg P \wedge Q$ means $(\neg P) \wedge Q$, and $P \to Q \wedge R$ means $P \to (Q \wedge R)$. When in doubt, add brackets — they cost nothing.

## Assignments, models and truth tables
<!-- bite: ac1d6e07-8fcb-493b-9ea5-74ac967704d0 -->

An **assignment** gives every proposition a truth value. An assignment welded to the connectives' meanings settles every sentence built from them, true or false — that worked-out assignment is a **model** of the sentences it makes true. To evaluate a sentence, work from the inside out: settle the smallest pieces, then combine.

A **truth table** lists every assignment. With $n$ propositions there are $2^n$ rows, so two propositions give 4 rows and three give 8. The table is the whole behaviour of the formula at a glance: read the last column and the formula has no secrets left. Three classifications fall straight out of that column:

1. **Tautology**: true in every row.
2. **Contradiction**: false in every row.
3. **Contingency**: true in some rows, false in others.

## Worked example 1: evaluating one assignment
<!-- bite: 52a9409f-f294-4e68-a5b9-9a50b09d2734 -->

**The formula:** $(P \wedge \neg Q) \to R$, with $P$ = "the ground is wet", $Q$ = "the person has an umbrella" and $R$ = "it is raining".

**What we know:** the assignment $P$ = true, $Q$ = false, $R$ = true. **What we want:** the formula's truth value under this assignment, written as $(P \wedge \neg Q) \to R = ?$

Work from the inside out:

1. $\neg Q = \neg\text{false} = \text{true}$.
2. $P \wedge \neg Q = \text{true} \wedge \text{true} = \text{true}$.
3. $(P \wedge \neg Q) \to R = \text{true} \to \text{true} = \text{true}$.

**Answer: true.** The same assignment with $R$ = false instead gives $\text{true} \to \text{false} = \text{false}$ — the one row where this formula fails.

## Seeing example 1
<!-- bite: 0bc5da47-b8a9-46c9-aefd-b79d75bbc9b3 -->

The full table for the same formula, with the intermediate columns:

![Truth table for (P and not Q) implies R over all 8 assignments: the final column is true in 7 rows and false only when P is true, Q is false and R is false.](../images/lg-tt-f1.svg)

## Worked example 2: when two formulas say the same thing
<!-- bite: 0708f8bc-d21a-48b7-b8a1-3492e3702a94 -->

**The formulas:** $\neg(P \vee Q)$ and $(\neg P \wedge \neg Q)$ — "not (rained or wet)" against "not rained and not wet". Are they the same claim?

**What we want:** $\neg(P \vee Q) \leftrightarrow (\neg P \wedge \neg Q) = ?$ in every row.

Build both sides row by row over the 4 assignments to $P$ and $Q$. Take the first row, $P$ = true, $Q$ = true: $P \vee Q$ is true, so the left side is false; $\neg P$ and $\neg Q$ are both false, so the right side is false. They match. The last row, $P$ = false, $Q$ = false: left side $\neg(\text{false}) = \text{true}$; right side $\text{true} \wedge \text{true} = \text{true}$. They match again — and the middle two rows match as well, as the picture shows.

**Answer: true in all 4 rows, so the formulas are equivalent.** This pattern is De Morgan's law, and it is worth recognising on sight: pushing a negation through $\vee$ turns it into $\wedge$ and negates every part.

## Seeing example 2
<!-- bite: 5d927759-0df4-43e8-ae91-3c2fa74df49b -->

Both sides computed side by side, agreeing in every row:

![Truth table showing not (P or Q) and (not P and not Q) agreeing in all 4 rows over P and Q, so the biconditional between them is true in every row.](../images/lg-tt-equiv.svg)

## Worked example 3: spotting a tautology
<!-- bite: 27f1e1cf-e911-4f42-bae5-b15f503c4267 -->

**The formula:** $((P \to Q) \wedge (Q \to R)) \to (P \to R)$ — if $P$ leads to $Q$ and $Q$ leads to $R$, then $P$ leads to $R$.

**What we want:** is it true whatever $P$, $Q$ and $R$ turn out to be?

The fastest check is structural: whenever the left side is true, $P$ is true only when $Q$ is, and $Q$ is true only when $R$ is, so $P \to R$ cannot fail. The table proves it the slow way, row by row: the antecedent $(P \to Q) \wedge (Q \to R)$ is false in 6 of the 8 rows (making the whole formula true vacuously), and in the 2 rows where it holds — $P, Q, R$ all true, and $P, Q$ false with $R$ true — $P \to R$ is true as well.

**Answer: true in all 8 rows — a tautology.** No assignment can make the premises true and the conclusion false, which is exactly what "this inference is safe" will mean in the next lessons.

## Seeing example 3
<!-- bite: 2071d2ee-5c77-4043-854a-939058456e74 -->

All 8 rows, with the parts built up column by column:

![Truth table for (P implies Q) and (Q implies R) implies (P implies R) with the final column true in all 8 rows, so the formula is a tautology.](../images/lg-tt-taut.svg)

## Worked example 4: contradiction and contingency
<!-- bite: acf43e12-6dfb-4b55-bfd2-503cec1ae123 -->

**The formulas:** $P \wedge \neg P$ and $P \vee Q$.

**What we want:** the classification of each.

For $P \wedge \neg P$: in the row $P$ = true, $\neg P$ is false, so the conjunction is false; in the row $P$ = false, the first conjunct is already false. **False in both rows: a contradiction** — no world satisfies it, so a knowledge base containing it knows too much.

For $P \vee Q$: true whenever at least one holds — 3 of the 4 rows — and false when both are false. **True in some rows, false in one: a contingency.** Most useful sentences are contingencies: they rule some worlds out and leave others open.

## Seeing example 4
<!-- bite: a33199c5-3ff5-4c32-a391-a117d125260d -->

The two classifications side by side:

![Two truth tables side by side: P and not P false in both of its 2 rows as a contradiction, and P or Q true in 3 of its 4 rows and false in 1 as a contingency.](../images/lg-classify.svg)

## Terms used in this lesson
<!-- bite: cd466f4f-393b-43c8-a1df-658d6daf3314 -->

1. **Knowledge base**: This is a set of sentences recording what a program knows, from which new sentences can be derived.
2. **Proposition**: This is a statement that is simply true or false, written as a capital letter such as $P$.
3. **Connective**: This is a symbol that builds compound sentences from propositions: $\neg$, $\wedge$, $\vee$, $\to$ and $\leftrightarrow$.
4. **Assignment**: This is a choice of truth value for every proposition in a sentence.
5. **Model**: This is an assignment that makes a given set of sentences true.
6. **Truth table**: This is a table of every assignment ($2^n$ rows for $n$ propositions) with each formula's value in each row.
7. **Tautology**: This is a formula true in every row. A **contradiction** is false in every row, and a **contingency** is true in some rows and false in others.
8. **Equivalent formulas**: These are formulas with the same truth value in every row.

## Common pitfalls and traps
<!-- bite: 912f05f1-4da5-4cc6-85e8-28ce28fb7185 -->

- **Reading $\to$ as “causes”.** $P \to Q$ only says $Q$ is true whenever $P$ is. When $P$ is false the implication is true whatever $Q$ is — vacuous truth, not causation.
- **Forgetting precedence.** $\neg P \wedge Q$ is $(\neg P) \wedge Q$. Dropping brackets changes which formula you evaluated.
- **Treating “or” as exclusive.** $\vee$ is inclusive: $P \vee Q$ is true when both hold.
- **Counting rows wrong.** $n$ propositions give $2^n$ rows, not $2n$: three propositions give 8 rows.
- **Calling every true-sounding sentence a tautology.** A tautology is true under *every* assignment, including ones where its propositions mean nothing sensible.

## Check your understanding
<!-- bite: bd655c2c-57db-41fb-918c-0a091b927db4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0c86044f" -->
   An assignment that makes a set of sentences all true is called a:

   - [ ] tautology
   - [x] model
   - [ ] contradiction
   - [ ] contingency

   <details><summary>Answer</summary>

   A model. An assignment becomes a model of the sentences it makes true; a tautology is a single formula true in every row.

   </details>

2. <!-- q: exact id="2593ae9c" answer="false" accept="F" -->
   $P$ is true and $Q$ is false. What is $P \to Q$?

   <details><summary>Answer</summary>

   False. An implication is false only when its antecedent is true and its consequent is false.

   </details>

3. <!-- q: gap id="eff1b25e" answers="tautology" -->
   A formula that is true in every row of its truth table is a ___.

   <details><summary>Answer</summary>

   A tautology. True in every row, false in every row (contradiction) and mixed (contingency) are the three classifications.

   </details>

4. <!-- q: mcq id="71e893b0" -->
   How is $\neg P \wedge Q$ grouped, by precedence?

   - [x] $(\neg P) \wedge Q$
   - [ ] $\neg(P \wedge Q)$
   - [ ] $P \wedge (\neg Q)$
   - [ ] $(P \wedge Q)$ negated twice

   <details><summary>Answer</summary>

   $(\neg P) \wedge Q$. Negation binds tightest, so it applies to $P$ alone before the conjunction.

   </details>

5. <!-- q: open id="d6fb6e83" -->
   Why write knowledge as logic sentences rather than as frames or semantic nets, when the other notations are quicker to sketch?

   <details><summary>Answer</summary>

   Logic pins down meaning: every sentence is true or false in every assignment, so what follows from a knowledge base is checkable step by step. Frames and nets describe objects and links well, but say nothing precise about how entries combine or what an arrow guarantees.

   </details>

## Check your understanding: worked problems
<!-- bite: d4099e9b-6bcc-4112-8874-f19fa8d430f7 -->

Work each one out before opening the answer.

1. <!-- q: exact id="a194ba8b" answer="true" accept="T" -->
   $P$ is false, $Q$ is true and $R$ is false. What is $(\neg P \vee Q) \to \neg R$?

   <details><summary>Answer</summary>

   True. $\neg P$ is true, so $\neg P \vee Q$ is true; $\neg R$ is true; and $\text{true} \to \text{true}$ is true.

   </details>

2. <!-- q: exact id="c0b3d014" answer="3" -->
   In how many of the 8 rows is $(P \vee \neg Q) \wedge R$ true?

   <details><summary>Answer</summary>

   3. $R$ must be true, leaving 4 rows; among them $P \vee \neg Q$ fails only for $P$ false and $Q$ true, so 3 rows survive.

   </details>

3. <!-- q: gap id="22196953" answers="tautology" -->
   $(P \to Q) \vee (\neg P \to Q)$ is true in every row: it is a ___.

   <details><summary>Answer</summary>

   A tautology. If $P$ is false the first disjunct holds vacuously; if $P$ is true the second holds whatever $Q$ is.

   </details>

4. <!-- q: exact id="28b7a33f" answer="true" accept="T" -->
   $P$ is true, $Q$ is false and $R$ is false. What is $((P \wedge Q) \to R) \vee \neg P$?

   <details><summary>Answer</summary>

   True. $P \wedge Q$ is false, so the implication is true vacuously, and a true disjunct makes the whole formula true.

   </details>

5. <!-- q: sketch id="d7efe9ec" -->
   Draw the truth table for $(P \to Q) \wedge \neg Q$. Show the columns for $P$, $Q$, $P \to Q$, $\neg Q$ and the whole formula.

   <details><summary>Answer</summary>

   ![Answer truth table for (P implies Q) and not Q over P and Q: the final column is true only in the row where P is false and Q is false.](../images/lg-tt-sketch.svg)

   **What to check in your drawing**

   - All 4 rows for $P$ and $Q$, in any consistent order.
   - The $P \to Q$ column false only where $P$ is true and $Q$ is false.
   - The $\neg Q$ column true in exactly the two rows where $Q$ is false.
   - The final column true in exactly one row: $P$ false, $Q$ false.

   </details>

## Practice — independent task
<!-- bite: e77a3bd4-de24-4ee3-8323-82f32dab53c8 -->

Take the small world of rain, wet ground and an umbrella from this lesson, on paper:

1. Choose three propositions for it and write what each one means.
2. Write three knowledge-base sentences using at least three different connectives, one of them an implication.
3. Give two assignments (one where it rains on an umbrella-holder, one where it does not rain) and evaluate every sentence under each.
4. Build the full truth table for one of your compound sentences.

**Done when** all three sentences are evaluated correctly under both assignments, the table has $2^3 = 8$ rows if you used three propositions (4 if you used two), and you can say which classification your compound sentence falls into, with the row count to back it up.

## Tradeoffs, limits and extensions
<!-- bite: 0d9c27d1-8a93-4445-a6ce-c0d93834b2c1 -->

Propositional logic is exact but limited. Every proposition is a whole statement, so "Ana is tall" and "Ben is tall" need separate letters, and "everyone is tall" cannot be said at all — there is no variable ranging over people, and no way to say that two statements are about the same thing. Truth tables also explode: $n$ propositions need $2^n$ rows, so checking by table stops working beyond a handful of propositions. The next lesson fixes the first limit with variables and predicates; the lesson after fixes the second by deriving instead of tabulating.

## Before moving on
<!-- bite: 0f0810c3-87f2-4e11-aa86-83ca2bd6a0e6 -->

You're done when you can build a sentence with the five connectives, evaluate it under an assignment from the inside out, and classify it from its truth-table column with the row counts.

Recap: a knowledge base is a set of sentences. Propositional sentences are built from true-or-false letters with $\neg$, $\wedge$, $\vee$, $\to$ and $\leftrightarrow$; an assignment settles each one, and the truth table (all $2^n$ assignments) classifies the formula as tautology, contradiction or contingency. Frames, rules and semantic nets write knowledge down too, but only logic pins down exactly what follows.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]] argues why this exactness is worth its cost, and fixes propositional logic's biggest gap: it cannot talk about objects, only about whole statements.

## Related
<!-- bite: bce11828-ed64-4552-b45c-4ca3b26ffa6a -->

- [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]]: the previous lesson, writing problems as variables and constraints.
- [[mathematics/02-discrete-math/02-logic|Logic]]: connectives, implication and predicate logic in the maths subject.

## About this lesson
<!-- bite: 00c95944-3199-434c-9a42-ed97016736b6 -->

**Level:** introductory. Lesson 1 of section 06 (logic and knowledge). It covers knowledge bases, the four classic notations for knowledge, propositional sentences and connectives, assignments and models, truth tables, and the tautology–contradiction–contingency classification.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every truth value, row count and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`.
