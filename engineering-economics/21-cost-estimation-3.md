---
id: bfac501b-cf97-4c86-87dd-a576a0d0324b
---

# Cost Estimation 3: The Learning Curve, Errors and Best Practices

**The learning curve, also called the experience curve, describes how the cost per unit falls as production experience grows.**

## Before you start
<!-- bite: d2a8cada-8024-4ab5-8417-b879213982b6 -->

You should know parametric estimation, C = aX^b, from [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

After this lesson you will be able to:

1. explain the learning curve and what an 80% learning curve means, and work out the cost of a later unit;
2. give the managerial implications of the learning curve;
3. list the causes of error in cost estimation, including scope creep, and the best practices that reduce them.

## What the learning curve is
<!-- bite: bdd26dd8-c25a-4d6b-a66b-3a93f8535688 -->

Why does the 100th identical unit take much less labour than the 1st? Think of the first time you tied a tie, or cooked egusi soup on your own. Slow, many mistakes. By the tenth time you're fast. Factories are the same: workers learn the job, find shortcuts and make fewer errors, so each unit takes less time than the one before.

The learning curve has the same shape as the parametric equation from [[engineering-economics/20-cost-estimation-2|lesson 20]], but now the power is negative, so cost falls as output rises:

$$Y = aX^{b} \quad (b < 0)$$

Y is the cost per unit, X is the cumulative output, and a is the cost of the first unit.

## Seeing the learning curve formula
<!-- bite: 9c02f903-b4c3-4c63-b2fe-0500da97c49b -->

![Learning curve on a fresh 90 percent rate with first unit 250 hours: hours per unit fall along Y equals 250 X to the power minus 0.152, reaching about 165 hours at unit 16, each doubling of output cutting hours to 90 percent](images/ee-lonely21-curve.svg)

The formula above drawn: $Y = aX^{b}$ with $b < 0$ falls steeply at first, then flattens — practice pays most on the earliest units.

## Think of it like this
<!-- bite: bf42879b-5994-4496-a341-703f4d1b7034 -->

Learning to ride a bicycle: the first wobbly circuit of the yard takes concentration, corrections, a fall or two. By the tenth circuit you are barely thinking. Factories repeat the same trick at production scale — early units are slow and error-prone, later units roll off faster, because the crew has practised the identical job thousands of times.

**Where the analogy stops working.** A bicycle circuit's improvement slows and levels off at comfortable speed; so does a learning curve, flattening after many units. And the curve assumes the *same* job repeated by a stable crew — redesign the bicycle mid-practice and the learning resets.

## Terms used in the learning curve
<!-- bite: 1f46a3f9-137b-4090-bc62-b9c47f20ad90 -->

1. **Learning curve**: This is also called the experience curve. It describes cost per unit falling as cumulative output grows: $Y = aX^{b}$ with $b < 0$, where $Y$ is cost per unit, $X$ cumulative output and $a$ the first unit's cost.
2. **Learning rate**: This is the percentage unit cost falls to at each doubling of cumulative output — $80\%$ means each doubling costs $80\%$ of the previous unit's cost. The exponent is $b = \frac{\log(\text{rate})}{\log 2}$.
3. **Scope creep**: This is a project quietly growing beyond what was planned and costed — small additions, none estimated, together blowing the budget.
4. **Contingency allowance**: This is an extra amount added to an estimate for unnamed things going wrong.

## The 80% learning curve
<!-- bite: f4fc9423-233d-46cd-a000-40907ec12c32 -->

If labour hours fall 20% each time output doubles, an **80% learning curve** applies. Each time cumulative output doubles, the cost of the next unit is 80% of what it was.

**Worked example 1: hours at each doubling, and at any unit.** **Formula.** At doublings, hours multiply by $0.80$ each time; at any unit $X$, $Y = aX^{b}$ with $b = \frac{\log 0.8}{\log 2}$.

**Knowns:** first unit $a = 100$ hours, learning rate $80\%$. **Want:** hours at units $2$, $4$, $8$ $=?$ and at unit $10$ $=?$

## Worked example 1 continued: hours at each doubling
<!-- bite: 55301dda-ac16-43dc-92c5-d308764e79a0 -->

| Unit | Hours |
| --- | --- |
| 1 | 100 |
| 2 | 80 |
| 4 | 64 |
| 8 | 51.2 |

The exponent is $b = \frac{\log 0.8}{\log 2} = -0.322$, so you can find any unit, not just doubles: unit 10 takes $100 \times 10^{-0.322} \approx \mathbf{47.7}$ hours. This worked table was added for this lesson.

## Seeing worked example 1
<!-- bite: 7d0c7d39-c56a-4f31-8f53-1170e872f28d -->

![Learning curve on an 80 percent rate with first unit 100 hours: hours per unit fall to 80 at unit 2, 64 at unit 4 and 51.2 at unit 8, following Y equals 100 X to the power minus 0.322, flattening as cumulative output grows](images/ee-21-curve.svg)

It is used in manufacturing, defence projects and aircraft production.

## Worked example 2: an 85% curve, by doublings and by exponent
<!-- bite: 4ba9e66b-3f21-4bfe-91ab-fc30c8efdc6f -->

**Formula.** Doublings: multiply by the learning rate each doubling. Any unit: $Y = aX^{b}$, $b = \frac{\log(\text{rate})}{\log 2}$.

**Knowns:** first unit $a = 400$ hours, learning rate $85\%$. **Want:** hours at units $2$, $4$, $8$, $16$ $=?$ and at unit $10$ $=?$

## Worked example 2 continued: doublings and the exponent
<!-- bite: b6fc8022-330d-4459-aa63-8a7b15bff05f -->

**Put in the values:** unit 2: $400 \times 0.85 = 340$; unit 4: $340 \times 0.85 = 289$; unit 8: $289 \times 0.85 = 245.65$; unit 16: $245.65 \times 0.85 = \mathbf{208.80}$ hours. By exponent, $b = \frac{\log 0.85}{\log 2} = -0.2345$, so unit 10: $400 \times 10^{-0.2345} = \mathbf{233.13}$ hours — between the unit-8 and unit-16 doublings, exactly where the curve in worked example 1 would put it.

![An 85 percent learning curve with first unit 400 hours: hours fall to 340 at unit 2, 289 at unit 4, 245.65 at unit 8 and 208.80 at unit 16, each doubling of cumulative output cutting hours to 85 percent of what they were](images/ee-21-doubles85.svg)

## Learning curve: managerial implications (general knowledge)
<!-- bite: 0946b832-5830-4c0d-96b1-d821ef834ec6 -->

A question on the learning curve usually also asks what it means for managers:

- **Cost estimating and budgeting:** do not use the cost of the first unit for the whole job. Estimate later units using the curve.
- **Pricing and bidding:** a firm that is further down the curve can bid lower and still earn a profit. Some firms price low early to win volume and move down the curve faster.
- **Labour planning and scheduling:** hours needed per unit fall, so fewer workers or less time are needed as production continues.
- **Competitive strategy:** a larger market share means more cumulative output, so lower unit cost, which is a barrier to new competitors.

## More implications, and the limits
<!-- bite: 5a8d1dc2-d1fb-4428-a4d8-b3c3acdaf06a -->

- **Make or buy and capacity:** the saving from repetition helps decide whether to produce in-house.
- **Training and motivation:** training, good supervision and stable crews speed up learning.
- **Limits:** the curve flattens after many units; it assumes the same product, stable workers and no major change in process; and the learning rate (80%, 90%) is an estimate.

## Causes of error in cost estimation
<!-- bite: 1b3fd44b-27c3-41eb-8bc7-0e7914aacde7 -->

Even with good techniques, estimates go wrong. The five usual causes:

1. Ignoring inflation.
2. Over-optimism bias.
3. Poor data quality.
4. **Scope creep:** the project quietly grows beyond what was planned and costed.
5. Technological uncertainty.

Scope creep is worth a picture. A client asks for a 3-bedroom bungalow. Halfway through: "add a boys' quarters". Then "make the kitchen bigger", then "a small borehole sef". Each request is small, but none was in the estimate, and together they blow the budget.

## Worked example 3: scope creep, priced
<!-- bite: e8f05737-85b6-44af-9aaa-d2ccc3160f04 -->

**Formula.** Final cost $=$ estimated base $+$ every addition, costed or not; overrun $\% = \frac{\text{additions}}{\text{base}} \times 100$.

**Knowns:** a bungalow estimated at ₦85M. Mid-build the client adds a boys' quarters (₦12M), a bigger kitchen (₦6.5M) and a borehole (₦3.8M) — none in the estimate. **Want:** final cost $=?$ and overrun $=?$

## Worked example 3 continued: adding the additions
<!-- bite: 4bbda865-4db3-4bbd-9fbd-52e412ec99f3 -->

**Put in the values:** final cost $= 85 + 12 + 6.5 + 3.8 = \mathbf{₦107.3M}$; overrun $= \frac{22.3}{85} \times 100 = \mathbf{26.2\%}$. No single addition looks fatal; together they add a quarter to the budget — which is why scope changes must be re-estimated and re-approved, not absorbed politely.

![Scope creep on a bungalow budget: the estimated 85 million naira house grows by a boys quarters at 12 million, a bigger kitchen at 6.5 million and a borehole at 3.8 million, reaching 107.3 million naira, a 26.2 percent overrun from additions nobody estimated](images/ee-21-scope.svg)

## Best practices
<!-- bite: 7e99b592-2d20-4ad9-ac8b-0baec9a606b4 -->

Use several methods, update estimates as the project evolves, document your adjustments clearly, include contingency allowances, and carry out sensitivity analysis.

A **contingency allowance** is an extra amount added to the estimate to cover things that will go wrong but can't be named yet. Sensitivity analysis gets its own lesson (25).

**Main takeaways:** cost estimation is the foundation of engineering economics. Detailed estimation gives accuracy while parametric methods give speed. Adjusting for inflation and scale is essential. Reliable estimates reduce financial project risk.

That last word, risk, is where part 6 starts. An estimate is a guess about the future, and the future is not certain.

## Common pitfalls
<!-- bite: 4e44b7a4-388c-4e17-895f-7b207b141a33 -->

1. **Costing every unit at the first unit's hours.** The curve exists precisely because unit 100 is not unit 1. Budget with the curve (worked examples 1–2) or overstate labour badly.
2. **Applying the learning rate per unit instead of per doubling.** An 80% curve multiplies by $0.8$ when output *doubles* (1→2→4→8), not for every single unit built.
3. **Reading the rate backwards.** 80% means hours fall **to 80%** (a 20% fall) each doubling. "Falls by 80%" would be a $0.2$ multiplier and a fantasy factory.
4. **Absorbing scope additions without re-estimating.** Worked example 3's ₦22.3M arrived ₦12M, ₦6.5M, ₦3.8M at a time. Each addition needs its own estimate and approval.
5. **Omitting contingency because the curve looks precise.** The fitted rate is itself an estimate (limits below). Contingency is the allowance for the curve being wrong, among other things.
6. **Extrapolating the curve forever.** Flattening, crew turnover and process changes end the free learning. A curve fitted on units 1–16 does not promise unit 10,000.

## Limits: where the curve stops learning
<!-- bite: 9bece21c-85e7-4ef6-bcf9-d56af63f11a7 -->

- **It flattens.** After many units the crew approaches the job's physical floor; doublings stop buying $20\%$ improvements.
- **It assumes sameness and stability.** Same product, stable workers, no major process change. Redesigns, new materials or a replaced crew reset or bend the curve.
- **The rate is estimated.** 80% versus 85% versus 90% changes later-unit costs substantially (worked example 2 against the quiz's 90% pumps). Sensitivity-test the rate before bidding on it.

## Check your understanding
<!-- bite: 4e7a8558-6b2a-4fa1-a575-03509f56c2e0 -->

Try each one before you open the answer.

1. <!-- q: exact id="d1031a05" answer="162" -->
   The first unit of a new pump takes 200 labour hours, and production follows a 90% learning curve. How many hours does the 4th unit take?

   <details><summary>Answer</summary>

   Output doubles twice from unit 1 to unit 4, so 200 × 0.9 × 0.9 = 162 hours.

   </details>

2. <!-- q: exact id="0864f294" answer="145.8" sigfigs="4" -->
   The first unit of a new pump takes 200 labour hours, and production follows a 90% learning curve. How many hours does the 8th unit take?

   <details><summary>Answer</summary>

   Three doublings (1 → 2 → 4 → 8): 200 × 0.9³ = 200 × 0.729 = 145.8 hours.

   </details>

3. <!-- q: gap id="895d4fdc" answers="20" -->
   Fill in the gap. An 80% learning curve means labour hours fall by ___% each time cumulative output doubles.

   <details><summary>Answer</summary>

   20%. Each doubling, the unit cost is 80% of what it was.

   </details>

4. <!-- q: mcq id="b67854aa" -->
   A client keeps adding small extra features to a building after the budget was agreed, and none of them were costed. Which cause of estimation error is this?

   - [ ] Over-optimism bias
   - [ ] Poor data quality
   - [x] Scope creep
   - [ ] Technological uncertainty

   <details><summary>Answer</summary>

   Scope creep: the project quietly grows beyond what was planned and costed.

   </details>

5. <!-- q: mcq id="950e5b96" -->
   A firm has made 5,000 aircraft parts and is far down its learning curve. A new rival has made 200. What does the learning curve suggest?

   - [x] The experienced firm can bid lower and still make a profit
   - [ ] The new rival has lower unit cost because its workers are fresh
   - [ ] Both firms have the same unit cost, because the product is the same

   <details><summary>Answer</summary>

   The experienced firm is further down the curve, so its unit cost is lower and it can bid lower and still profit. This is why market share is a barrier to new competitors.

   </details>

6. <!-- q: open id="950e5b97" -->
   Write a short note on learning curve theory and its managerial implications. (A 2.5-mark short note in the 2025/2026 exam.)

   <details><summary>Answer</summary>

   The learning curve says cost (or labour hours) per unit falls as cumulative output grows, because workers learn the job: Y = aX^b with b negative. On an 80% curve, the unit cost falls to 80% each time cumulative output doubles. It is used in manufacturing, defence and aircraft production. For managers: estimate later units with the curve, not the first unit's cost; a firm further down the curve can bid lower and still profit; fewer labour hours are needed as production continues; more market share means lower unit cost, a barrier to competitors; it helps make-or-buy decisions; and training and stable crews speed up learning. Its limits: it flattens after many units, assumes no big change in product or process, and the learning rate is only an estimate.

   </details>

## Check your understanding: worked problems
<!-- bite: 21588eec-5f14-4b68-9bb1-e6fa4d510689 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="42cc6149" answer="184.24" sigfigs="4" tolerance="0.1" -->
   The first unit of a new pump takes 300 labour hours, and production follows an 85% learning curve. How many hours does the 8th unit take?

   <details><summary>Answer</summary>

   Three doublings (1 → 2 → 4 → 8): $300 \times 0.85^3 = 300 \times 0.614125 = \mathbf{184.24}$ hours.

   </details>

2. <!-- q: exact id="adf88464" answer="57.18" sigfigs="3" tolerance="0.1" -->
   The first unit takes 120 labour hours on an 80% learning curve. Using $Y = aX^{b}$ with $b = \frac{\log 0.8}{\log 2}$, how many hours does the 10th unit take?

   <details><summary>Answer</summary>

   $b = -0.3219$, so $Y = 120 \times 10^{-0.3219} \approx \mathbf{57.18}$ hours.

   </details>

3. <!-- q: exact id="21388ebd" answer="29.49" sigfigs="3" tolerance="0.05" -->
   The first unit takes 90 labour hours on an 80% learning curve. How many hours does the 32nd unit take?

   <details><summary>Answer</summary>

   Five doublings (1 → 2 → 4 → 8 → 16 → 32): $90 \times 0.8^5 = 90 \times 0.32768 = \mathbf{29.49}$ hours.

   </details>

## Before moving on
<!-- bite: a6b95867-88e2-4cd1-a10f-14d864999e4f -->

You can work out a learning-curve cost, explain what it means for managers, and list the causes of estimation error and the best practices. **Next:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]]: what risk and uncertainty are, and the five categories of risk.

## Related
<!-- bite: 4b56ea3a-2cdf-4949-9b13-7e2f6d7878a3 -->

- Previous: [[engineering-economics/20-cost-estimation-2|20 — Cost Estimation 2]] — parametric $C=aX^b$, whose negative-power twin this lesson is.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: 690176f3-e57a-4ccc-be3b-7aed9f131db7 -->

**Level:** Beginner. **Covers:** the learning curve and the 80% curve, managerial implications and limits, causes of estimation error including scope creep, and best practices with contingency, in three worked examples (the 80% doubling table charted as a curve, a fresh 85% curve by doublings and exponent, and scope creep priced at ₦107.3M against an ₦85M estimate), with pitfalls and limits bites and a worked-problems quiz.

**Where it sits:** part 3 of 3 on cost estimation.

**Source:** the author's own GEG 501 note, sections 8 and 14.2. The managerial implications are general knowledge, not from the lecture materials. The worked learning curve table and the scope creep example were added for this lesson.
