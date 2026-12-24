---
id: 903202a7-5265-4f78-8c47-98c9c886457c
---

# Certainty Factors

**MYCIN, a medical expert system, scored its beliefs with certainty factors instead of probabilities.**

## Before you start
<!-- bite: 6c08cb9c-9825-4716-a54c-cca7bec76cb1 -->

Read [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|Reasoning Under Uncertainty]] and [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing Expert Systems]] first. You need degrees of belief and the forward-chaining engine this lesson numbers.

After this lesson you will be able to:

1. state what a certainty factor between −1 and 1 means, positive and negative;
2. fire a rule by combining premise factors (AND, OR, NOT) with the rule's strength;
3. combine two evidences for one conclusion by the MYCIN rules, both sign cases;
4. run the certainty-factor engine in Python and read its combined values.

## What certainty factors are
<!-- bite: c7f54202-dcc6-4f65-acb0-8a487b9a948c -->

A **certainty factor** attaches a graded belief to a conclusion: $\text{CF}(h) \in [-1, 1]$, where $+1$ is certain belief, $-1$ is certain disbelief, and $0$ is no evidence either way. It is not a probability — it need not sum over alternatives, and two rival conclusions can both carry high factors. It is a bookkeeping device for expert judgement: the specialist says “this symptom pattern makes flu quite likely, strength 0.8”, and the system does arithmetic with that grade.

Each rule carries a **rule strength** in the same scale. Evidence arrives as premise certainty factors; the engine combines premises, scales by the rule strength to get the conclusion's factor from that rule, and combines conclusions from different rules that reach the same proposition. That is the whole calculus — three combination rules, one per shape of combination.

## Think of it like this
<!-- bite: eb101ea8-446d-4fbb-aa64-9db5c95fd9c7 -->

Think of a senior doctor's confidence, written down. “Fever and cough together point to flu, fairly strongly.” A second doctor adds, independently, “the lab test points the same way, strongly”. The senior then merges the two opinions into one louder verdict — stronger than either, without pretending to a measurement nobody made. Certainty factors are that merging, made mechanical.

**Where the analogy stops working.** Doctors can argue about whether the merge is fair. The algebra cannot: it has fixed rules, and its numbers are exactly as meaningful as the grades fed in. Garbage strengths in, confidently wrong combined factors out — the explanation facility from the last lesson still has to show every grade's provenance.

## Combining premises: AND, OR, NOT
<!-- bite: d36c7414-5dd2-4ba4-8767-46bdf7e46ab8 -->

A rule fires on the combined strength of its premises. For premise certainty factors $x$ and $y$:

1. **AND** takes the **minimum**: $\text{CF}_{\wedge} = \min(x, y)$ — a conjunction is only as certain as its weakest premise.
2. **OR** takes the **maximum**: $\text{CF}_{\vee} = \max(x, y)$ — one strong premise is enough.
3. **NOT** negates: $\text{CF}_{\neg} = -x$.

The rule then contributes $\text{rule strength} \times \text{premise CF}$ to its conclusion (a premise combination at or below zero contributes nothing). Worked example 2 runs all three shapes.

## Combining conclusions from several rules
<!-- bite: 8b61f9dc-1d5e-4179-a226-91822a1f9e44 -->

Two rules concluding the same proposition with factors $x$ and $y$ merge by sign:

1. **Both positive:** $x + y - xy$ — corroboration helps, with diminishing returns; the result stays below 1.
2. **Both negative:** $x + y + xy$ — disconfirmation compounds likewise toward −1.
3. **Opposite signs:** $\dfrac{x + y}{1 - \min(|x|, |y|)}$ — the evidence nearer certainty pulls harder; equal opposites cancel to 0.

These are the MYCIN combination rules. They are not probability theory and do not pretend to be: no prior is needed, rival conclusions may both score highly, and the same evidence counted through two rules corroborates exactly as if independent. That looseness is the price of asking nothing from the expert beyond graded rules — and the reason the next lesson's fuzzy sets exist.

## Worked example 1: one rule fires
<!-- bite: 22b2f819-7a81-4b09-a9fb-62e283a6e0e8 -->

**What we know:** $\text{CF}(\text{fever}) = 0.9$, $\text{CF}(\text{cough}) = 0.7$. Rule R1: fever AND cough → flu, strength $0.8$. **What we want:** $\text{CF}(\text{flu})$ from R1.

Premise combination (AND = minimum): $\min(0.9, 0.7) = 0.7$. Scale by rule strength: $0.8 \times 0.7 = 0.56$.

**Answer: CF(flu) = 0.56 from R1** — the weaker premise (cough) capped the rule, however certain the fever reading was.

## Seeing example 1
<!-- bite: 64174c72-5e88-4edc-a8c0-86d6aeacd321 -->

The single-rule result on the certainty scale:

![A certainty factor scale from minus 1 to plus 1 with the flu conclusion from rule R1 marked at 0 point 56, computed as the minimum premise 0 point 7 times rule strength 0 point 8.](../images/lg-cf-rule.svg)

## Worked example 2: OR and NOT premises
<!-- bite: f157b9c3-09a0-4ebb-a0fc-7147d05f7f15 -->

**What we know:** $\text{CF}(\text{pollen}) = 0.8$, $\text{CF}(\text{dust}) = 0.5$, $\text{CF}(\text{fever}) = -0.8$ (fever confidently absent). Rules: R3 pollen OR dust → allergy, strength $0.9$; R4 NOT fever → rest advised, strength $0.75$. **What we want:** both conclusions' factors.

R3: OR takes the maximum premise, $\max(0.8, 0.5) = 0.8$; times $0.9$ gives **0.72**. R4: NOT negates, $-\text{CF}(\text{fever}) = 0.8$; times $0.75$ gives **0.6**.

**Answer: CF(allergy) = 0.72, CF(rest advised) = 0.6.** Note the second: confidently *absent* fever is positive evidence for the NOT premise — negative factors are evidence too, with the sign flipped by NOT.

## Seeing example 2
<!-- bite: 54c7b342-8aae-4e42-8be0-fa08538002ed -->

The three premise combinations side by side:

![Bars showing AND taking the minimum with fever 0 point 9 and cough 0 point 7 giving 0 point 7, OR taking the maximum with pollen 0 point 8 and dust 0 point 5 giving 0 point 8, and NOT fever with CF minus 0 point 8 giving 0 point 8.](../images/lg-cf-andor.svg)

## Worked example 3: two rules, one conclusion
<!-- bite: dea0e787-7e78-4f62-88c4-93c5820f8242 -->

**What we know:** R1 gives $\text{CF}(\text{flu}) = 0.56$; R2 (positive lab test, CF $0.8$, rule strength $0.9$) gives $0.72$. **What we want:** the combined $\text{CF}(\text{flu})$.

Both positive, so combine by $x + y - xy$: $0.56 + 0.72 - 0.56 \times 0.72 = 1.28 - 0.4032 = 0.8768$.

**Answer: 0.8768** — stronger than either rule alone, strictly below 1. Corroborating evidence helps; it can never manufacture certainty.

## Seeing example 3
<!-- bite: f8ed52cb-1e55-4cd9-a57f-84cb0b0bda0c -->

The two contributions and their combination:

![Bars for CF(flu) from rule R1 at 0 point 56, from rule R2 at 0 point 72, and combined at 0 point 8768 by the both-positive rule x plus y minus x times y.](../images/lg-cf-combine.svg)

## Worked example 4: evidence against
<!-- bite: 3236a71c-8d82-410a-b31a-315566106d19 -->

**What we know:** combined CF(flu) $= 0.8768$; a further test argues against flu with CF $-0.6$. **What we want:** the updated factor.

Opposite signs, so divide: $\dfrac{0.8768 - 0.6}{1 - \min(0.8768, 0.6)} = \dfrac{0.2768}{0.4} = 0.692$.

**Answer: 0.692.** The negative test weakens flu without erasing two corroborating positives — and note the denominator: because the opposing factor (0.6) is the smaller magnitude, the positive side pulls harder than a plain average would.

## Seeing example 4
<!-- bite: 71b1139a-47da-4a8d-abc3-063043d8913d -->

Before and after the negative test, on the scale:

![A certainty factor scale showing CF(flu) moving from 0 point 8768 before a negative test to 0 point 692 after combining with minus 0 point 6 by the opposite-sign rule.](../images/lg-cf-opposite.svg)

## Certainty factors in Python
<!-- bite: a34818b7-dfae-4bf8-a49d-01f3382c36dc -->

The calculus above as code — premise combination, rule firing, conclusion combination. No probabilities are consulted. Save it as `cf.py` and run `python3 cf.py`.

```python
def combine(x, y):
    if x >= 0 and y >= 0:
        return x + y - x * y
    if x <= 0 and y <= 0:
        return x + y + x * y
    return (x + y) / (1 - min(abs(x), abs(y)))

def fire(rule_strength, premise_cf):
    return rule_strength * premise_cf if premise_cf > 0 else 0.0

r1 = fire(0.8, min(0.9, 0.7))
r2 = fire(0.9, 0.8)
combined = combine(r1, r2)
after = combine(combined, -0.6)

print(f"R1 flu CF: {r1:.4f}")
print(f"R2 flu CF: {r2:.4f}")
print(f"combined flu CF: {combined:.4f}")
print(f"after negative test CF: {after:.4f}")
```

## Certainty factors in Python: what it prints
<!-- bite: 705dcdf5-1024-48ac-9b3d-c566e534430b -->

Run it, and it prints:

```
R1 flu CF: 0.5600
R2 flu CF: 0.7200
combined flu CF: 0.8768
after negative test CF: 0.6920
```

Worked examples 1, 3 and 4, mechanically — the same three numbers, from the same three combination rules, with no prior and no Bayes denominator anywhere in sight.

## Terms used in this lesson
<!-- bite: 7af5703e-f1a2-445d-aa73-ac94f9e79904 -->

1. **Certainty factor**: This is a graded belief in $[-1, 1]$: $+1$ certain, $-1$ certainly not, $0$ no evidence.
2. **Rule strength**: This is the factor a rule contributes per unit of premise certainty, in the same scale.
3. **Premise combination**: This is AND as minimum, OR as maximum, NOT as negation, applied before firing.
4. **Conclusion combination**: This is merging same-conclusion factors: $x + y - xy$ (both positive), $x + y + xy$ (both negative), or the opposite-sign quotient.
5. **MYCIN**: This is the Stanford expert system whose certainty-factor calculus this lesson teaches.
6. **Corroboration**: This is independent-seeming evidence for the same conclusion raising its factor toward, never to, certainty.

## Common pitfalls and traps
<!-- bite: d5a72b99-ea5b-46ac-b37f-dbfe6f1bf12a -->

- **Reading a CF as a probability.** CF(flu) = 0.8768 is not “87.68% of such patients have flu”; no prior or population was ever consulted.
- **Averaging same-sign evidences.** Two positives combine by $x + y - xy$, always at least the larger — corroboration strengthens.
- **Forgetting the denominator in opposite signs.** $(x+y)/(1-\min)$ is not $x+y$; the stronger-magnitude side must win harder than the sum suggests.
- **Firing on a non-positive premise.** A rule whose combined premise is at or below zero contributes nothing, however strong its rule factor.
- **Double-counting one observation through two rules.** The algebra treats rule outputs as corroboration even when they share a premise — elicitation must avoid counting the same evidence twice.

## Check your understanding
<!-- bite: c765f2b4-aff6-412b-8f7a-0a21ea23b6fb -->

Try each one before you open the answer.

1. <!-- q: mcq id="b129a54f" -->
   A certainty factor of $-1$ for a conclusion means:

   - [ ] no evidence about it
   - [x] certain disbelief in it
   - [ ] a probability of −1 (impossible value)
   - [ ] the weakest positive evidence

   <details><summary>Answer</summary>

   Certain disbelief: the scale runs −1 (certainly not) through 0 (no evidence) to +1 (certain).

   </details>

2. <!-- q: exact id="1051c8b2" answer="0.56" -->
   R1 (strength $0.8$) fires on premises with combined CF $0.7$. What CF does it contribute to its conclusion?

   <details><summary>Answer</summary>

   $0.8 \times 0.7 = 0.56$.

   </details>

3. <!-- q: gap id="0595c2d2" answers="minimum|min" -->
   AND combines premise certainty factors by taking their ___.

   <details><summary>Answer</summary>

   The minimum: a conjunction is only as certain as its weakest premise. OR takes the maximum.

   </details>

4. <!-- q: mcq id="10f21a79" -->
   Two positive factors $0.5$ and $0.5$ for one conclusion combine to:

   - [ ] 0.5, their average
   - [x] 0.75
   - [ ] 1.0, certainty
   - [ ] 0.25, their product

   <details><summary>Answer</summary>

   $0.5 + 0.5 - 0.25 = 0.75$: corroboration strengthens, with diminishing returns toward 1.

   </details>

5. <!-- q: open id="a556643a" -->
   Why did MYCIN's designers prefer certainty factors over probabilities for their rule base?

   <details><summary>Answer</summary>

   Experts could grade rules directly (strength 0.8, say) without supplying priors or defending independence assumptions Bayes' rule needs. The price — uncalibrated numbers with double-counting risks — was accepted for usable elicitation.

   </details>

## Check your understanding: worked problems
<!-- bite: 2f6bd0db-9eb0-41c0-9111-a81b2e8b260e -->

Compute each before opening the answer. The combination rules are the lesson's.

1. <!-- q: exact id="54a8735f" answer="0.75" -->
   Combine CFs $0.5$ and $0.5$ for the same conclusion (both positive).

   <details><summary>Answer</summary>

   $0.5 + 0.5 - 0.5 \times 0.5 = 0.75$.

   </details>

2. <!-- q: exact id="b81bb34b" answer="-0.58" -->
   Combine CFs $-0.4$ and $-0.3$ for the same conclusion (both negative).

   <details><summary>Answer</summary>

   $-0.4 - 0.3 + (-0.4)(-0.3) = -0.7 + 0.12 = -0.58$: disconfirmation compounds toward −1.

   </details>

3. <!-- q: exact id="b90e2f3a" answer="0.428571" sigfigs="2" accept="3/7" -->
   Combine CFs $0.6$ and $-0.3$ (opposite signs). Give the result to two significant figures or better.

   <details><summary>Answer</summary>

   $(0.6 - 0.3) / (1 - 0.3) = 0.3 / 0.7 = 3/7 \approx 0.43$ at two significant figures.

   </details>

4. <!-- q: mcq id="040dfb80" -->
   A rule of strength $0.9$ has premise combination $-0.3$. It contributes to its conclusion:

   - [ ] $-0.27$
   - [ ] $0.63$
   - [x] nothing — non-positive premises do not fire
   - [ ] $0.9$

   <details><summary>Answer</summary>

   Nothing. Firing requires a positive combined premise; the contribution is 0, not a negative scaling.

   </details>

5. <!-- q: sketch id="6be04065" -->
   Draw the evidence tree combining CFs $0.5$ and $0.5$ for one conclusion: root with the combined value, the two evidences as leaves, and the combination rule used.

   <details><summary>Answer</summary>

   ![Answer evidence tree combining two certainty factors 0.5 and 0.5 for the same conclusion by x plus y minus x times y, giving 0.75.](../images/lg-cf-tree.svg)

   **What to check in your drawing**

   - Root labelled with the combined factor 0.75.
   - Two leaves labelled 0.5 and 0.5, joined to the root.
   - The both-positive rule $x + y - xy$ named on the join, with its arithmetic somewhere on the page.

   </details>

## Practice — independent task
<!-- bite: f889c651-dc5c-4328-87aa-3fd7169fc25c -->

Build a three-rule certainty-factor case on paper, then in Python:

1. Choose a conclusion and three evidences with CFs you assign (one of them negative).
2. Fire each rule over its premises (use at least one AND and one OR), then combine all contributions step by step, stating each rule you apply.
3. Add your numbers to a copy of `cf.py` and compare every printed value with your hand combination.

**Done when** hand and code agree to four decimal places at every combination, the sign case used at each merge is justified in your working, and you can say which single evidence most moved the final factor.

## Tradeoffs, limits and extensions
<!-- bite: 59006b7b-c2ca-4ef1-a814-a60b7d9feb04 -->

Certainty factors trade coherence for askability. The numbers need no priors and no independence defence, but they are correspondingly uncalibrated: the same evidence routed through two rules corroborates itself, rival conclusions can both end near +1, and nothing in the algebra knows that 0.8768 came from overlapping premises. MYCIN's successors kept the elicitation convenience and repaired the arithmetic in different directions — probabilities where priors exist, fuzzy membership where the predicates themselves are graded. That second repair is the next lesson.

## Before moving on
<!-- bite: 0a89cdae-d732-47e1-bffd-d17712fea65b -->

You're done when you can fire a rule through AND/OR/NOT premises, combine same-sign and opposite-sign conclusions with the right formula each time, and say in one sentence why these numbers are not probabilities.

Recap: a certainty factor grades belief from −1 to +1. Premises combine by min, max and negation, scale by rule strength, and same-conclusion factors merge by $x+y-xy$, $x+y+xy$, or the opposite-sign quotient — corroboration without priors, and without calibration.

**Next:** [[artificial-intelligence/08-reasoning-under-uncertainty/03-fuzzy-sets|Fuzzy Sets]] grades the predicates themselves: “hot” and “tall” by membership degree, with its own min/max algebra and rule inference.

## Related
<!-- bite: 967256ee-9f9b-42f4-8288-b61257201d74 -->

- [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|Reasoning Under Uncertainty]]: the previous lesson, exact probabilities beside these graded ones.
- [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing Expert Systems]]: the rule engine these factors number.

## About this lesson
<!-- bite: 8e4c6015-c826-412a-9dff-5c607d5bafe9 -->

**Level:** intermediate. Lesson 2 of section 08 (reasoning under uncertainty). It covers the MYCIN certainty-factor calculus — $-1$ to $1$ grades, AND/OR/NOT premise combination, rule firing by strength, and the three conclusion-combination rules — with a runnable Python implementation whose printed values match the worked examples.

**Source:** planned from the SSG 311 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every combined factor and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the Python engine was extracted from this lesson and run, and its printed output matches the text.
