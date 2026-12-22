---
id: 5f5458be-f4f7-40d6-af19-b2b84b915652
---

# Payoff Tables by Hand

**A payoff table lists the gain from each action under each state of nature, so an action can be chosen by expected value, by its risk, or by a decision criterion when the probabilities are unknown.**

## Before you start
<!-- bite: 4097afd7-8360-40aa-b47c-a4736a6b9f9d -->

You should have read [[operations-research/14-decision-analysis-and-game-theory|Decision Analysis and Game Theory]] and worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]] (expectation and variance).

After this lesson you will be able to:

1. set up a payoff table from a word problem;
2. choose the action with the highest expected monetary value (EMV);
3. measure each action's risk by the variance or standard deviation of its payoff;
4. compute the expected value of perfect information (EVPI);
5. apply the maximax, maximin, minimax-regret, Laplace and Hurwicz criteria.

## What a payoff table is
<!-- bite: ac26e4d4-f084-4c25-a407-e560b7b42b03 -->

[[operations-research/14-decision-analysis-and-game-theory|Decision Analysis and Game Theory]] built decision trees and valued information. When there is one decision and one uncertain state, is there a simpler tool?

Rows are the **actions** you can choose; columns are the **states of nature** you cannot control; each cell is the payoff. With state probabilities $p_j$:

- $\text{EMV}(a) = \sum_j p_j\,x_{aj}$; under risk, choose the largest.
- $\operatorname{Var}(a) = \sum_j p_j(x_{aj} - \text{EMV}(a))^2$ measures how much the result can swing.
- With perfect information you would always pick the best action for the actual state: $\text{EV with PI} = \sum_j p_j\max_a x_{aj}$, and $\text{EVPI} = \text{EV with PI} - \max_a \text{EMV}(a)$, the most a perfect forecast is worth.

## Think of it like this
<!-- bite: 1f884ab4-5f20-41f0-86a7-243fb9e2882d -->

Think of a farmer choosing between maize, cassava and yam before the rains. The payoff table has one row per crop and one column per kind of season: dry, normal, wet. If the weather service gives the chances, the farmer weights each row by them and takes the best average. If not, a cautious farmer picks the crop whose worst season is least bad, and a bold one picks the best best case.

Where it stops matching: a farmer can plant a mix of crops, but a payoff table assumes you choose exactly one action.

## The bridge bidding problem
<!-- bite: 56abeba1-88d4-4897-acd2-98fd23039197 -->

In duplicate bridge your partner has bid two spades and you must bid 2, 3 or 4 spades. The hand makes exactly two spades with probability 0.2, three with 0.4 and four with 0.4. Not vulnerable, the scores are:

| Bid | Only 2 make (0.2) | 3 make (0.4) | 4 make (0.4) |
| :--- | :--- | :--- | :--- |
| 2 spades | 110 | 140 | 170 |
| 3 spades | −50 | 140 | 170 |
| 4 spades | −100 | −50 | 420 |

## Worked example 1: bidding when not vulnerable
<!-- bite: 049cf254-9ea5-4da5-9eac-a81e49628736 -->

**Formula.** $\text{EMV}(a) = \sum p_jx_{aj}$.

**What we know:** the not-vulnerable table above. **What we want:** the best bid by EMV.

**Put in the values.**

- Bid 2: $0.2(110) + 0.4(140) + 0.4(170) = \mathbf{146}$.
- Bid 3: $0.2(-50) + 56 + 68 = \mathbf{114}$.
- Bid 4: $0.2(-100) + 0.4(-50) + 0.4(420) = \mathbf{128}$.
- **Bid 2 spades.**

## Worked example 2: bidding when vulnerable
<!-- bite: 68080890-a4e9-47d9-9658-67e66bc5054d -->

**Formula.** As above.

**What we know:** vulnerable, the penalties and the game bonus are bigger: bid 3 scores −100 if only two make; bid 4 scores −200, −100 and 620. Bid 2 is unchanged. **What we want:** the best bid.

**Put in the values.**

- Bid 2: $\mathbf{146}$. Bid 3: $0.2(-100) + 56 + 68 = \mathbf{104}$. Bid 4: $0.2(-200) + 0.4(-100) + 0.4(620) = \mathbf{168}$.
- **Bid 4 spades.** The larger game bonus outweighs the larger penalties.

## Seeing worked examples 1 and 2
<!-- bite: 62e7e4b2-c18c-40ed-965c-112537ae5c9c -->

![The two payoff tables, not vulnerable and vulnerable, with an EMV column. Not vulnerable, bid 2 is best at 146; vulnerable, bid 4 is best at 168.](images/geg413-payoff-bridge.svg)

## Worked example 3: the risk in each bid
<!-- bite: cf8cdec4-a576-4b44-b6f1-d7c60532ce30 -->

**Formula.** $\operatorname{SD}(a) = \sqrt{\sum p_j(x_{aj} - \text{EMV})^2}$.

**What we know:** the vulnerable table. **What we want:** the variation in score for bid 2 and for bid 4.

**Put in the values.**

- Bid 2: $E(X^2) = 0.2(12\,100) + 0.4(19\,600) + 0.4(28\,900) = 21\,820$; variance $21\,820 - 146^2 = 504$; SD $= \mathbf{22.4}$.
- Bid 4: $E(X^2) = 0.2(40\,000) + 0.4(10\,000) + 0.4(384\,400) = 165\,760$; variance $165\,760 - 168^2 = 137\,536$; SD $= \mathbf{370.9}$.
- Bid 4 gains 22 points on average but is sixteen times more variable, with a 60% chance of a negative score. EMV suits a player who bids many hands; a player who must avoid a bad result on this one hand may prefer bid 2.

## Seeing worked example 3
<!-- bite: 5caabdef-12bb-4192-9cb8-1a77b4c243c9 -->

![Score distributions when vulnerable. Bid 2: three bars close together at 110, 140, 170 with mean 146. Bid 4: bars at −200, −100 and 620 with mean 168, far more spread out.](images/geg413-payoff-spread.svg)

## Worked example 4: is any bet better?
<!-- bite: 0671a96c-8e78-43dc-9469-098e6b21e011 -->

**Formula.** $E = \sum(\text{win})\,P(\text{win})$.

**What we know:** two dice are thrown. A ₦1 bet on "under 7" or "over 7" wins ₦1 (even money); a ₦1 bet on "exactly 7" wins ₦4. **What we want:** each bet's distribution and expected result.

**Put in the values.**

- Totals under 7: 15 of 36 outcomes; over 7: 15; exactly 7: 6.
- Under 7: win ₦1 with $\tfrac{15}{36}$, lose ₦1 with $\tfrac{21}{36}$: $E = -\tfrac{6}{36} = \mathbf{-₦\tfrac16}$. Over 7: the same.
- Exactly 7: win ₦4 with $\tfrac{6}{36}$, lose ₦1 with $\tfrac{30}{36}$: $E = \tfrac{24 - 30}{36} = \mathbf{-₦\tfrac16}$.
- In the long run every bet loses about 17 kobo per naira staked; only the spread differs.

## Seeing worked example 4
<!-- bite: a36d8e06-85da-4703-8cc5-caf1cb8d7249 -->

![Three small bar charts of the win from a ₦1 bet: under 7 and over 7 each lose with 21/36 and win ₦1 with 15/36; exactly 7 loses with 30/36 and wins ₦4 with 6/36. All three have expected value −₦1/6.](images/geg413-payoff-dice.svg)

## When the probabilities are unknown
<!-- bite: 41d7f687-62e4-4e85-a989-cce71a193338 -->

Under **uncertainty** (no probabilities), use a criterion:

- **Maximax** (optimist): the action with the best best case.
- **Maximin** (pessimist): the action with the best worst case.
- **Minimax regret**: regret $=$ (best payoff in that column) $-$ (your payoff); choose the action whose largest regret is smallest.
- **Laplace**: treat the states as equally likely and take the largest average.
- **Hurwicz**: with optimism $\alpha$, score $\alpha(\text{best}) + (1 - \alpha)(\text{worst})$.

## Worked example 5: the criteria and EVPI
<!-- bite: 557195c5-8bfc-419d-8c08-35aa645ee221 -->

**Formula.** As above; $\text{EVPI} = \sum p_j\max_a x_{aj} - \max \text{EMV}$.

**What we know:** the not-vulnerable table. **What we want:** the choice under each criterion, and the EVPI.

**Put in the values.**

- Maximax: best cases 170, 170, 420 → **bid 4**. Maximin: worst cases 110, −50, −100 → **bid 2**.
- Column bests 110, 140, 420. Largest regrets: bid 2 $\max(0, 0, 250) = 250$; bid 3 $\max(160, 0, 250) = 250$; bid 4 $\max(210, 190, 0) = 210$ → **bid 4**.
- Laplace: averages 140, 86.7, 90 → **bid 2**.
- EV with perfect information $= 0.2(110) + 0.4(140) + 0.4(420) = 246$, so $\text{EVPI} = 246 - 146 = \mathbf{100}$ points. (Vulnerable: $326 - 168 = 158$.)

## Your turn: Hurwicz
<!-- bite: 55a0fcf7-3559-4e56-b057-2f4b94c8bd47 -->

Apply the Hurwicz criterion with $\alpha = 0.6$ to the not-vulnerable table.

<details><summary>Check</summary>

Bid 2: $0.6(170) + 0.4(110) = 146$. Bid 3: $0.6(170) + 0.4(-50) = 82$. Bid 4: $0.6(420) + 0.4(-100) = 212$. Choose bid 4.

</details>

## Common pitfalls
<!-- bite: 0c3e8307-98aa-4b77-9f4a-fa7f64d54ac8 -->

1. **Mixing up rows and columns**: actions are yours; states are not.
2. **Computing regret along a row.** Regret compares payoffs within a column (a state).
3. **Choosing by EMV and ignoring risk** when the decision is made only once.
4. **Probabilities that do not add to 1** across the states.

## Check your understanding
<!-- bite: 09e27432-6557-4241-bd61-b6bffb2dba20 -->

Try each one before you open the answer.

1. <!-- q: exact id="11d4d2ab-c87b-43f8-b393-6d409bc734c0" answer="168" sigfigs="3" -->
   What is the EMV of bidding 4 spades when vulnerable?

   <details><summary>Answer</summary>

   $0.2(-200) + 0.4(-100) + 0.4(620) = -40 - 40 + 248 = 168$.

   </details>

2. <!-- q: mcq id="89ac5beb-e6d8-4c3d-96ef-02a2bcb969bd" -->
   Which criterion picks the action with the best worst case?

   - [ ] maximax
   - [x] maximin
   - [ ] minimax regret
   - [ ] Laplace

   <details><summary>Answer</summary>

   Maximin maximises the minimum payoff.

   </details>

3. <!-- q: exact id="698fcae0-9e03-4a6c-851c-52d80a141314" answer="100" sigfigs="3" -->
   What is the EVPI for the not-vulnerable table?

   <details><summary>Answer</summary>

   $246 - 146 = 100$.

   </details>

4. <!-- q: open id="88cdd2e4-b3a4-43b4-8f1a-c5c98401c221" -->
   Why might a player prefer bid 2 when vulnerable even though bid 4 has the higher EMV?

   <details><summary>Answer</summary>

   Bid 4's score has SD 371 against 22 for bid 2, and is negative 60% of the time. A risk-averse player, or one who needs a safe result on this hand, can rationally give up 22 points of expected score for much less risk.

   </details>

## Before moving on
<!-- bite: af59d36b-8e36-406d-8d72-3cee937b0cc3 -->

You can build payoff tables and decide under risk and under uncertainty. **Next:** [[operations-research/16-the-analytic-hierarchy-process|The Analytic Hierarchy Process]], ranking options by pairwise comparison.

## Related
<!-- bite: 736dc43d-b895-4bf2-867a-3e131171b5cd -->

- [[operations-research/14-decision-analysis-and-game-theory|Decision Analysis and Game Theory]]: decision trees, imperfect information and utility
- [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]]: decisions with error costs
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the payoff-table questions from the past papers

## About this lesson
<!-- bite: 1af81897-d897-4c52-a341-cd78d60d6ba2 -->

**Level:** Intermediate. **Covers:** payoff tables, EMV, variance of payoff, EVPI, and the maximax, maximin, minimax-regret, Laplace and Hurwicz criteria. **Sources:** the GEG 413 lecture notes on decision theory and the course's past papers.
