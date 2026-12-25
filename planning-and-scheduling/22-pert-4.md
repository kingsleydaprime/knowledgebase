---
id: 9fb5cd0d-41d2-4599-ac87-a15c0e0b1ab0
---

# PERT 4: PERT on Costs and Estimates With a Parameter

**PERT on costs uses the same three-point formulas with costs in place of times, giving each activity a mean cost and a variance, and the project a chance of staying under budget.**

## Before you start
<!-- bite: 531974f6-3a74-46e4-93a6-d32aa61000c8 -->

You should have read [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

After this lesson you will be able to:

1. find the mean and variance of a project's total cost from three cost estimates;
2. find the probability the cost falls between two values;
3. work PERT through when a, m and b are expressions in a parameter t.

## What PERT on costs is
<!-- bite: bd519d8c-aa43-4ffd-8b8a-70480f840169 -->

The wood might cost ₦80,000, most likely ₦100,000, or ₦150,000 in a shortage — what is the chance the whole fence stays under budget?

The fence builder is no surer of the cost than of the time. The wood might be N80,000 if prices hold, most likely N100,000, and N150,000 if there's a shortage. That's three estimates again, so the same formulas apply, with costs in place of times.

**Each activity's mean cost is a weighted average of its three cost estimates, and its variance is the square of a sixth of the range.**

$$\bar{C} = \frac{C_o + 4C_m + C_p}{6}, \qquad V = \left(\frac{C_p - C_o}{6}\right)^2$$

Here $C_o$ is the optimistic (lowest) cost, $C_m$ the most likely and $C_p$ the pessimistic (highest).

## Seeing a total-cost curve
<!-- bite: 0eec70d7-e527-44de-821e-ed122b731a5c -->

![A normal curve for total cost centred on 71.5 thousand naira with the chance between 70 and 80 shaded, about 0.59](images/ps-cost-normal.svg)

Work the numbers in worked example 2 first, then compare: the picture is that example's total-cost curve, with its mean and the shaded range marked. Every cost probability in this lesson is an area under a curve shaped like this.

## Think of it like this
<!-- bite: 494a36df-7e24-4586-96b4-ecc006a580a4 -->

Think of budgeting a party. The food might cost a little if the market is kind, most likely a round figure in between, and a painful amount if prices jump that week. Nobody budgets with one number if they can help it — they hold the likely total plus an allowance for the bad case, and they ask "what is the chance we stay under what we have?"

Cost PERT does that for a whole project: three cost estimates per activity, one weighted mean and spread per activity, then every activity added into a total cost with its own mean and spread.

**Where the analogy stops working.** Party prices jump together — if tomatoes rise, peppers usually rise too — so real costs can move in lockstep. PERT's addition treats activity costs as varying independently, and that assumption is worth stating, not hiding.

## Terms used in PERT on costs
<!-- bite: e35bd503-d9ba-4e45-be46-16356e8596de -->

1. **Mean cost ($\bar{C}$)**: This is an activity's weighted average cost estimate, $(C_o + 4C_m + C_p)/6$, in the same money units as the three estimates.
2. **Cost variance ($V$)**: This is $((C_p - C_o)/6)^2$, the square of one sixth of the cost range. A certain cost has variance $0$.
3. **Total cost distribution**: This is the curve of the project's total cost, with mean the sum of *all* activity means and variance the sum of *all* activity variances.
4. **Parameter ($t$)**: This is a letter standing for an unknown number when an exam writes the three estimates as expressions, such as $a = t^2 - t$.

## PERT on costs on one page
<!-- bite: b1f4b6e2-24a8-4909-b743-def57f88a1a4 -->

1. **Every activity:** mean cost $= \frac{a + 4m + b}{6}$ and variance $= \left(\frac{b - a}{6}\right)^2$.
2. **Add everything.** Cost has no critical path: every activity costs money, critical or not. So the total mean is the sum of **all** the mean costs, and the total variance the sum of **all** the variances. Then $\sigma = \sqrt{\text{total variance}}$.
3. **Z** $= \frac{\text{cost} - \text{mean}}{\sigma}$. Read the table.
4. **A range:** P(between) $=$ P(below the top) $-$ P(below the bottom).
5. **Estimates written in t** (such as $a = t^2 - t$): the same formulas, then simplify the algebra.

**Traps:** stopping at the critical path, the habit from time. Adding standard deviations instead of variances.

## Worked example 1: the 2023/24 cost question, all five activities
<!-- bite: e66e3a29-03a6-4a98-bd7c-83fb48c61524 -->

**Formula.** Per activity, $\bar{C} = (C_o + 4C_m + C_p)/6$ and $V = ((C_p - C_o)/6)^2$. Totals sum *all* activities: $\bar{C}_{\text{total}} = \sum \bar{C}$, $V_{\text{total}} = \sum V$, $\sigma = \sqrt{V_{\text{total}}}$.

**Knowns:** five activities' cost estimates in thousands of naira, in the table below.

**Want:** each mean and variance, the total mean and standard deviation, and the chance the total lands between $450$ and $500$ $=$ ?

## The worked example (2023/24 Question 5b)
<!-- bite: 863dbb10-6ba7-49be-822c-5050932fef44 -->

Costs in naira:

| Activity | $C_o$ | $C_m$ | $C_p$ | Mean cost | Variance |
| --- | --- | --- | --- | --- | --- |
| A | 80 | 100 | 150 | 105.00 | 136.11 |
| B | 40 | 50 | 75 | 52.50 | 34.03 |
| C | 200 | 200 | 200 | 200.00 | 0 |
| D | 50 | 60 | 60 | 58.33 | 2.78 |
| E | 30 | 40 | 60 | 41.67 | 25.00 |
| **Total** | | | | **457.50** | **197.92** |

Check A: mean = (80 + 400 + 150) / 6 = 105; variance = (70/6)² = 136.11. C is certain: all three estimates agree, so its variance is 0.

The standard deviation of the total is √197.92 = **14.07**.

## The probability the cost lands in a range
<!-- bite: b1df0eb0-a2b6-4657-a38f-5de0c7e291b1 -->

The question asks for the chance the total cost is between N450 and N500. Find Z at each end and subtract.

1. Z₁ = (450 − 457.5) / 14.07 = −0.53, so P(cost below 450) = 0.297.
2. Z₂ = (500 − 457.5) / 14.07 = 3.02, so P(cost below 500) = 0.999.
3. P(between) = 0.999 − 0.297 = **0.70**, about 70%.

A range always works like this: the chance below the top, minus the chance below the bottom.

## Worked example 2: a fresh cost range, between 70 and 80
<!-- bite: 1b5d1008-f914-4aa1-890a-c49b2f616b62 -->

**Formula.** The same cost formulas, with every activity added, then two $Z$ values and a subtraction for the range.

**Knowns:** three activities in thousands of naira — A ($C_o{=}10$, $C_m{=}12$, $C_p{=}14$), B ($20, 25, 45$) and C ($30, 30, 42$).

**Want:** the total mean, total standard deviation, and the chance the total cost lies between $70$ and $80$ $=$ ?

## Worked example 2 continued: adding all three, then the range
<!-- bite: aaabf580-f538-4a6c-8322-dc0967d54fc4 -->

| Activity | Mean cost | Variance |
|---|---|---|
| A | $(10 + 48 + 14)/6 = 12$ | $((14 - 10)/6)^2 = 0.444$ |
| B | $(20 + 100 + 45)/6 = 27.5$ | $((45 - 20)/6)^2 = 17.361$ |
| C | $(30 + 120 + 42)/6 = 32$ | $((42 - 30)/6)^2 = 4$ |
| **Total** | $\mathbf{71.5}$ | $\mathbf{21.805}$ |

$\sigma = \sqrt{21.805} = 4.67$ thousand naira. Below $70$: $Z = (70 - 71.5)/4.67 = -0.32$, $\Phi \approx 0.374$. Below $80$: $Z = (80 - 71.5)/4.67 = 1.82$, $\Phi \approx 0.966$. Between: $0.966 - 0.374 = \mathbf{0.59}$, about $59\%$.

## Seeing worked example 2 continued
<!-- bite: c402279e-4906-44b8-b943-01ef2d044a94 -->

![A normal curve for total cost centred on 71.5 thousand naira with the chance between 70 and 80 shaded, about 0.59](images/ps-cost-normal.svg)

Like the fence in the first section, activity B's wide bad case dominates the variance: $17.361$ of the $21.805$ total. The narrow activities barely move the risk.

## Worked example 3: estimates written as a parameter
<!-- bite: 6513be3a-10b8-458f-99f6-9add98134a1a -->

**Formula.** The ordinary $t_e$ and $\sigma$ formulas, with expressions in $t$ substituted and then simplified. Nothing else changes.

**Knowns:** $a = t^2 - t$, $m = t$, $b = t^2 + t$, and the exam's target $T = t^2 + 2t$, in the next section.

**Want:** $t_e$ and $\sigma$ as expressions in $t$, then the probability of finishing by $T$ $=$ ?

## Estimates written as a parameter
<!-- bite: 368e83fc-e7cd-4115-945c-8a84de724647 -->

The 2024/25 paper (Question 2d) writes the three estimates as expressions in t:

a = t² − t, m = t, b = t² + t

Nothing new: put them into the same formulas and simplify.

1. **Expected time**: $T_e = \dfrac{a + 4m + b}{6} = \dfrac{(t^2 - t) + 4t + (t^2 + t)}{6} = \dfrac{2t^2 + 4t}{6} = \mathbf{\dfrac{t^2 + 2t}{3}}$.
2. **Standard deviation**: σ = (b − a) / 6 = (2t) / 6 = **t / 3**. So the variance is t² / 9, which is the 2020/21 version of the question.

## The parameter version: the probability
<!-- bite: e6f6abae-7485-4641-bde3-1a603f861cf8 -->

The question then asks for the chance of finishing by T = t² + 2t. Find Z:

$Z = \dfrac{T - T_e}{\sigma} = \dfrac{(t^2 + 2t) - (t^2 + 2t)/3}{t/3} = \dfrac{\frac{2}{3}(t^2 + 2t)}{t/3} = \dfrac{2(t^2 + 2t)}{t} = \mathbf{2(t + 2)}$

So the probability is **Φ(2(t + 2))**. For example, with t = 1 that is Φ(6), which is practically 1.

Don't let the algebra frighten you. Every step is the ordinary PERT formula; only the numbers are letters.

## Worked example 4: a parameter checked with a number
<!-- bite: 79b3899c-75ba-4ef0-82e7-73d21b27157d -->

**The rule in words.** Simplify with letters first, then substitute a convenient value of the parameter as a check that the algebra behaves.

**Knowns:** $a = 2t$, $m = 3t$, $b = 8t$. Take $t = 3$, giving $a = 6$, $m = 9$, $b = 24$. The target finish is $T = 14$ days at that value.

**Want:** $t_e$ and $\sigma$ as expressions, their values at $t = 3$, and the chance of finishing by $T$ $=$ ?

| Quantity | In $t$ | At $t = 3$ |
|---|---|---|
| $t_e = (2t + 12t + 8t)/6$ | $\dfrac{11t}{3}$ | $\mathbf{11}$ days |
| $\sigma = (8t - 2t)/6$ | $t$ | $\mathbf{3}$ days |
| $Z = (T - t_e)/\sigma$ with $T = 14$ | $(14 - 11)/3 = 1$ | $\Phi(1) = \mathbf{0.8413}$ |

Meaning: even with letters in the estimates, one part in six of the range is still the standard deviation — here exactly $t$, so $3$ at $t = 3$. The $Z$ comes out a clean $1$ because the target was set one standard deviation above the expected time.

## Common pitfalls
<!-- bite: 5a366275-d59d-4410-84e2-bf01793df548 -->

1. **Adding only critical activities for cost.** Every activity costs money, so add them all.
2. **Taking a range as one Z.** Find both ends and subtract.
3. **Losing a sign in the algebra.** Write a + 4m + b out in full before collecting terms.
4. **Mixing thousands and naira mid-sum.** Worked example 1 prices in thousands throughout; converting one activity to full naira halfway inflates its mean a thousandfold.
5. **Dropping a certain activity from the total.** Variance $0$ removes its *risk*, never its mean cost — activity C in worked example 1 still adds its full $200$ to the total.
6. **Forcing the parameter to be positive without checking.** Expressions like $a = t^2 - t$ need $t$ values that keep $a \le m \le b$; a negative $t$ can silently break the ordering the formulas assume.

That completes PERT's calculations. The next lesson steps back and compares PERT with CPM, and names what both of them assume.

## Limits: money ranges share time PERT's assumptions
<!-- bite: 8792f8a5-1ab3-4366-9b15-be2d7dd70d4e -->

- **Costs are added as if independent.** One market shock can raise every activity's cost together, widening the true total spread beyond $\sqrt{\sum V}$.
- **The total curve is a normal approximation.** It fits best when many activities contribute; one dominant activity (like B in worked example 2) keeps its own skew in the total.
- **A parameter answer is only as sane as its domain.** Simplified expressions such as $\Phi(2(t + 2))$ assume the parameter values that keep the estimates ordered; outside that domain the algebra still runs, but the PERT meaning does not.

## Check your understanding
<!-- bite: 72b6cbac-8c18-46f3-8d6e-4e46080a90b5 -->

Try each one before you open the answer.

1. <!-- q: exact id="2f8a6c03" answer="17" -->
   An activity's cost estimates are optimistic N10,000, most likely N16,000 and pessimistic N28,000. What is its mean cost, in thousands of naira?

   <details><summary>Answer</summary>

   17: (10 + 64 + 28) / 6 = 102 / 6.

   </details>

2. <!-- q: exact id="d5e1b947" answer="9" -->
   An activity's cost estimates are optimistic N10,000, most likely N16,000 and pessimistic N28,000. What is its cost variance, in thousands of naira squared?

   <details><summary>Answer</summary>

   9: ((28 − 10) / 6)² = 3² = 9.

   </details>

3. <!-- q: mcq id="7c30a4f8" -->
   A project has five activities, three on the critical path. To find the variance of the total cost, which do you add?

   - [ ] The three critical activities' variances
   - [x] All five activities' variances
   - [ ] The five standard deviations
   - [ ] Only the largest variance

   <details><summary>Answer</summary>

   All five variances: every activity costs money, critical or not.

   </details>

4. <!-- q: exact id="b91e2d56" answer="0.6826" sigfigs="2" -->
   A project's total cost has mean N500k and standard deviation N20k. What is the probability it costs between N480k and N520k? (Φ(1) = 0.8413.)

   <details><summary>Answer</summary>

   0.6826. Z = −1 and +1, so P = 0.8413 − (1 − 0.8413) = 0.6826.

   </details>

5. <!-- q: gap id="e48c7f1a" answers="7t/3;2t/3" -->
   An activity's estimates are a = t, m = 2t, b = 5t. Its expected time is ___ and its standard deviation is ___.

   <details><summary>Answer</summary>

   $7t/3$ and $2t/3$. $T_e = (t + 8t + 5t)/6 = 14t/6 = 7t/3$; $\sigma = (5t - t)/6 = 4t/6 = 2t/3$.

   </details>

## Check your understanding: worked problems
<!-- bite: 8f8f1cc8-e0f5-42ff-ad8c-304b935520eb -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="d56203ed" answer="10.1667" sigfigs="3" -->
   An activity's cost estimates, in thousands of naira, are optimistic 5, most likely 9 and pessimistic 20. What is its mean cost, in thousands of naira?

   <details><summary>Answer</summary>

   **10.167** thousand naira: $\bar{C} = (5 + 4 \times 9 + 20)/6 = 61/6 \approx 10.167$.

   </details>

2. <!-- q: exact id="3095a9c4" answer="0.6826" sigfigs="3" -->
   A project's total cost has mean 200 thousand naira and standard deviation 25 thousand naira. Given Φ(1) = 0.8413, what is the probability the total cost lies between 175 and 225 thousand naira?

   <details><summary>Answer</summary>

   **0.6826**. Both ends are one standard deviation from the mean ($Z = -1$ and $Z = +1$), so $P = 0.8413 - (1 - 0.8413) = 0.6826$.

   </details>

## Before moving on
<!-- bite: d6af593b-7d99-42ca-85ee-5ca70a6ba723 -->

You can run PERT on costs and on estimates written in a parameter. **Next:** [[planning-and-scheduling/23-cpm-and-pert-compared|23 — CPM and PERT Compared]].

## Related
<!-- bite: e9c72155-5d07-4452-9478-d7daf5ee519f -->

- Previous: [[planning-and-scheduling/21-pert-3|21 — PERT 3]] — probabilities over paths, before probabilities over cost ranges here.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[engineering-economics/index|Engineering Economics]]: estimating and judging project costs.

## About this lesson
<!-- bite: 23615e21-c9c0-4e60-ac0b-54509873e5be -->

**Level:** Intermediate. **Covers:** cost PERT, the probability of a cost range, and PERT with estimates in a parameter, through the 2023/24 cost question, a fresh cost range, and a parameter case checked at $t = 3$.

**Where it sits:** in part 5 (PERT). Part 4 of 4 on PERT.

**Source:** the author's own SSG 513 study notes, sections 5 and 9.3 (2023/24 Question 5b, 2024/25 Question 2d). The numbers are checked in `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, a Seeing bite beside the cost formulas with a total-cost curve, the 2023/24 question labelled as worked example 1, a fresh asserted cost-range example, the parameter version labelled as worked example 3 with a numeric check as example 4, pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
