---
id: bac48a3e-290c-4098-9caa-cb89bf219fd0
---

# Fuzzy Sets

**In a fuzzy set, a thing can belong a little, a lot or completely, instead of just in or out.**

## Before you start
<!-- bite: 10f931fd-7096-49d9-973f-015c070f552c -->

Read [[artificial-intelligence/08-reasoning-under-uncertainty/02-certainty-factors|Certainty Factors]] and [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|Reasoning Under Uncertainty]] first. You need graded belief and the rule-firing picture from both.

After this lesson you will be able to:

1. compute membership in triangular and trapezoidal fuzzy sets at given points;
2. combine memberships with fuzzy AND, OR and NOT;
3. run one fuzzy rule to a clipped output and a centroid, with the sums shown;
4. aggregate two rules' outputs and read off the combined centroid.

## What fuzzy sets are
<!-- bite: e81f7a24-24d6-463a-9b42-eff6bb3156d6 -->

A classical set says yes or no: a temperature of 28°C is in “hot” or it is not, by a threshold somebody chose. A **fuzzy set** replaces the threshold with a **membership function** $\mu(x)$ giving, for each value $x$, a degree between 0 and 1 of belonging. “Hot” might be the triangle that is 0 up to 10°C, rises to 1 at 25°C, and falls back to 0 at 40°C. At 28°C the membership is 0.8: mostly hot, not entirely.

Membership is not probability. “28°C is hot to degree 0.8” does not mean 80% of such days count as hot; it is one vague predicate applied to one measured value. The same temperature can simultaneously be partly hot, partly comfortable, partly cold — memberships across sets need not sum to anything. Rules then run on degrees: “if temperature is hot then fan speed is high” fires to the degree the temperature is hot.

## Think of it like this
<!-- bite: dec40122-3d1d-42e6-bc06-c3e83f2e5c4e -->

Think of describing bathwater. “Too hot to touch”, “just right”, “a bit chilly” are not switches flipped at exact degrees; 38°C is a little too hot, 42°C is a lot too hot, and no honest boundary separates them. Fuzzy sets write that honesty down: each description owns the temperature scale to a degree, high in its middle, fading at its edges.

**Where the analogy stops working.** Bathwater talk has no arithmetic. Membership functions do: AND, OR, NOT and rule inference over degrees are exact computations, and their outputs — a clipped curve, a centroid — are as checkable as any sum in this subject. Vagueness in, precision out, without pretending the vagueness away.

## Membership functions
<!-- bite: 1cb1a712-ea73-41dc-912e-0e1abe0e3aba -->

Two shapes cover most teaching examples. A **triangular** set $\text{trimf}(x; a, b, c)$ is 0 at and outside $a$ and $c$, 1 at the peak $b$, and straight lines between: rising $(x-a)/(b-a)$ for $a < x < b$, falling $(c-x)/(c-b)$ for $b < x < c$. A **trapezoidal** set $\text{trapmf}(x; a, b, c, d)$ rises from 0 at $a$ to 1 at $b$, stays 1 across the plateau $b$ to $c$, then falls to 0 at $d$. The four (or three) corner numbers are the whole definition — choose them, and every membership value follows by the line formulas.

## Worked example 1: a triangular set
<!-- bite: 5538a0fe-a83f-4971-b4cc-80b0f696a8b2 -->

**The set:** $\text{hot} = \text{trimf}(x; 10, 25, 40)$ over temperature $x$ in °C. **What we want:** $\mu_{\text{hot}}(17.5)$, $\mu_{\text{hot}}(25)$ and $\mu_{\text{hot}}(28)$.

Rising side, $10 < x < 25$: $(x - 10)/(25 - 10)$. At $x = 17.5$: $(17.5 - 10)/15 = 7.5/15 = 0.5$. At the peak $x = 25$: **1**. Falling side, $25 < x < 40$: $(40 - x)/(40 - 25)$. At $x = 28$: $(40 - 28)/15 = 12/15 = 0.8$.

**Answer: 0.5, 1 and 0.8 respectively** — and 0 at 10°C and at 40°C, by the corners.

## Seeing example 1
<!-- bite: 8b7b4edd-b0f3-4f8b-a040-580e1e91cdfb -->

The hot triangle with its marked points:

![A triangular membership curve for hot with corners at 10, 25 and 40 degrees: membership 1 at the peak 25, one half at 17 point 5 degrees and four fifths at 28 degrees.](../images/lg-fuzzy-tri.svg)

## Worked example 2: a trapezoidal set
<!-- bite: 303fc2a2-14b0-4470-8929-bd21997794af -->

**The set:** $\text{comfortable} = \text{trapmf}(x; 18, 22, 26, 30)$. **What we want:** $\mu(20)$, $\mu(24)$ and $\mu(28)$.

Rising side $18 < x < 22$: $(x - 18)/(22 - 18)$, so at 20°C: $2/4 = 0.5$. Plateau $22 \le x \le 26$: **1**, so at 24°C membership is 1. Falling side $26 < x < 30$: $(30 - x)/(30 - 26)$, so at 28°C: $2/4 = 0.5$.

**Answer: 0.5, 1 and 0.5.** The plateau is exactly what a triangle cannot say: a whole band of temperatures counts as fully comfortable.

## Seeing example 2
<!-- bite: 7657ea6c-0a2a-494c-8c90-d224d65f6795 -->

The trapezoid, plateau included:

![A trapezoidal membership curve for comfortable rising from 18 to 22 degrees, flat at membership 1 between 22 and 26, then falling to zero at 30 degrees.](../images/lg-fuzzy-trap.svg)

## Fuzzy operators
<!-- bite: c5975f10-6ca5-40fe-877a-42279e41b307 -->

Memberships combine pointwise, mirroring the certainty-factor shapes with a different algebra:

1. **AND:** $\mu_{A \wedge B}(x) = \min(\mu_A(x), \mu_B(x))$ — the lower curve caps the result.
2. **OR:** $\mu_{A \vee B}(x) = \max(\mu_A(x), \mu_B(x))$ — the higher curve lifts it.
3. **NOT:** $\mu_{\neg A}(x) = 1 - \mu_A(x)$ — the vertical flip.

## Worked example 3: combining hot and cold
<!-- bite: a5970092-a221-4d4a-98fb-fc3d97e168f2 -->

**What we know:** at $x = 20$°C, $\mu_{\text{hot}} = 2/3$ (rising side: $(20-10)/15$) and $\mu_{\text{cold}} = 0$ for $\text{cold} = \text{trimf}(x; -10, 0, 15)$, since 20 is past its right corner. **What we want:** AND, OR and NOT-hot at 20°C.

AND: $\min(2/3, 0) = 0$. OR: $\max(2/3, 0) = 2/3$. NOT hot: $1 - 2/3 = 1/3$.

**Answer: 0, 2/3 and 1/3.** The picture shows all four curves (hot, cold, their min and their max) so the pointwise rules are visible rather than memorised.

## Seeing example 3
<!-- bite: d9c8b1c3-2c23-4954-8c7c-0e1b182db354 -->

The two sets and their min and max envelopes:

![Two triangular membership curves, hot peaking at 25 degrees and cold peaking at 0, with their pointwise minimum in green and maximum in purple drawn across the temperature scale.](../images/lg-fuzzy-ops.svg)

## Fuzzy rule inference
<!-- bite: e3a1d2eb-9272-4c26-b267-0aec15e7e3f2 -->

A fuzzy rule “if temperature is hot then fan speed is high” fires with strength $\alpha$ equal to the premise membership. Its output set is the conclusion set **clipped** at $\alpha$: every membership capped at $\alpha$, $\mu_{\text{out}}(v) = \min(\mu_{\text{high}}(v), \alpha)$. Several rules' outputs **aggregate** by maximum, pointwise. A number finally comes from the **centroid** (centre of mass) of the aggregated curve over a chosen grid of output values $v_i$:

$$\text{output} = \frac{\sum_i v_i \, \mu(v_i)}{\sum_i \mu(v_i)}$$

## Worked example 4: one rule, then two
<!-- bite: 71a31202-14d4-4a4d-b34e-3d9d0b992e7b -->

**What we know:** temperature 28°C, so $\alpha_1 = \mu_{\text{hot}}(28) = 0.8$ for “if temp is hot then speed is high”, with $\text{high} = \text{trimf}(v; 4, 8, 12)$ over speed levels $v \in \{0, 2, 4, 6, 8, 10\}$. A second rule, “if humidity is high then speed is medium”, fires at $\alpha_2 = 0.6$ onto $\text{medium} = \text{trimf}(v; 0, 4, 8)$. **What we want:** the clipped outputs, their aggregate, and the centroid.

Rule 1 clipped at $0.8$: $[0, 0, 0, 1/2, 4/5, 1/2]$. Centroid: numerator $6 \times \frac12 + 8 \times \frac45 + 10 \times \frac12 = 72/5$; denominator $9/5$; ratio $8$.

Rule 2 unclipped: $[0, 1/2, 1, 1/2, 0, 0]$; clipped at $0.6$: $[0, 1/2, 3/5, 1/2, 0, 0]$. Aggregated by maximum with rule 1: $[0, 1/2, 3/5, 1/2, 4/5, 1/2]$. Centroid: numerator $1 + 12/5 + 3 + 32/5 + 5 = 89/5$; denominator $1/2 + 3/5 + 1/2 + 4/5 + 1/2 = 29/10$; ratio $(89/5)/(29/10) = 178/29 \approx 6.14$.

**Answer: rule 1 alone commands speed 8; with the humidity rule aggregated, the centroid falls to about 6.14.** Two rules genuinely compromise — that is aggregation doing its one job.

## Seeing example 4
<!-- bite: d971d1c9-ace9-4d80-8842-d0a35a3fbdf5 -->

Clipped and aggregated memberships on the speed grid, centroid marked:

![Grouped bars on speed levels 0 to 10 showing rule 1 clipped at 0 point 8 in blue and the maximum-aggregated curve in orange, with a dashed centroid line near 6 point 14.](../images/lg-fuzzy-inference.svg)

## Terms used in this lesson
<!-- bite: 7ce07ca5-74df-4cc3-bbac-f0255ceef775 -->

1. **Fuzzy set**: This is a set defined by a membership function assigning each value a degree in $[0, 1]$.
2. **Membership function**: This is the curve $\mu(x)$ giving the degree to which $x$ belongs to the set.
3. **Triangular / trapezoidal set**: These are membership functions defined by three or four corner points, rising, peaking or plateauing, and falling.
4. **Fuzzy AND / OR / NOT**: These are min, max and $1 - \mu$ applied pointwise to memberships.
5. **Firing strength**: This is the premise membership $\alpha$ with which a fuzzy rule fires.
6. **Clipping**: This is capping an output set's memberships at the firing strength: $\min(\mu, \alpha)$.
7. **Aggregation**: This is combining rules' clipped outputs pointwise, here by maximum.
8. **Centroid**: This is the weighted-average output $\sum v_i \mu(v_i) / \sum \mu(v_i)$ over the chosen grid.

## Common pitfalls and traps
<!-- bite: c07db4c9-c17c-42cc-bb9d-4685d6e3a0e1 -->

- **Reading membership as probability.** $\mu_{\text{hot}}(28) = 0.8$ is not “80% chance of being hot”; the temperature is known, the predicate is graded.
- **Expecting memberships to sum to 1.** Hot, comfortable and cold overlap freely; 20°C is $2/3$ hot and $1/2$ comfortable at once.
- **Clipping with the wrong $\alpha$.** The cap is the firing strength from the premise — rule 1's 0.8, not the output peak's 1.
- **Centroid over the wrong grid.** The sums run over the output values you actually tabulated; change the grid, and the centroid moves.
- **Averaging instead of aggregating rules.** Maximum keeps the stronger rule's claim at each point; averaging would let a weak rule dilute a strong one.

## Check your understanding
<!-- bite: 82efb0e7-10a9-479c-8358-e99fd939a33c -->

Try each one before you open the answer.

1. <!-- q: mcq id="a527ad7b" -->
   Membership $\mu_{\text{hot}}(28) = 0.8$ means:

   - [ ] an 80% probability that 28°C is hot
   - [x] 28°C belongs to “hot” to degree 0.8
   - [ ] 28°C is hot on 80% of days
   - [ ] the sensor is 80% certain

   <details><summary>Answer</summary>

   Degree of belonging for a known value. Membership grades the vague predicate; it is not a probability over cases.

   </details>

2. <!-- q: exact id="795af1ce" answer="0.666667" sigfigs="2" accept="2/3" -->
   For $\text{hot} = \text{trimf}(x; 10, 25, 40)$, what is $\mu_{\text{hot}}(20)$?

   <details><summary>Answer</summary>

   $(20 - 10) / (25 - 10) = 2/3 \approx 0.67$ on the rising side.

   </details>

3. <!-- q: gap id="566f8589" answers="1 - membership|one minus membership" -->
   Fuzzy NOT is computed pointwise as ___.

   <details><summary>Answer</summary>

   One minus membership: $\mu_{\neg A}(x) = 1 - \mu_A(x)$, the vertical flip of the curve.

   </details>

4. <!-- q: mcq id="a74d5a76" -->
   Fuzzy AND of two memberships at a point takes their:

   - [x] minimum
   - [ ] maximum
   - [ ] average
   - [ ] product

   <details><summary>Answer</summary>

   The minimum: the weaker membership caps the conjunction, curve-wise as in worked example 3.

   </details>

5. <!-- q: open id="598ec78d" -->
   Why can a temperature be 0.67 hot and 0.5 comfortable at the same time without contradiction?

   <details><summary>Answer</summary>

   Memberships grade different vague predicates independently; nothing forces them to sum to 1. At 20°C the rising hot edge and the comfortable trapezoid genuinely overlap.

   </details>

## Check your understanding: worked problems
<!-- bite: 7b19ca28-a053-436e-bda1-95dd9fcb7459 -->

Compute each before opening the answer.

1. <!-- q: exact id="6cbe0e00" answer="0.5" accept="1/2" -->
   For $\text{comfortable} = \text{trapmf}(x; 18, 22, 26, 30)$, what is $\mu(28)$?

   <details><summary>Answer</summary>

   $0.5$, on the falling side: $(30 - 28) / (30 - 26) = 2/4$.

   </details>

2. <!-- q: exact id="fc715347" answer="0.6" -->
   If $\mu_{\text{hot}} = 0.8$ and $\mu_{\text{humid}} = 0.6$ at some reading, what is their fuzzy AND?

   <details><summary>Answer</summary>

   $\min(0.8, 0.6) = 0.6$: the weaker membership caps the conjunction.

   </details>

3. <!-- q: exact id="e966d462" answer="5" -->
   On the grid $v \in \{0, 5, 10\}$ with memberships $\{0.5, 1, 0.5\}$, what is the centroid?

   <details><summary>Answer</summary>

   $(0 \times 0.5 + 5 \times 1 + 10 \times 0.5) / (0.5 + 1 + 0.5) = 10 / 2 = 5$.

   </details>

4. <!-- q: mcq id="167b2871" -->
   A rule fires with strength $\alpha = 0.8$ onto an output set peaking at membership 1. At the peak, the clipped membership is:

   - [ ] 1, unchanged
   - [x] 0.8, capped by clipping
   - [ ] 0.2, the complement
   - [ ] 0, aggregation removes it

   <details><summary>Answer</summary>

   0.8: clipping applies $\min(\mu, \alpha)$ pointwise, so the peak is capped at the firing strength.

   </details>

5. <!-- q: sketch id="e59ad342" -->
   Sketch the hot triangle $\text{trimf}(x; 10, 25, 40)$ and mark the membership at 20°C.

   <details><summary>Answer</summary>

   ![Answer membership of 20 degrees in the hot triangle with corners 10, 25 and 40, marked at two thirds on the rising side.](../images/lg-fuzzy-sketch.svg)

   **What to check in your drawing**

   - Triangle through (10, 0), (25, 1), (40, 0).
   - Marked point at 20°C sitting at height 2/3 on the rising side.
   - Axes labelled: temperature horizontal, membership 0 to 1 vertical.

   </details>

## Practice — independent task
<!-- bite: 9deac08e-238e-49e4-be22-3321e3abd798 -->

On paper, with the hot and comfortable sets of this lesson:

1. Tabulate $\mu_{\text{hot}}$ and $\mu_{\text{comfortable}}$ at 15, 20, 25, 30 and 35°C.
2. At each temperature, compute their fuzzy AND and OR from your table.
3. For the rule “if hot then speed high” of worked example 4, recompute the clipped output and centroid at 20°C (firing strength from your table).

**Done when** every membership and combination matches the line formulas, the centroid arithmetic is shown in full (numerator and denominator separately), and you can say which temperature in your table is most comfortable by membership — and whether that had to coincide with hottest.

## Tradeoffs, limits and extensions
<!-- bite: 4b7de0f3-0b86-4f05-b62f-969bc7d94910 -->

Fuzzy sets model vagueness, not ignorance: they say how hot 28°C *is*, not how unsure you are about the thermometer — that was the last two lessons' territory, and confusing the two is the standing trap. The corner points are somebody's judgement, and shifting them shifts every answer, centroid included; meaningful outputs need meaningful curves. Aggregation by maximum is the simplest choice taught here — sum-based aggregation and full defuzzification methods exist beyond it. But the core lesson stands: graded predicates, min/max logic, clipped rules and a centroid turn “fairly hot, so quite fast” into arithmetic a program can check.

## Before moving on
<!-- bite: f65d15bf-63ee-4fc3-a61e-f3edc20893e2 -->

You're done when you can compute memberships on triangular and trapezoidal sets, combine them with min, max and complement, clip a rule's output at its firing strength, aggregate by maximum, and take a centroid with both sums shown.

Recap: fuzzy sets grade belonging on $[0, 1]$ by a membership curve. AND is min, OR is max, NOT is $1 - \mu$; a rule fires at its premise membership, clips its conclusion there, aggregates by maximum with its fellows, and answers by centroid — 8 for the hot rule alone at 28°C, about 6.14 once the humidity rule joins.

**Next:** this is the last lesson of the subject. Test yourself next: the [[artificial-intelligence/question-bank|AI Question Bank]] — now complete for sections 01 to 08 — the three checkpoint exams and four mock exams listed under “Test yourself” in the [[artificial-intelligence/index|Artificial Intelligence]] index, or revisit any lesson's quiz from the start.

## Related
<!-- bite: ade2aacc-30ef-44c7-916e-3c06ca1381a9 -->

- Previous: [[artificial-intelligence/08-reasoning-under-uncertainty/02-certainty-factors|Certainty Factors]] — graded belief in conclusions, beside graded predicates here.
- [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|Reasoning Under Uncertainty]]: exact probabilities, the third way of numbering doubt in this section.

## About this lesson
<!-- bite: 9042cec5-64e3-4dd6-a160-612209421a68 -->

**Level:** intermediate. Lesson 3 of section 08 (reasoning under uncertainty), and the last lesson of the subject. It covers membership by degree (triangular and trapezoidal functions), fuzzy AND/OR/NOT, and fuzzy rule inference by clipping, maximum aggregation and centroid defuzzification, every value asserted in code.

**Source:** planned from the SSG 311 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every membership, clipped value, centroid and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`.
