---
id: ead69028-6ece-4a7c-904a-9a3aecfb4e20
---

# Break-Even Analysis 2: Sorting Costs, Two Options and Operating Leverage

**Most marks in a break-even question are lost before the formula, while sorting the costs.**

## Before you start
<!-- bite: ebfa755c-5f97-4420-aecc-d1f30b2771cd -->

You should know the contribution and the break-even formula from [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]].

By the end of this lesson you can:

1. sort a list of mixed costs into fixed and variable;
2. answer a full break-even question from the raw list;
3. find the quantity where two options cost the same;
4. find the degree of operating leverage and say what it means.

## What a raw list of costs needs first
<!-- bite: 30374ba1-0041-4b8b-9a15-baa46db88ed5 -->

In the last lesson, somebody had already done the hard work. We were told "fixed cost ₦40,000, variable cost ₦30". Real life is not so kind. A factory gives you a page like this: materials, labour, overhead, delivery, office… and half of them have two kinds of cost inside.

So before any formula, ask one question about each cost: **if I make one more unit, does this cost go up?**

1. Yes: it's **variable**. Put it with the costs of one unit.
2. No: it's **fixed**. Put it with the total fixed cost.
3. A part of it: it's **mixed**. Split it.

> **A mixed cost is a cost with a fixed part, which doesn't change with output, and a variable part, which does.**

After sorting, everything is the same as [[engineering-economics/26-break-even-analysis-1|lesson 26]].

## Think of it like this
<!-- bite: 8f478b9d-6cc0-40da-9116-8982828662b0 -->

You empty your pocket after a trip: coins, notes, receipts, sweets. To know how much money you have, you don't start adding. First you separate the money from the rest.

**Where the picture stops working.** A coin is a coin. A cost can be fixed this month and variable next year, so always ask about the period in the question.

## Terms used in sorting costs
<!-- bite: 8cd17d0f-2de5-4c74-818e-d3d68f22915e -->

1. **Variable overhead**: This is a shared cost that still rises with output, such as the power for the machines.
2. **Cost structure**: This is how much of your cost is fixed and how much is variable.
3. **Crossover quantity**: This is also known as the **indifference point**. It is the quantity where two options cost the same.
4. **Operating profit**: This is also known as **net operating income**. It is what is left after both the variable and the fixed costs.
5. **Degree of operating leverage (DOL)**: This is how many times bigger the change in profit is than the change in sales.

## Worked example 1: sorting a factory's costs
<!-- bite: 33f33082-a754-487a-97ac-dcfa507a398c -->

**The question.** A factory plans to make 10,000 units and sell each at ₦129. For one unit, the materials cost ₦12, the labour ₦35, and the variable overhead is 5 hours at ₦8 an hour. The fixed factory cost is ₦120,000 and the office costs ₦80,000. Selling and distribution costs ₦160,000 in total, and that includes ₦2 of delivery for each unit. Find the contribution per unit and the total fixed cost.

**The variable costs of one unit.** The variable overhead is 5 × 8 = ₦40.

$$\begin{aligned}
\text{Variable cost} &= \text{materials} + \text{labour} + \text{overhead} + \text{delivery} &&\text{put the values in} \\
\text{Variable cost} &= 12 + 35 + 40 + 2 &&\text{add} \\
\text{Variable cost} &= 89
\end{aligned}$$

$$\begin{aligned}
\text{Contribution} &= \text{price} - \text{variable cost} &&\text{put the values in} \\
\text{Contribution} &= 129 - 89 &&\text{subtract} \\
\text{Contribution} &= \mathbf{40}
\end{aligned}$$

**The mixed cost.** The delivery is hiding inside the ₦160,000. Take it out:

$$\begin{aligned}
\text{Fixed selling cost} &= \text{total} - \text{delivery} \times \text{units} &&\text{put the values in} \\
\text{Fixed selling cost} &= 160{,}000 - 2 \times 10{,}000 &&\text{multiply} \\
\text{Fixed selling cost} &= 160{,}000 - 20{,}000 &&\text{subtract} \\
\text{Fixed selling cost} &= 140{,}000
\end{aligned}$$

**The total fixed cost:**

$$\begin{aligned}
\text{Fixed cost} &= \text{factory} + \text{selling} + \text{office} &&\text{put the values in} \\
\text{Fixed cost} &= 120{,}000 + 140{,}000 + 80{,}000 &&\text{add} \\
\text{Fixed cost} &= \mathbf{340{,}000}
\end{aligned}$$

![Lecture 9 exercise 1 decomposed per unit at a price of 129 naira: materials 12, direct labour 35, variable overhead 40 and distribution 2 make variable cost 89 naira, leaving contribution of 40 naira a unit](images/ee-27-var-stack.svg)

The trap was the delivery. If you use the full ₦160,000 as fixed, you count the delivery twice: once inside the 89, and again in the fixed cost.

## Worked example 2: now answer the questions
<!-- bite: 5a2c5539-1dc8-4238-8cdd-ea6696d3ae03 -->

**The question.** For the same factory, find (a) the break-even point, (b) the sales value for a profit of ₦40,000, and (c) the margin of safety at 10,000 units.

**What we know:** fixed cost = ₦340,000, contribution = ₦40, price = ₦129. **What we want:** three answers.

**(a) The break-even point:**

$$\begin{aligned}
\text{BEP} &= \frac{\text{fixed cost}}{\text{contribution}} &&\text{put the values in} \\
\text{BEP} &= \frac{340{,}000}{40} &&\text{divide} \\
\text{BEP} &= \mathbf{8{,}500}
\end{aligned}$$

**(b) A profit of ₦40,000:**

$$\begin{aligned}
\text{Units} &= \frac{\text{fixed cost} + \text{target profit}}{\text{contribution}} &&\text{put the values in} \\
\text{Units} &= \frac{340{,}000 + 40{,}000}{40} &&\text{add} \\
\text{Units} &= \frac{380{,}000}{40} &&\text{divide} \\
\text{Units} &= 9{,}500
\end{aligned}$$

$$\begin{aligned}
\text{Sales} &= \text{units} \times \text{price} &&\text{put the values in} \\
\text{Sales} &= 9{,}500 \times 129 &&\text{multiply} \\
\text{Sales} &= \mathbf{1{,}225{,}500}
\end{aligned}$$

**(c) The margin of safety:**

$$\begin{aligned}
\text{MOS} &= \frac{\text{budget} - \text{BEP}}{\text{budget}} \times 100 &&\text{put the values in} \\
\text{MOS} &= \frac{10{,}000 - 8{,}500}{10{,}000} \times 100 &&\text{subtract} \\
\text{MOS} &= \frac{1{,}500}{10{,}000} \times 100 &&\text{divide, then multiply} \\
\text{MOS} &= \mathbf{15\%}
\end{aligned}$$

![Lecture 9 exercise 1 quantities: break-even at 8,500 units, 9,500 units for a 40,000 naira profit, against a budget of 10,000 units, leaving a margin of safety of 1,500 units or 15 percent](images/ee-27-units-bars.svg)

Break-even is **8,500 units**, sales of **₦1,225,500** give the profit they want, and sales can fall by **15%** before the factory loses.

## Break-even between two options
<!-- bite: d75da843-d97e-41dc-8976-8d28a4cf65cd -->

There's another use of the same idea. You have two ways of doing one job:

1. **By hand:** cheap to start, but each unit costs more.
2. **By machine:** expensive to start, but each unit costs less.

For a few units, hands win. For many units, the machine wins. Somewhere in between, they cost exactly the same. That's the **crossover quantity**. To find it, make the two total costs equal:

$$F_1 + v_1 x = F_2 + v_2 x$$

$F$ is the fixed cost, $v$ is the variable cost of one unit, and $x$ is the quantity we're looking for. If you solve it, you get:

$$x = \frac{\text{difference in fixed cost}}{\text{difference in variable cost per unit}}$$

## Worked example 3: hands or a machine?
<!-- bite: 8afbdb3f-1329-4a1e-91a6-afb3a57f968c -->

**The question.** Making a part by hand costs ₦1,000,000 for tools, plus ₦1,500 for each part. A machine costs ₦15,000,000, plus ₦500 for each part. At what quantity do they cost the same? The firm makes 5,000 parts a year, so when does it get there?

**The formula.** $F_1 + v_1 x = F_2 + v_2 x$

**What we know:** $F_1$ = 1,000,000, $v_1$ = 1,500, $F_2$ = 15,000,000, $v_2$ = 500. **What we want:** $x$ = ?

$$\begin{aligned}
x &= \frac{F_2 - F_1}{v_1 - v_2} &&\text{put the values in} \\
x &= \frac{15{,}000{,}000 - 1{,}000{,}000}{1{,}500 - 500} &&\text{subtract} \\
x &= \frac{14{,}000{,}000}{1{,}000} &&\text{divide} \\
x &= \mathbf{14{,}000}
\end{aligned}$$

$$\begin{aligned}
\text{Years} &= \frac{\text{crossover quantity}}{\text{parts a year}} &&\text{put the values in} \\
\text{Years} &= \frac{14{,}000}{5{,}000} &&\text{divide} \\
\text{Years} &= \mathbf{2.8}
\end{aligned}$$

![Total cost by hand and by machine. By hand starts at 1 million naira and rises fast. The machine starts at 15 million and rises slowly. They cost the same, 22 million naira, at 14,000 parts](images/ees-27-two-options.svg)

At **14,000 parts** the costs are the same, and the firm gets there after **2.8 years**. If the product will be sold for 10 years, buy the machine. If it's only for one year, use hands.

## Operating leverage
<!-- bite: cc07abc8-b00c-47b2-b2c6-87d783642ee8 -->

Two shops make the same profit today. One owner rents an expensive place and buys machines, so most of her cost is fixed. The other pays workers for each piece, so most of his cost is variable. Now sales rise by 10%. Who gains more?

The one with the big fixed cost. Her rent doesn't grow, so almost all the new money becomes profit. But when sales fall, she also suffers more, because the rent doesn't shrink either.

A lever is a long stick that lets a small push move a heavy stone. **Operating leverage** is the same: the fixed cost is the stick, and a small change in sales moves the profit a lot.

> **The degree of operating leverage (DOL) measures how sensitive operating profit is to a change in sales.**

$$\text{DOL} = \frac{\text{total contribution}}{\text{operating profit}}$$

If the DOL is 4, a 1% change in sales changes the profit by 4%.

## Worked example 4: the factory's lever
<!-- bite: f5a00850-eade-4e32-8c27-fef018779b0c -->

**The question.** The factory sells 10,000 units with a contribution of ₦40 each. Its fixed cost is ₦340,000. Find the DOL. What happens to the profit if sales rise by 10%, or fall by 10%?

**The formula.** $\text{DOL} = \dfrac{\text{total contribution}}{\text{operating profit}}$

$$\begin{aligned}
\text{Total contribution} &= \text{units} \times \text{contribution} &&\text{put the values in} \\
\text{Total contribution} &= 10{,}000 \times 40 &&\text{multiply} \\
\text{Total contribution} &= 400{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Profit} &= \text{total contribution} - \text{fixed cost} &&\text{put the values in} \\
\text{Profit} &= 400{,}000 - 340{,}000 &&\text{subtract} \\
\text{Profit} &= 60{,}000
\end{aligned}$$

$$\begin{aligned}
\text{DOL} &= \frac{\text{total contribution}}{\text{profit}} &&\text{put the values in} \\
\text{DOL} &= \frac{400{,}000}{60{,}000} &&\text{divide} \\
\text{DOL} &= \mathbf{6.67}
\end{aligned}$$

So a 10% change in sales changes the profit by about 6.67 × 10% = 66.7%.

**Check it the long way:**

1. Up 10% is 11,000 units: 11,000 × 40 − 340,000 = ₦100,000.
2. Down 10% is 9,000 units: 9,000 × 40 − 340,000 = ₦20,000.

![Operating leverage at the 10,000-unit budget: profit is 60,000 naira at budget, about 100,000 naira after a 10 percent sales rise, and about 20,000 naira after a 10 percent sales fall, a degree of operating leverage of 6.67 swinging profit by about 67 percent either way](images/ee-27-dol-bars.svg)

The profit goes from ₦60,000 to **₦100,000** or down to **₦20,000**. That's ₦40,000 each way, about 67% of ₦60,000. A small push, a big stone.

## Your turn: a tailor's lever
<!-- bite: 1db01d60-7f08-414d-a81b-53ebb636bfa0 -->

A tailor makes 200 shirts a month, with a contribution of ₦1,500 each. The fixed cost is ₦200,000. Find the DOL, then say what happens to the profit if sales fall by 5%.

<details><summary>Check</summary>

Total contribution is 200 × 1,500 = ₦300,000. Profit is 300,000 − 200,000 = ₦100,000.

DOL is 300,000 ÷ 100,000 = **3**.

A fall of 5% in sales cuts the profit by about 3 × 5 = **15%**, which is ₦15,000.

</details>

## Common pitfalls
<!-- bite: 95191cbf-d009-4b99-a9aa-324cafe1ac25 -->

1. **Treating the whole selling cost as fixed.** Look for words such as "including ₦2 per unit". That part is variable.
2. **Sorting by the name.** "Labour" isn't always variable. The guard's salary doesn't change with output.
3. **Subtracting in different orders on top and below.** In the crossover formula, the fixed costs go machine − hand, and the variable costs go hand − machine. Both answers must be positive.
4. **Buying the machine because it's cheaper per unit.** Check if you'll ever reach the crossover.
5. **Using one DOL for ever.** It changes with the sales. Near break-even it's huge, because the profit is nearly zero.
6. **Thinking a high DOL is good news.** It's good only when sales rise.

## Limits: a quick look, not the full story
<!-- bite: b6ee1d95-e64b-4ad3-abf8-3b28a62a0138 -->

1. **The two-options method has no interest in it.** For long periods, use present worth. The lease or buy example in [[engineering-economics/12-comparing-alternatives-2|Comparing Alternatives 2]] does that.
2. **The split depends on the budget.** We used 10,000 units to take out the delivery. For another quantity, do it again.
3. **DOL is exact only while the price and the costs stay the same.**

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

Take a pen, a paper and a calculator for these.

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

You can sort a messy list of costs, compare two options, and say how sharply the profit moves. If you can explain why the shop with the big rent gains more **and** loses more, move on.

**Next:** [[engineering-economics/28-break-even-analysis-3|Break-Even Analysis 3]]. We've sold only one product so far. But a shop sells rice, beans, oil and more, each with its own contribution. What is one "unit" then?

## Related
<!-- bite: b1e68999-47fd-4f4c-9055-ce935ace972a -->

- [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]]: the formulas.
- [[engineering-economics/12-comparing-alternatives-2|Comparing Alternatives 2]]: lease or buy, with interest.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: e2ef57af-c7e7-44bb-aed3-e4ffc36bdc9c -->

Part 2 of 3 on break-even analysis.

**Level:** Beginner.

**Covers:** sorting fixed, variable and mixed costs, a full factory question, the crossover between two options, and operating leverage, with four worked examples.

**Source:** the author's own GEG 501 note, section 10. The two-options example keeps the shape of an engineering exam review question, with the dollars changed to naira. The margin of safety and the DOL of the factory were added here.
