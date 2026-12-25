---
id: ead69028-6ece-4a7c-904a-9a3aecfb4e20
---

# Break-Even Analysis 2: Worked Examples and Operating Leverage

**Operating leverage is how much a firm's profit swings when its sales change.**

## Before you start
<!-- bite: ebfa755c-5f97-4420-aecc-d1f30b2771cd -->

You should know contribution, the break-even point and target profit from [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]].

After this lesson you will be able to:

1. work a single-product break-even problem from raw cost data, including splitting a mixed cost;
2. find the break-even quantity between two options with different fixed and variable costs;
3. calculate the degree of operating leverage and explain what it says about risk.

## What a raw cost list needs first
<!-- bite: 30374ba1-0041-4b8b-9a15-baa46db88ed5 -->

Exam costs never arrive sorted, so how do you find break-even from a raw list? [[engineering-economics/26-break-even-analysis-1|Lesson 26]] gave the formulas. Exam questions rarely hand you "contribution = 40" on a plate, though. They give you a list of costs and you have to sort them into fixed and variable first. That sorting is where marks are lost, so we take one exercise slowly.

## Think of it like this
<!-- bite: 8f478b9d-6cc0-40da-9116-8982828662b0 -->

Travelling to Lagos, you can charter a car for a big fixed fee and then pay only fuel per kilometre, or take a regular bus for nothing upfront and a full fare per trip. Which is cheaper depends entirely on how many trips you make a year — there is a break-even number of trips where the lines cross. Break-even between two processes is that crossing, and operating leverage is how violently each choice's yearly profit swings when your trip count wobbles around it.

**Where the analogy stops working.** Trips are countable and identical; factory output mixes products, overtime rates and step costs. The crossing arithmetic (set the two total costs equal) survives, but every input to it must first be sorted into fixed and variable — the sorting this lesson practises on the exercise.

## Terms used in worked break-even
<!-- bite: 8cd17d0f-2de5-4c74-818e-d3d68f22915e -->

1. **Mixed cost**: This is a cost with a fixed part and a variable part in one figure, such as selling and distribution cost including a per-unit delivery charge. Split it before using any formula.
2. **Cost structure**: This is the proportion of fixed to variable cost in a business. High fixed share means high operating leverage.
3. **Contribution margin (total)**: This is units sold $\times$ contribution per unit — the total amount available to cover fixed cost and profit.
4. **Degree of operating leverage (DOL)**: This is $\frac{\text{contribution margin}}{\text{net operating income}}$. A 1% sales change moves profit by about DOL%.
5. **Net operating income**: This is profit after fixed costs: total contribution minus fixed costs.

## Worked example 1: sorting raw costs into fixed and variable
<!-- bite: 33f33082-a754-487a-97ac-dcfa507a398c -->

**Formula.** Variable cost per unit $=$ sum of per-unit items; a mixed total's fixed part $=$ total $-$ per-unit part $\times$ budgeted units.

**Knowns:** budget $10{,}000$ units; materials $12$, direct labour $35$, variable production overhead $5$ hours $\times\ 8 = 40$, distribution $2$ a unit; fixed factory cost $120{,}000$, selling and distribution cost $160{,}000$ in total, administration $80{,}000$; selling price $129$. **Want:** variable cost per unit, contribution, and total fixed cost $=?$

## Worked example 1 continued: adding the per-unit items
<!-- bite: 20b21d7a-64b2-4434-83bc-44ae23dea424 -->

**Variable cost per unit:**
- materials 12 + labour 35 + variable overhead 40 + distribution 2 = **89**.
- So unit contribution = 129 − 89 = **40**.

**Fixed cost:** the 160,000 selling and distribution figure is a mixed cost. It includes the 2-a-unit distribution, which is variable, so take that out: 160,000 − 2 × 10,000 = 140,000 is fixed.
- Fixed costs = 120,000 + 140,000 + 80,000 = **340,000**.

![The factory exercise decomposed per unit at a price of 129 naira: materials 12, direct labour 35, variable overhead 40 and distribution 2 make variable cost 89 naira, leaving contribution of 40 naira a unit](images/ee-27-var-stack.svg)

## Worked example 2: the factory exercise answered
<!-- bite: 5a2c5539-1dc8-4238-8cdd-ea6696d3ae03 -->

- (a) Break-even = 340,000 ÷ 40 = **8,500 units**.
- (b) For a profit of 40,000: (340,000 + 40,000) ÷ 40 = 9,500 units, so sales of 9,500 × 129 = **1,225,500**.

And the margin of safety at the 10,000-unit budget: 10,000 − 8,500 = 1,500 units, or 15%. That's the shaded gap on the break-even chart in [[engineering-economics/26-break-even-analysis-1|lesson 26]].

![The factory exercise quantities: break-even at 8,500 units, 9,500 units for a 40,000 naira profit, against a budget of 10,000 units, leaving a margin of safety of 1,500 units or 15 percent](images/ee-27-units-bars.svg)

## Worked example 3: break-even between two options
<!-- bite: 8afbdb3f-1329-4a1e-91a6-afb3a57f968c -->

Break-even also compares two ways of doing a job: one with a high fixed cost and low variable cost (a machine), one with the opposite (hand work).

**Formula.** Set the total costs equal: $F_1 + v_1x = F_2 + v_2x$, solve for the crossover quantity $x$.

**Knowns (FE review):** hand tools cost $\$1{,}000$ plus $\$1.50$ per unit; an automated process costs $\$15{,}000$ plus $\$0.50$ per unit; volume $5{,}000$ units a year. **Want:** crossover quantity $=?$ and time to reach it $=?$

## Worked example 3 continued: setting the costs equal
<!-- bite: 6f71bf18-5184-427a-b362-1221442eb4ad -->

**Put in the values:**

1. $1{,}000 + 1.5x = 15{,}000 + 0.5x$, so $x = \frac{15{,}000-1{,}000}{1.5-0.5} = \mathbf{14{,}000}$ units.
2. At 5,000 units a year that is $\frac{14{,}000}{5{,}000} = \mathbf{2.8}$ years.

![Total cost of hand tools at 1,000 dollars plus 1.50 per unit against an automated process at 15,000 dollars plus 0.50 per unit: the lines cross at 14,000 units, beyond which automation is cheaper, reached after 2.8 years at 5,000 units a year](images/ee-27-two-options.svg)

Beyond that quantity the automated process is cheaper. (This ignores interest. The lease-or-buy example in [[engineering-economics/12-comparing-alternatives-2|lesson 12]] includes it.)

## Operating leverage
<!-- bite: cc07abc8-b00c-47b2-b2c6-87d783642ee8 -->

**Cost structure** is the proportion of fixed to variable cost in a business. The **degree of operating leverage (DOL)** measures what that structure does to profit:

$$DOL = \frac{\text{contribution margin}}{\text{net operating income}}$$

It tells you how much profit changes for a 1% change in sales. A 10% rise in sales with a DOL of 4 raises profit by about 40%.

DOL is not constant (it is infinite at break-even because profit is zero), so recompute it at each sales level.

## Worked example 4: operating leverage on the factory exercise
<!-- bite: f5a00850-eade-4e32-8c27-fef018779b0c -->

**Formula.** $DOL = \frac{\text{total contribution}}{\text{net operating income}}$, recomputed at each sales level.

**Knowns:** exercise 1 at its $10{,}000$-unit budget: contribution ₦40 a unit, fixed costs ₦340,000. **Want:** DOL $=?$ and profit at $\pm10\%$ sales $=?$

## Worked example 4 continued: contribution over profit
<!-- bite: 263ae698-6d2d-42bc-bbd6-db7c98d8d589 -->

- Total contribution = 10,000 × 40 = 400,000.
- Profit = 400,000 − 340,000 = 60,000.
- DOL = 400,000 ÷ 60,000 = **6.67**.

So a 10% rise in sales (to 11,000 units) would raise profit by about 67%, to 100,000. And a 10% fall would cut profit by 67%, to 20,000. (This DOL working was added for this lesson.)

## Seeing worked example 4
<!-- bite: d8f276be-677e-4154-84bc-9915b42eeb6f -->

![Operating leverage at the 10,000-unit budget: profit is 60,000 naira at budget, about 100,000 naira after a 10 percent sales rise, and about 20,000 naira after a 10 percent sales fall, a degree of operating leverage of 6.67 swinging profit by about 67 percent either way](images/ee-27-dol-bars.svg)

A firm with a high share of fixed cost has high operating leverage: more profit when sales rise, and more risk when they fall. Close to break-even, DOL is huge, so small changes in sales swing profit wildly.

So far there's been one product. Most firms sell several, and that's the last break-even lesson.

## Common pitfalls
<!-- bite: 95191cbf-d009-4b99-a9aa-324cafe1ac25 -->

1. **Using a mixed cost total as fixed.** Selling and distribution ₦160,000 in worked example 1 hides ₦20,000 of per-unit delivery. Split mixed costs at the budgeted volume before any BEP arithmetic.
2. **Sorting by account name instead of behaviour.** "Labour" sounds fixed; here direct labour at ₦35 a unit is variable. Sort by how the cost *moves with units* ([[engineering-economics/02-cost-concepts-1|lesson 02]]), not by its label.
3. **Solving a two-option crossing with signs flipped.** Set high-fixed/low-variable equal to low-fixed/high-variable and keep the algebra: worked example 3's $\frac{15{,}000-1{,}000}{1.5-0.5}$. Crossing beyond the budget range means the cheaper-now option wins at every planned volume.
## Common pitfalls continued: leverage misread
<!-- bite: 3320194d-b57d-4dce-a700-6d0072f62beb -->

4. **Treating DOL as a constant of the firm.** DOL is infinite at break-even (profit zero) and falls as sales rise. Recompute at each level — worked example 4's 6.67 is a budget-point number only.
5. **Applying % profit swings far from budget.** "$10\%$ sales $\Rightarrow$ $67\%$ profit" is a local approximation around the budget point. At double the volume the same DOL arithmetic overstates the swing.
6. **Reading high DOL as simply "good leverage".** It amplifies falls too (worked example 4's ₦20,000). High fixed-cost firms are exactly the ones a sales dip bankrupts.

## Limits: sorted costs, straight lines
<!-- bite: b6ee1d95-e64b-4ad3-abf8-3b28a62a0138 -->

- **The sorting assumes the split stays valid.** Mixed-cost splits use budgeted volume; run far from budget and the fixed/variable pieces themselves shift (step costs, overtime).
- **Two-option crossings ignore timing.** Worked example 3 has no interest; [[engineering-economics/12-comparing-alternatives-2|lesson 12]]'s lease-or-buy shows the same crossing with discounting, which moves the answer.
- **DOL is a local slope, not a forecast.** It linearises profit around one sales level. Large sales changes need the full CVP recomputation, not DOL multiplied through.

## Check your understanding
<!-- bite: 9744be1d-9936-4d8d-9cf9-23c433a59c8a -->

Try each one before you open the answer.

1. <!-- q: exact id="c6199c10" answer="12000" accept="12,000" -->
   Process A costs ₦20,000 to set up plus ₦4 per unit. Process B costs ₦50,000 to set up plus ₦1.50 per unit. At what quantity do they cost the same?

   <details><summary>Answer</summary>

   20,000 + 4x = 50,000 + 1.5x, so 2.5x = 30,000 and x = 12,000 units. Above that, process B is cheaper.

   </details>

2. <!-- q: exact id="7f42ac43" answer="4" -->
   A firm's total contribution margin is ₦200,000 and its net operating income is ₦50,000. What is its degree of operating leverage?

   <details><summary>Answer</summary>

   DOL = 200,000 ÷ 50,000 = 4. A 1% change in sales changes profit by about 4%.

   </details>

3. <!-- q: exact id="f4d35440" answer="20" accept="20%" -->
   A firm's degree of operating leverage is 4. Sales rise by 5%. By about what percentage does profit rise?

   <details><summary>Answer</summary>

   5% × 4 = about 20%.

   </details>

4. <!-- q: gap id="010fb6e1" answers="60;100000|100,000" -->
   A product sells for ₦150. Its variable costs per unit are materials ₦40, labour ₦30, variable overhead ₦15 and delivery ₦5. Fixed costs are ₦6,000,000. Fill in the gaps. The contribution per unit is ₦___ and the break-even point is ___ units.

   <details><summary>Answer</summary>

   Variable cost = 40 + 30 + 15 + 5 = ₦90, so contribution = 150 − 90 = ₦60. BEP = 6,000,000 ÷ 60 = 100,000 units.

   </details>

5. <!-- q: exact id="a2ac4afa" answer="300000" accept="300,000|₦300,000" -->
   A firm's selling and distribution cost is ₦500,000 in total at its budget of 50,000 units. That total includes delivery at ₦4 per unit. What is the fixed part of the selling and distribution cost, in naira?

   <details><summary>Answer</summary>

   Variable part = 4 × 50,000 = ₦200,000. Fixed part = 500,000 − 200,000 = ₦300,000.

   </details>

6. <!-- q: mcq id="6e38e15d" -->
   Firm H has high fixed costs and low variable costs. Firm L has low fixed costs and high variable costs. Both have the same profit today. Sales fall 10%. Which statement is true?

   - [x] Firm H's profit falls by a bigger percentage, because it has higher operating leverage
   - [ ] Firm L's profit falls more, because its variable costs are higher
   - [ ] Both profits fall by 10%

   <details><summary>Answer</summary>

   Firm H. A high share of fixed cost means high operating leverage: more profit when sales rise, and a bigger fall when they drop.

   </details>

## Check your understanding: worked problems
<!-- bite: 256a3281-5c15-41b3-883a-1b4dc081b98c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="91653c09" answer="10000" accept="10,000" -->
   Process A costs ₦8,000 to set up plus ₦2 per unit. Process B costs ₦20,000 to set up plus ₦0.80 per unit. At what quantity do they cost the same?

   <details><summary>Answer</summary>

   $8{,}000 + 2x = 20{,}000 + 0.8x$, so $1.2x = 12{,}000$ and $x = \mathbf{10{,}000}$ units. Above that, B is cheaper.

   </details>

2. <!-- q: exact id="5087a03f" answer="4" -->
   A firm's total contribution margin is ₦300,000 and its net operating income is ₦75,000. What is its degree of operating leverage?

   <details><summary>Answer</summary>

   $DOL = \frac{300{,}000}{75{,}000} = \mathbf{4}$.

   </details>

3. <!-- q: exact id="62ef7215" answer="70000" accept="70,000|₦70,000" -->
   A firm has a degree of operating leverage of 4 and current profit of ₦50,000. Sales rise by 10%. By about how much does profit rise, to what new figure in naira?

   <details><summary>Answer</summary>

   Profit rises by about $10\% \times 4 = 40\%$: $50{,}000 \times 1.4 = \mathbf{₦70{,}000}$.

   </details>

## Before moving on
<!-- bite: 5aab27a7-1c7f-488e-924e-baf28af1a893 -->

You can sort raw costs into fixed and variable, find break-even and target-profit sales, find the break-even between two processes, and use the DOL. **Next:** [[engineering-economics/28-break-even-analysis-3|Break-Even Analysis 3]]: several products.

## Related
<!-- bite: b1e68999-47fd-4f4c-9055-ce935ace972a -->

- Previous: [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]] — contribution, BEP and margin of safety these examples use.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: e2ef57af-c7e7-44bb-aed3-e4ffc36bdc9c -->

**Level:** Beginner. **Covers:** lecture 9 exercise 1 in full (including the mixed selling cost), break-even between hand tools and automation, cost structure and operating leverage, in four formula-first worked examples (sorting raw costs with the per-unit decomposition pictured, the exercise answered with its quantities charted, the two-option crossover charted, and DOL's profit swing charted), with pitfalls and limits bites and a worked-problems quiz.

**Where it sits:** part 2 of 3 on break-even analysis.

**Source:** the author's own GEG 501 note, section 10 (lecture 9 and the FE review slides). The margin of safety and DOL for exercise 1 were added for this lesson.
