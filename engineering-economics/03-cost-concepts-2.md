---
id: a8be91a2-47b0-41f5-94cd-4d132354892d
---

# Cost Concepts 2: Average Cost, Marginal Cost and the Cost Sheet

**Average cost is what each unit costs you, marginal cost is what the next unit will cost, and the cost sheet adds up the full cost of selling the goods.**

## Before you start
<!-- bite: 43406ac8-89b5-421f-a53d-21593ff0bd4b -->

You should know fixed, variable, direct and indirect cost from [[engineering-economics/02-cost-concepts-1|Cost Concepts 1]].

After this lesson you will be able to:

1. calculate average cost and marginal cost, and say why marginal cost depends on variable cost only;
2. build a cost sheet layer by layer, from prime cost to profit;
3. check a cost sheet's arithmetic, including a mistake in the 2019 material.

## What average cost, marginal cost and the cost sheet are
<!-- bite: f00bae81-42f7-4222-907b-49dfb0796405 -->

What does each loaf really cost you, and what will the next loaf cost? Remember the cost equation, total cost = fixed cost + variable cost × output? That gives one total. But a manager usually wants two other numbers: what each unit costs on average, and what the *next* unit will cost. Those are average cost and marginal cost.

The cost sheet answers a different question: how does a total cost build up from materials and wages to the full cost of selling the goods? We take the two unit costs first, then the cost sheet.

## Think of it like this
<!-- bite: 2d39f55c-6860-45df-930c-c90a597e579e -->

A pot of soup is cooked for a family, and the gas bill for the month is shared over every plate served. Early on, with few plates, each plate seems to carry a lot of the gas bill. Serve twice as many plates from the same pot and the same gas bill, and each plate's share drops — even though the ingredients in each plate have not changed. Average cost is that share per plate. Marginal cost is different: it is only the extra ingredients for one more plate, because the gas was already on.

**Where the analogy stops working.** A real factory's per-unit ingredient cost can itself change — bulk prices fall, overtime rates rise — so in later lessons marginal cost will not always be a single neat figure. Here the per-unit variable cost is taken as constant, which is what makes the arithmetic clean.

## Terms used in average and marginal cost
<!-- bite: 4c54ae18-7874-47ce-b6bb-c65d93efc093 -->

1. **Average cost**: This is the total cost shared equally over every unit made, written $\text{Average cost} = \frac{\text{total cost}}{\text{output}}$.
2. **Marginal cost**: This is the extra cost of making one more unit. Subtract the total cost at one unit fewer from the total cost at $n$ units: $MC = TC(n) - TC(n-1)$ gives the cost of the $n$th unit.
3. **Prime cost**: This is the first layer of a cost sheet: direct material plus direct labour, plus direct expenses if there are any.
4. **Works (factory) cost**: This is prime cost plus factory overhead — everything up to the factory gate.
5. **Cost of production**: This is works cost plus administrative overhead.
6. **Cost sheet**: This is the full list of costs laid out layer by layer, from prime cost to profit or loss.

## Average cost
<!-- bite: 2b6798ef-2f50-4930-aa8a-19715ea5c8af -->

Average cost is the total cost shared equally over every unit made:

$$\text{Average cost} = \frac{\text{total cost}}{\text{output}}$$

It equals average fixed cost plus average variable cost. Example: total cost of 1,000 for 100 units gives an average cost of 10.

Notice that the fixed part gets spread thinner as output grows. Rent of 500 shared over 100 units is 5 a unit; shared over 500 units it's 1 a unit. That's why average cost usually falls at first as a factory makes more.

## Seeing average cost
<!-- bite: 2393fe93-3a73-41d7-a49e-efead184bc0d -->

![Average cost curve for fixed cost 9,000 naira and variable cost 28 naira a unit: average cost is 58 naira at 300 units and 43 naira at 600 units, falling towards the 28 naira variable cost as the fixed cost spreads thinner](images/ee-lonely03-ac.svg)

The formula above, drawn: average cost falls toward the variable-cost floor as output grows, because the fixed ₦9,000 is spread over more units.

## Worked example 1: average cost at two outputs
<!-- bite: c1f93ff4-19a9-4d52-8c4d-1a92dee796f1 -->

**Formula.** Average cost is total cost shared over every unit: $\text{Average cost} = \frac{\text{total cost}}{\text{output}}$, and total cost here is $\text{fixed} + \text{variable per unit} \times \text{output}$.

**Knowns:** fixed cost ₦12,000, variable cost ₦35 per unit. **Want:** average cost at $400$ units $=?$, and at $800$ units $=?$

## Worked example 1 continued: two outputs, two averages
<!-- bite: b850e7dd-0dfa-4375-b945-2758ec758e0d -->

**Put in the values:**

| Output | Total cost | Average cost |
| --- | --- | --- |
| $400$ units | $12{,}000 + 35 \times 400 = 26{,}000$ | $26{,}000 \div 400 = \mathbf{65}$ |
| $800$ units | $12{,}000 + 35 \times 800 = 40{,}000$ | $40{,}000 \div 800 = \mathbf{50}$ |

Average cost falls from ₦65 to ₦50 because the same ₦12,000 of fixed cost is spread over twice as many units, while the ₦35 variable part per unit never changes. That falling curve is average fixed cost getting thinner.

![Average cost for a workshop with fixed cost 12,000 naira and variable cost 35 naira per unit: average cost is 65 naira at 400 units and falls to 50 naira at 800 units, because the fixed cost is spread over more units while the 35 naira per unit part never changes](images/ee-03-average-cost.svg)

## Marginal cost
<!-- bite: 66c99557-c752-475b-8cf8-1f21b4bc2e7f -->

Marginal cost is the extra cost of making one more unit. You find it by taking the total cost at n units and subtracting the total cost at one unit fewer:

$$MC = TC(n) - TC(n-1)$$

It depends on variable cost only, because producing one more unit adds nothing to fixed cost. The rent is the same whether you make 100 units or 101.

**Example:** making 100 units costs 1,000 and making 101 units costs 1,008. The marginal cost of the 101st unit is 1,008 − 1,000 = 8.

Average and marginal cost come back in [[engineering-economics/32-production-2|lesson 32]], where you'll see that marginal cost cuts average cost at its lowest point.

## Worked example 2: the cost of one more unit
<!-- bite: ad1a4c32-844c-47ab-8df5-e14835bc5e93 -->

**Formula.** $MC = TC(n) - TC(n-1)$: the extra unit's cost is the difference between two totals.

**Knowns:** a workshop has fixed cost ₦9,000 and variable cost ₦42 per unit. **Want:** $TC(200) = ?$, $TC(201) = ?$, and the marginal cost of the 201st unit $= ?$

## Worked example 2 continued: subtract the totals
<!-- bite: 48e2e3d9-98eb-404b-b69a-3ee81ed7669b -->

**Put in the values:** $TC(200) = 9{,}000 + 42 \times 200 = \mathbf{17{,}400}$ and $TC(201) = 9{,}000 + 42 \times 201 = \mathbf{17{,}442}$.

$$MC = TC(201) - TC(200) = 17{,}442 - 17{,}400 = \mathbf{42}$$

The ₦9,000 of fixed cost is in both totals, so it cancels in the subtraction — which is why marginal cost is the variable cost per unit here, ₦42, and nothing more.

![Marginal cost from total cost near 200 units for a workshop with fixed cost 9,000 naira and variable cost 42 naira per unit: total cost is 17,400 naira at 200 units and 17,442 naira at 201 units, and the orange segment between those two points, the marginal cost of the 201st unit, is 42 naira](images/ee-03-marginal-cost.svg)

## Elements of cost and the cost sheet
<!-- bite: 4fdeed72-9d1b-4a7d-b1ea-af57f055f8d5 -->

The total cost is built up in layers. Each layer adds to the one before.

| Layer | Formula |
| --- | --- |
| Prime cost | Direct material + direct labour (+ direct expenses) |
| Works (factory) cost | Prime cost + works (factory) overhead |
| Cost of production | Works cost + administrative overhead |
| Total cost of sales | Cost of production + selling and distribution overhead |
| Profit or loss | Sales − total cost |

The full list of costs laid out like this, step by step, is called a **cost sheet**.

Notice the order: the direct costs come first (prime cost), then the overheads are added one at a time, from the factory floor outwards to the office and then to selling.

## Worked example: a cost sheet
<!-- bite: a421a1c8-eec7-47bb-91f2-eb8a0dbab1c0 -->

**Formula.** Each layer adds one overhead to the layer before: prime cost, then works cost, then cost of production, then total cost of sales, then profit = sales − total cost.

**Knowns:** direct material 7,000; direct labour 2,800; factory expenses 2,600; administrative expenses 1,000; selling expenses 900; sales 20,000. **Want:** each layer in turn, and the profit $= ?$

**Put in the values:**

- Prime cost = 7,000 + 2,800 = 9,800
- Works cost = 9,800 + 2,600 = 12,400
- Cost of production = 12,400 + 1,000 = 13,400
- Total cost = 13,400 + 900 = 14,300
- Profit = 20,000 − 14,300 = 5,700

> **Correction:** the 2019 material writes the second line as "Rs. 9,000 + 2,600 = 12,400". Prime cost is 9,800, so it should read 9,800 + 2,600 = 12,400. The final answers are right.

## Seeing worked example 3
<!-- bite: 7b276132-5c79-4aa9-a7c8-b02a78abed17 -->

![Cost sheet built in layers from direct material 7,000 and direct labour 2,800: prime cost 9,800, plus factory expenses 2,600 gives works cost 12,400, plus administrative expenses 1,000 gives cost of production 13,400, plus selling expenses 900 gives total cost 14,300, against sales of 20,000](images/ee-03-cost-sheet.svg)

Each blue bar is the layer so far and each orange cap is the one overhead just added. The grey sales bar standing above the total cost is the profit, before you even subtract.

## Worked example 4: a cost sheet that ends in a loss
<!-- bite: 08ac5601-9dab-4032-9d86-77457a5fa95a -->

**Formula.** The same layers, but sales may land below total cost: $\text{Profit or loss} = \text{sales} - \text{total cost}$.

**Knowns:** direct material ₦9,000; direct labour ₦4,000; factory overhead ₦3,000; administrative overhead ₦2,500; selling overhead ₦2,000; sales ₦18,000. **Want:** each layer, and profit or loss $= ?$

## Worked example 4 continued: layer by layer to a loss
<!-- bite: 2e51a061-23af-49bd-9e3e-53830270eff6 -->

**Put in the values:** prime cost $= 9{,}000 + 4{,}000 = 13{,}000$; works cost $= 13{,}000 + 3{,}000 = 16{,}000$; cost of production $= 16{,}000 + 2{,}500 = 18{,}500$; total cost $= 18{,}500 + 2{,}000 = 20{,}500$.

$$\text{Profit or loss} = 18{,}000 - 20{,}500 = \mathbf{-2{,}500}$$

A negative answer here is not a mistake — it is a **loss of ₦2,500**. Writing "profit ₦2,500" would flip the meaning of the whole sheet.

![Cost sheet that ends in a loss: prime cost 13,000 from material 9,000 and labour 4,000, plus factory overhead 3,000 gives works cost 16,000, plus administrative overhead 2,500 gives 18,500, plus selling overhead 2,000 gives total cost 20,500, which is above sales of 18,000, so the result is a loss of 2,500](images/ee-03-cost-sheet-loss.svg)

## Common pitfalls
<!-- bite: 1c2f37b7-4f76-4d66-b850-196827b0afcd -->

1. **Putting fixed cost into marginal cost.** One more unit adds no rent, so marginal cost is variable cost only.
2. **Skipping a layer in the cost sheet.** Each layer adds one overhead to the layer before. Write every line, so a slip is easy to find.
3. **Taking profit from the works cost.** Profit is sales minus the *total* cost of sales, after administration and selling are added.

## Common pitfalls continued
<!-- bite: 349e3001-4381-434a-8640-8cc025cdbee1 -->

4. **Dividing by the wrong output.** Average cost uses the output that produced that total cost. ₦26,000 made at 400 units is ₦65 a unit; dividing the same total by 800 would invent a different factory.
5. **Forgetting direct expenses in prime cost.** Prime cost is direct material + direct labour + direct expenses when there are any. Leaving the third part out understates every layer above it.
6. **Reporting a loss as a profit.** If sales minus total cost is negative, write the loss with its minus sign (worked example 4). The sign is part of the answer.

That's cost covered. But a project's costs and benefits don't all happen at once: you pay for the machine today and get savings for years. Part 2 starts with why that timing matters.

## Limits: where these three tools run out
<!-- bite: cfa09ec0-d8bf-474d-b6dd-09a736c8c77b -->

- **Average cost falls only while the fixed part is really fixed.** Spread rent over more units and the average falls, but only until a bigger factory needs bigger rent. The curve in worked example 1 is one factory at two outputs, not a promise for every scale.
- **Marginal cost equals the per-unit variable cost only when that charge is constant.** Bulk discounts, overtime premiums or a machine that must be bought for the extra unit all break the tidy subtraction — then $TC(n) - TC(n-1)$ still works, but reading it as "the variable cost" does not.
- **A cost sheet allocates overheads; it does not prove them.** Factory, administrative and selling overheads are apportioned by judgement. Two accountants can build different sheets from the same bills, which is why the layers are shown openly instead of hidden in one total.

## Check your understanding
<!-- bite: 5e88c741-4354-4e4f-b0dc-c7846768137e -->

Try each one before you open the answer.

1. <!-- q: exact id="8dfcb9a5" answer="15" -->
   A bakery's total cost for one day is ₦4,500 and it bakes 300 loaves. What is the average cost per loaf, in naira?

   <details><summary>Answer</summary>

   4,500 ÷ 300 = ₦15 a loaf.

   </details>

2. <!-- q: exact id="c6199c0d" answer="30" -->
   A workshop's total cost of making 50 tables is ₦2,400, and of making 51 tables is ₦2,430. What is the marginal cost of the 51st table, in naira?

   <details><summary>Answer</summary>

   MC = TC(51) − TC(50) = 2,430 − 2,400 = ₦30.

   </details>

3. <!-- q: mcq id="7f42ac40" -->
   Why does marginal cost depend on variable cost only?

   - [ ] Because fixed cost is a sunk cost
   - [x] Because producing one more unit adds nothing to fixed cost
   - [ ] Because variable cost is always larger than fixed cost
   - [ ] Because marginal cost ignores overheads by definition

   <details><summary>Answer</summary>

   Producing one more unit adds nothing to fixed cost. The rent and insurance are the same at 100 units or 101.

   </details>

4. <!-- q: gap id="f4d3543d" answers="17000;20500;24000;6000" -->
   A firm has these figures: direct material 12,000; direct labour 5,000; factory overhead 3,500; administrative overhead 2,000; selling and distribution overhead 1,500; sales 30,000. Fill in the gaps. Prime cost = ___, works cost = ___, total cost of sales = ___, profit = ___.

   <details><summary>Answer</summary>

   - Prime cost = 12,000 + 5,000 = 17,000
   - Works cost = 17,000 + 3,500 = 20,500
   - Cost of production = 20,500 + 2,000 = 22,500
   - Total cost of sales = 22,500 + 1,500 = 24,000
   - Profit = 30,000 − 24,000 = 6,000

   </details>

5. <!-- q: mcq id="010fb6de" -->
   In a cost sheet, which layer is prime cost plus works (factory) overhead?

   - [ ] Cost of production
   - [x] Works (factory) cost
   - [ ] Total cost of sales
   - [ ] Direct cost

   <details><summary>Answer</summary>

   Works (factory) cost. Adding administrative overhead to it gives the cost of production, and adding selling and distribution overhead gives the total cost of sales.

   </details>

## Check your understanding: worked problems
<!-- bite: cf4b4f77-ffdb-4b67-ab29-3abd49db14b3 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="dc02f015" answer="47" -->
   A bakery's total cost for one day, when it bakes 500 loaves, is ₦23,500. What is the average cost per loaf, in naira?

   <details><summary>Answer</summary>

   $\text{Average cost} = 23{,}500 \div 500 = \mathbf{47}$ naira a loaf.

   </details>

2. <!-- q: exact id="cb7b8bcd" answer="28" -->
   A workshop's total cost of making 80 units is ₦11,740, and of making 81 units is ₦11,768. What is the marginal cost of the 81st unit, in naira?

   <details><summary>Answer</summary>

   $MC = TC(81) - TC(80) = 11{,}768 - 11{,}740 = \mathbf{28}$.

   </details>

3. <!-- q: gap id="f0fa2ad7" answers="11700;14300;16000;17100" -->
   A firm has these figures: direct material 8,500; direct labour 3,200; factory overhead 2,600; administrative overhead 1,700; selling and distribution overhead 1,100; sales 24,000. Fill in the gaps. Prime cost = ___, works cost = ___, cost of production = ___, total cost of sales = ___.

   <details><summary>Answer</summary>

   - Prime cost = 8,500 + 3,200 = 11,700
   - Works cost = 11,700 + 2,600 = 14,300
   - Cost of production = 14,300 + 1,700 = 16,000
   - Total cost of sales = 16,000 + 1,100 = 17,100

   </details>

4. <!-- q: exact id="1162e939" answer="19" -->
   A bakery's fixed cost for one day is ₦9,500 and it bakes 500 loaves. What is the average fixed cost per loaf, in naira — the fixed ₦9,500 shared over the loaves?

   <details><summary>Answer</summary>

   $9{,}500 \div 500 = \mathbf{19}$ naira a loaf. This ₦19 is only the fixed slice of average cost; the variable cost per loaf sits on top of it.

   </details>

## Before moving on
<!-- bite: f5222e2e-133d-4d9c-bc7d-34781293a0f5 -->

You can work out average and marginal cost, and build and check a cost sheet. **Next:** [[engineering-economics/04-time-value-of-money-1|Time Value of Money 1]]: why a naira today is worth more than a naira next year.

## Related
<!-- bite: 88375cb2-986e-4b5a-adb3-702945d9e2a1 -->

- Previous: [[engineering-economics/02-cost-concepts-1|02 — Cost Concepts 1]] — the types of cost this lesson puts numbers on.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: 499b9aa4-1953-4f40-b77d-6860be6c7f23 -->

**Level:** Beginner. **Covers:** average cost, marginal cost, the layers of the cost sheet and the textbook's cost sheet example, with a correction to the 2019 material, in four formula-first worked examples (average cost at two outputs, marginal cost as a difference of totals, the textbook cost sheet, and a cost sheet ending in a ₦2,500 loss), each pictured, with pitfalls extended to six, a limits bite, and a worked-problems quiz.

**Where it sits:** part 2 of 2 on cost concepts.

**Source:** the author's own GEG 501 note, section 2. The marginal cost example (100 and 101 units) was added for this lesson.
