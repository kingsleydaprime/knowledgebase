---
id: ccc01a5e-099b-4866-912f-88f1ae62490b
---

# Reasoning Under Uncertainty

**Bayes' rule tells you how much to change your mind when new evidence arrives.**

## Before you start
<!-- bite: 09b87ddf-7da6-4b74-a675-f48c54ae765e -->

Read [[artificial-intelligence/07-planning/01-planning|Planning]] and [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]] first. You need states and goals from planning, and entailment from reasoning — this lesson replaces all-or-nothing truth with degrees.

After this lesson you will be able to:

1. read joint, marginal and conditional probabilities from a count table;
2. derive and apply Bayes' rule to a test result;
3. explain the base-rate fallacy with counts, not slogans;
4. update a belief with a second independent test, naming the independence assumption.

## What reasoning under uncertainty is
<!-- bite: 95f69fe7-f615-4bd1-885b-e451d1c19957 -->

Every system so far in this subject assumed its facts were settled: a proposition held or it did not, a rule fired or it did not. Real evidence refuses that contract. Sensors misread, symptoms overlap, tests err, and the world declines to say which case it is in. Reasoning under uncertainty is the discipline of working with that honestly: attaching a **degree of belief** — a probability between 0 and 1 — to propositions instead of a bare true or false, and updating those degrees as evidence arrives.

Probability here is deliberately plain: of a large pile of similar cases, the fraction landing each way. “A 30% chance of rain” over many such days means rain on about 30 of every 100 similar days. Everything in this lesson is counting, carefully organised — the pictures are trees over counts, and every percentage can be traced back to whole cases.

## Think of it like this
<!-- bite: 6432ccff-4367-466d-85a2-7ab67452f226 -->

Think of a weather forecaster saying “30% chance of rain tomorrow”. Nobody expects it to rain three-tenths of the day; the number says that on about 30 of every 100 days looked like this one in the past, it rained. Degrees of belief work the same way: they grade how often a proposition like this one turned out true.

**Where the analogy stops working.** A forecaster's 30% is a long-run frequency over similar days. AI often needs a belief about one single case — *this* patient, *this* plant — where no pile of identical cases exists. Probability still applies, now as a judged degree of belief, and Bayes' rule is the arithmetic that updates it honestly. The numbers below are frequencies first; the belief reading comes free once the counting is clear.

## Joint, marginal and conditional probability
<!-- bite: 63d67cb7-913b-4c32-9ce1-f118c840ee63 -->

For two propositions $A$ and $B$, the **joint** probability $P(A \wedge B)$ is the fraction of cases where both hold. Summing over $B$ gives the **marginal** $P(A)$: the fraction where $A$ holds, whatever $B$ does. The **conditional** probability restricts the pile to cases where $B$ holds:

$$P(A \mid B) = \frac{P(A \wedge B)}{P(B)}$$

read “probability of $A$ given $B$”. Conditioning is not symmetric: $P(A \mid B)$ and $P(B \mid A)$ generally differ, because they divide the same joint count by different pile sizes. Worked example 1 makes that concrete with weather counts.

## Seeing conditioning
<!-- bite: 706f2636-7343-4dc4-871f-28feb22f3a35 -->

Conditioning as throwing away the cases where the condition fails, then counting inside what remains:

![A pile diagram: of 1000 days, the inner pile of 500 cloudy days contains 180 rainy-and-cloudy days, so P(rain given clouds) is 180 of 500, 9/25.](../images/lg-cond-pile.svg)

## Bayes' rule
<!-- bite: 13319a4c-fa69-4591-a563-8ab09146b6a0 -->

Write the joint count two ways — $P(A \wedge B) = P(A \mid B)P(B) = P(B \mid A)P(A)$ — and rearrange the conditional definition. The result is **Bayes' rule**, the update law for belief:

$$P(A \mid B) = \frac{P(B \mid A)\, P(A)}{P(B)}$$

In test language: $P(\text{disease} \mid +)$ is (how often diseased cases test positive, times how common the disease is beforehand) divided by (how often anyone tests positive). The denominator splits over both possibilities:

$$P(B) = P(B \mid A)P(A) + P(B \mid \neg A)P(\neg A)$$

so every Bayes calculation needs three inputs: the **prior** $P(A)$ before evidence, the **sensitivity** $P(+ \mid A)$, and the **false-positive rate** $P(+ \mid \neg A)$. Part 2 of this lesson's examples shows why skipping the prior is the classic blunder.

## Seeing Bayes' rule
<!-- bite: 209c1be2-95dc-4fbb-b73d-a7788ab931cf -->

The three inputs and the posterior they produce, with the test numbers of worked example 2:

![Three labelled boxes for prior 1/100, sensitivity 99/100 and false-positive rate 5/100 above the Bayes formula in words, with the posterior P(D given positive) equal to 1/6 below.](../images/lg-bayes-formula.svg)

## Independence
<!-- bite: e96b1629-c07b-40a5-afc5-f2e696d43255 -->

Two tests are **conditionally independent** given the disease status when, once disease or no-disease is fixed, one's result says nothing about the other's. That assumption is what licenses updating twice in a row: the posterior from the first test becomes the prior for the second. It is an assumption, not a theorem — two tests that probe the same underlying signal tend to err together, and updating as if they were independent double-counts the evidence. Name it every time it is used; worked example 4 leans on it explicitly.

## Worked example 1: conditioning is not symmetric
<!-- bite: a8063d7d-dc2f-47c2-b710-1ca1ab39011b -->

**What we know:** over 1,000 days, rain-and-clouds 180, rain-and-clear 20, dry-and-clouds 320, dry-and-clear 480. **What we want:** $P(\text{rain} \mid \text{clouds}) = ?$ and $P(\text{clouds} \mid \text{rain}) = ?$

Count the piles. Clouds covered $180 + 320 = 500$ days, of which 180 were rainy: $P(\text{rain} \mid \text{clouds}) = 180/500 = 9/25 = 0.36$. Rain fell on $180 + 20 = 200$ days, of which 180 were cloudy: $P(\text{clouds} \mid \text{rain}) = 180/200 = 9/10 = 0.9$.

**Answer: 0.36 one way, 0.9 the other.** Same joint count (180), different denominators — the piles being conditioned on are different sizes.

## Seeing example 1
<!-- bite: 90ffe7fa-82c3-46b4-954f-24f6d72e1013 -->

The joint counts with their marginals:

![A joint frequency table over 1000 days: rain and clouds 180, rain and clear sky 20, dry and clouds 320, dry and clear 480, with row totals 200 and 800 and column totals 500 and 500.](../images/lg-joint-table.svg)

## Worked example 2: the medical test that looks certain
<!-- bite: f6cf4a8e-0ff1-4338-baf8-1f6677355864 -->

**The formula:** $P(D \mid +) = \dfrac{P(+ \mid D)\,P(D)}{P(+ \mid D)\,P(D) + P(+ \mid \neg D)\,P(\neg D)}$.

**What we know:** prevalence $P(D) = 1\%$; sensitivity $P(+ \mid D) = 99\%$; false-positive rate $P(+ \mid \neg D) = 5\%$. **What we want:** $P(D \mid +) = ?$

Count instead of reaching for decimals. Take 10,000 people. Diseased: $10{,}000 \times 1\% = 100$, of whom 99 test positive. Healthy: 9,900, of whom $5\%$ — 495 people — also test positive. Positive results total $99 + 495 = 594$, and only 99 of them are diseased:

$$P(D \mid +) = \frac{99}{99 + 495} = \frac{1}{6} \approx 0.167$$

**Answer: about 17%, not 99%.** The test is excellent; the disease is rare. Among positives, most come from the huge healthy pile — that is the **base-rate fallacy** when it is missed: reading sensitivity as if it were the posterior.

## Seeing example 2
<!-- bite: 97fd05c1-2bb4-471a-8883-a3b1968da8ba -->

The same counts as a tree over 10,000 people:

![A probability tree over 10000 people: 100 diseased give 99 true positives and 1 false negative, 9900 healthy give 495 false positives and 9405 true negatives, so positives are diseased only 99 times in 594.](../images/lg-bayes-tree.svg)

## Worked example 3: rarer still
<!-- bite: ffe6fe5f-0033-4a5b-914e-7109a009f04c -->

**What we know:** prevalence $0.1\%$ (1 in 1,000), sensitivity $95\%$, false-positive rate $2\%$ (specificity 98%). **What we want:** $P(D \mid +)$.

Count per 100,000 people. Diseased: $100{,}000 \times 0.1\% = 100$, of whom 95 test positive. Healthy: 99,900, of whom $2\%$ — 1,998 people — test positive anyway. Positives total $95 + 1{,}998 = 2{,}093$.

$$P(D \mid +) = \frac{95}{95 + 1998} = \frac{95}{2093} \approx 0.045$$

**Answer: about 4.5%.** A better test (95% sensitivity, only 2% false positives) still yields mostly false alarms when the condition is one-in-a-thousand rare. The prior is not a detail; at low prevalence it is the whole story.

## Seeing example 3
<!-- bite: 580b1e94-5efb-44ea-82ec-c4d39cec98e3 -->

The rarer-disease tree, per 100,000 people:

![A probability tree per 100000 people at prevalence 0 point 1 per cent: 100 diseased give 95 true positives, 99900 healthy give 1998 false positives, so a positive result is diseased only 95 times in 2093, about 4 point 5 per cent.](../images/lg-bayes-rare.svg)

## Worked example 4: a second independent test
<!-- bite: ab08600d-3078-4ebc-8498-c8d146bca4bf -->

**What we know:** back to worked example 2's test (sensitivity 99%, false-positive rate 5%), and a second test with the same rates, **independent of the first given disease status**. The patient tested positive once. **What we want:** $P(D \mid +,+)$.

Use the first posterior as the new prior, $P(D) = 1/6$, and apply Bayes' rule again:

$$P(D \mid +) = \frac{0.99 \times \frac{1}{6}}{0.99 \times \frac{1}{6} + 0.05 \times \frac{5}{6}} = \frac{99}{124} \approx 0.798$$

**Answer: about 80%.** Two independent positives are strong evidence — and the independence clause is load-bearing: rerun the same physical test twice and read it twice, and you have not gained 80% of anything.

## Seeing example 4
<!-- bite: 181d78cc-fc15-4f32-b7a9-fc61dfc6d583 -->

Prior, one positive, two positives, as bars:

![Posterior probability bars: the prior 1 per cent, one sixth after one positive test, and 99/124 after a second independent positive test, on a scale where each bar reaches its fraction of the full width.](../images/lg-bayes-bars.svg)

## Terms used in this lesson
<!-- bite: 08e85ded-64a7-4180-bebd-4bfee11b7135 -->

1. **Joint probability**: This is $P(A \wedge B)$, the fraction of cases where both propositions hold.
2. **Marginal probability**: This is $P(A)$, the fraction where $A$ holds regardless of everything else.
3. **Conditional probability**: This is $P(A \mid B)$, the fraction of $B$-cases where $A$ also holds.
4. **Prior**: This is a probability before new evidence, such as disease prevalence $P(D)$.
5. **Posterior**: This is a probability after evidence, such as $P(D \mid +)$ after a positive test.
6. **Sensitivity**: This is $P(+ \mid D)$, how often diseased cases test positive. The **false-positive rate** is $P(+ \mid \neg D)$.
7. **Conditional independence**: This is results being unrelated once the underlying state is fixed, licensing sequential updating.
8. **Base-rate fallacy**: This is mistaking a test's sensitivity for its posterior, by ignoring how rare the condition was to begin with.

## Common pitfalls and traps
<!-- bite: 8d330616-4c2e-4440-a7f8-b327a3f60dfd -->

- **Reading sensitivity as the answer.** “The test is 99% accurate” does not make a positive 99% likely to be real; worked example 2 puts it at 17%.
- **Swapping the conditional.** $P(\text{clouds} \mid \text{rain}) = 0.9$ says nothing like $P(\text{rain} \mid \text{clouds}) = 0.36$; denominators differ.
- **Dropping the prior.** Bayes' rule with only sensitivity and false-positive rate in it is not Bayes' rule.
- **Assuming independence for free.** Repeating one test, or two tests probing the same signal, does not license example 4's update.
- **Rounding mid-calculation.** Count whole cases (99 of 594) then divide once at the end; early rounding compounds.

## Check your understanding
<!-- bite: a40a062d-cae5-4d34-a7d6-933bb3b22d65 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d1be30d1" -->
   $P(D \mid +)$ is:

   - [ ] how often diseased cases test positive
   - [x] how often positive cases are diseased
   - [ ] how common the disease is
   - [ ] how often healthy cases test positive

   <details><summary>Answer</summary>

   The posterior: among positive results, the fraction that are truly diseased. The first option is the sensitivity.

   </details>

2. <!-- q: exact id="a91c44c8" answer="0.692308" sigfigs="2" accept="9/13" -->
   Prevalence is $0.2$, sensitivity $0.9$ and false-positive rate $0.1$. What is $P(D \mid +)$?

   <details><summary>Answer</summary>

   $0.18 / (0.18 + 0.08) = 9/13 \approx 0.69$. The prior here is large, so the posterior follows it up.

   </details>

3. <!-- q: gap id="a4fbf107" answers="B" -->
   $P(A \mid B)$ reads: the probability of $A$ given ___.

   <details><summary>Answer</summary>

   $B$: the pile is restricted to cases where $B$ holds, $P(A \wedge B) / P(B)$.

   </details>

4. <!-- q: mcq id="5d32d7b9" -->
   Updating with a second test by using the first posterior as the new prior assumes the tests are:

   - [x] independent given disease status
   - [ ] identical tests
   - [ ] both perfectly sensitive
   - [ ] tests with no false positives

   <details><summary>Answer</summary>

   Conditionally independent given disease status. Without that, the second result partly repeats the first and the update double-counts.

   </details>

5. <!-- q: open id="716c4d65" -->
   A test is 99% sensitive with a 5% false-positive rate, and a positive patient is told the result is “99% certain”. What went wrong?

   <details><summary>Answer</summary>

   Sensitivity was read as the posterior. At 1% prevalence, positives split 99 true to 495 false (per 10,000), so a positive is diseased only about 1 time in 6 — the base-rate fallacy.

   </details>

## Check your understanding: worked problems
<!-- bite: c4fbc95d-028a-476f-81b6-cb39375e369e -->

Each question carries its numbers. Work it out before opening the answer.

1. <!-- q: exact id="a91123eb" answer="0.155172" sigfigs="3" accept="9/58" -->
   Prevalence $2\%$, sensitivity $90\%$, false-positive rate $10\%$. What is $P(D \mid +)$?

   <details><summary>Answer</summary>

   $(0.9 \times 0.02) / (0.9 \times 0.02 + 0.1 \times 0.98) = 18/116 = 9/58 \approx 0.155$.

   </details>

2. <!-- q: exact id="c67e988b" answer="180" -->
   Among 5,000 people with prevalence $4\%$ and sensitivity $90\%$, how many true positives are expected?

   <details><summary>Answer</summary>

   180: diseased cases number $5000 \times 0.04 = 200$, and $90\%$ of them test positive.

   </details>

3. <!-- q: exact id="9cb36bf2" answer="0.36" accept="9/25|36%" -->
   Rain-and-clouds 180 days, dry-and-clouds 320 days. What is $P(\text{rain} \mid \text{clouds})$?

   <details><summary>Answer</summary>

   $180 / (180 + 320) = 180/500 = 0.36$. Only cloudy days form the denominator pile.

   </details>

4. <!-- q: mcq id="618e979f" -->
   With clouds on 500 of 1,000 days and rain on 200, of which 180 cloudy, which pair is correct?

   - [ ] $P(\text{rain} \mid \text{clouds}) = 0.9$ and $P(\text{clouds} \mid \text{rain}) = 0.36$
   - [x] $P(\text{rain} \mid \text{clouds}) = 0.36$ and $P(\text{clouds} \mid \text{rain}) = 0.9$
   - [ ] both are 0.18
   - [ ] both are 0.5

   <details><summary>Answer</summary>

   The second pair: 180 rainy-and-cloudy days divide by 500 cloudy days one way, and by 200 rainy days the other.

   </details>

5. <!-- q: sketch id="fba61df2" -->
   Draw the probability tree per 1,000 people for prevalence $2\%$, sensitivity $90\%$ and false-positive rate $10\%$, showing the four leaf counts.

   <details><summary>Answer</summary>

   ![Answer probability tree per 1000 people: 20 diseased give 18 true positives, 980 healthy give 98 false positives, so the posterior is 18 in 116, about 16 per cent.](../images/lg-bayes-sketch.svg)

   **What to check in your drawing**

   - Diseased branch totalled 20, splitting 18 positive and 2 negative.
   - Healthy branch totalled 980, splitting 98 positive and 882 negative.
   - Posterior read off the positive leaves: 18 of 116.

   </details>

## Practice — independent task
<!-- bite: bba66de8-7c97-4430-884d-f2c9dfdb9391 -->

On paper, with counts before decimals:

1. Choose prevalence, sensitivity and false-positive rate different from every example (make the disease uncommon but not vanishing).
2. Build the per-10,000 tree and compute $P(D \mid +)$ from the leaf counts.
3. Repeat with the prevalence multiplied by 10, everything else fixed, and say in one sentence what changed and why.

**Done when** both posteriors come from whole-case counts you can point to, the second is higher for the reason you state, and no step used sensitivity as if it were the posterior.

## Tradeoffs, limits and extensions
<!-- bite: ff824a03-55e3-484a-9220-855bfdb52c7f -->

Probability grades belief honestly, but the inputs are the weak point: priors must come from somewhere, sensitivities are estimated, and conditional independence — the assumption that makes sequential updating cheap — is routinely false for tests probing the same signal. A single-case probability also carries the frequency-versus-belief tension from the analogy bite: the arithmetic is exact either way, the meaning is interpretive. And Bayes' rule alone is not a reasoning system: §08's next lessons attach numbers to rules instead (certainty factors) and replace sharp predicates with graded membership (fuzzy sets), each trading this lesson's exactness for easier knowledge engineering.

## Before moving on
<!-- bite: 1dba294f-ad8a-468a-bfe5-92664635cd00 -->

You're done when you can read conditionals off a count table both directions, apply Bayes' rule through whole-case counting, spot the base-rate fallacy in a claim, and update twice only under a named independence assumption.

Recap: joint counts split into marginals and conditionals; Bayes' rule turns sensitivity, false-positive rate and prior into a posterior; at 1% prevalence a 99%-sensitive test still gives only 1/6 on a positive, and rarer conditions fare worse. Independent evidence updates sequentially — when it truly is independent.

**Next:** [[artificial-intelligence/08-reasoning-under-uncertainty/02-certainty-factors|Certainty Factors]] attaches belief numbers to rules instead, in the MYCIN style built for expert systems: combining evidence rule by rule.

## Related
<!-- bite: 697c2b19-7336-4923-af91-bb9cc17685f6 -->

- Previous: [[artificial-intelligence/07-planning/01-planning|Planning]] — the section before this one, acting under a known model.
- [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing Expert Systems]]: the all-or-nothing rules this lesson numbers.

## About this lesson
<!-- bite: 2d6cb7bc-f3f6-4bf9-8102-d82fd36200c4 -->

**Level:** intermediate. Lesson 1 of section 08 (reasoning under uncertainty). It covers degrees of belief, joint/marginal/conditional probability, Bayes' rule over whole-case counts, the base-rate fallacy, and conditional independence for sequential updating.

**Source:** planned from the SSG 311 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every posterior, count and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`.
