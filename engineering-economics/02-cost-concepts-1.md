---
id: 7956b252-296c-4ce6-a8e1-374e8041a2ae
---

# Cost Concepts 1: The Types of Cost

**A cost is a resource you give up to achieve something.**

## Before you start
<!-- bite: 12b0082f-3721-4e9b-8361-76ec8c4da79e -->

You should have read [[engineering-economics/01-introduction-to-engineering-economics|Introduction to Engineering Economics]].

After this lesson you will be able to:

1. define fixed, variable, sunk, opportunity and incremental cost, with an example of each;
2. read the fixed and variable parts from a cost equation like y = 10 + 5x;
3. describe the other classifications: semi-variable, direct and indirect, product and period, relevant and irrelevant, and real cost;
4. tell an explicit cost from an implicit one, and find the accounting and economic profit.

## What cost concepts are
<!-- bite: ebc7375c-c00b-48ca-80c7-1e5d7610c2ec -->

You have already paid for a design, so should it decide what you build next? Every decision in engineering economics is a comparison of costs and benefits, so you need to know the types of cost.

Why sort them into types? Because not every cost should affect every decision. A fee you've already paid can't be got back whichever option you pick, so it shouldn't sway you. A cost that rises with every unit you make matters a lot when you're deciding how much to make. This lesson gives the types, and [[engineering-economics/03-cost-concepts-2|lesson 03]] puts numbers on them.

## Think of it like this
<!-- bite: 29013314-976a-446c-a5e2-f88888cdaabb -->

Think of a small food shop. Rent for the shop is the same whether ten customers come or a hundred — that part does not move. Rice and oil, though, are used up plate by plate: cook more plates, buy more ingredients. And money you already spent on last month's spoiled stock is gone whatever you cook today. Separating "stays the same", "grows with every plate" and "already gone" is exactly sorting costs into types.

**Where the analogy stops working.** Real costs are not always one or the other. An electricity bill mixes a fixed standing charge with a per-unit charge, and a cost that is fixed for a small decision can become variable if you scale the whole factory up. The questions in the picture below sort each cost for the decision in front of you, not for all time.

## Terms used in costs
<!-- bite: 0aff0d12-46eb-4289-8d14-ffcff5142ee9 -->

1. **Fixed cost**: This is a cost that stays the same whatever the output. Shop rent is the example: it is due whether you sell one plate or a hundred.
2. **Variable cost**: This is a cost that changes with the level of output. Ingredients are the example: more plates cooked means more rice bought.
3. **Sunk cost**: This is a cost already committed that cannot be recovered, such as a fee paid before work starts. Because it is gone either way, it should not affect the next decision.
4. **Opportunity cost**: This is the value of the next best alternative you give up. Money spent on one project cannot also be spent on another.
5. **Incremental cost**: This is the extra cost caused by one specific action, such as expanding production. It can include a new fixed cost like a machine bought for the expansion.
6. **Semi-variable (mixed) cost**: This is a cost with a fixed part and a variable part in one bill, like a phone bill with line rental plus charges for use.

## Basic cost concepts
<!-- bite: 011d8d29-95cb-4375-a58e-a43af4a6f4c8 -->

| Cost | Meaning | Example |
| --- | --- | --- |
| Fixed cost | Stays the same whatever the output | Rent, salary of permanent staff, insurance |
| Variable cost | Changes with the level of output or activity | Raw materials: build more bridges, buy more material |
| Sunk cost | Already committed and cannot be recovered, so it should not affect future decisions | A government fee paid before you build a refinery |
| Opportunity cost | The value of the next best alternative you give up | Money put in one project cannot be used in another |
| Incremental cost | The extra cost of one specific action | Expanding production, adopting a new technology |

## How the basic costs connect
<!-- bite: 0f17edac-9c46-445a-87cf-ad999f4d51c4 -->

A few connections between these:

- Because resources are scarce, every choice has an opportunity cost. That is why opportunity cost forces engineers to think about trade-offs. It is a concept, so you usually cannot put a figure on it.
- Variable cost can go up or down with output. Incremental cost deals only with the **increase** caused by a decision, and it can include a new fixed cost (for example buying a new machine to expand).
- Variable cost is tied to production only. Maintaining a car is not a variable cost of production.
- Sunk costs are ignored in comparisons because they are the same whichever option you pick. This comes back as "relevant cash flows only" when we compare alternatives in [[engineering-economics/11-comparing-alternatives-1|lesson 11]].

## The simple cost equation
<!-- bite: 666cd161-174d-45d8-b6db-ee39eb843919 -->

Total cost is the fixed cost plus the variable cost of every unit you make. In symbols:

$$\text{Total cost} = \text{fixed cost} + \text{variable cost per unit} \times \text{output}$$

For example y = 10 + 5x has a fixed cost of 10 (the intercept) and a variable cost of 5 per unit (the slope). Making 20 units costs 10 + 5 × 20 = 110. The 10 is there even if you make nothing.

Keep this straight line in your head. It comes back in break-even analysis ([[engineering-economics/26-break-even-analysis-1|lesson 26]]), where it meets a revenue line.

## Seeing the simple cost equation
<!-- bite: 1d64fb49-db3d-49a9-82f1-21e35e9e9e04 -->

![Total cost line for a fresh cost equation, fixed cost 8,000 naira plus 55 naira a unit: the line starts at 8,000 on the cost axis and reaches 16,250 naira at 150 units](images/ee-lonely02-costline.svg)

Read the equation as a picture: it leaves the axis at the fixed cost and climbs by the variable cost per unit — the same shape worked example 1 then reads off.

## Worked example 1: reading a cost equation
<!-- bite: ab8644c2-25f4-428a-91b0-f18d82f72353 -->

**Formula.** Total cost is the fixed cost plus the variable cost of every unit: $\text{Total cost} = \text{fixed cost} + \text{variable cost per unit} \times \text{output}$.

**Knowns:** $y = 10 + 5x$, so the fixed cost is $10$ (the number standing alone) and the variable cost is $5$ per unit. Output $x = 20$.

**Want:** $\text{Total cost at } x = 20 = ?$

**Put in the values:** $\text{Total cost} = 10 + 5 \times 20 = 10 + 100 = \mathbf{110}$.

## Seeing worked example 1
<!-- bite: e95309d7-d3e1-41cf-b79c-ea89e75d85b9 -->

![Total cost line for y equals 10 plus 5x: at zero output the total cost is the fixed cost 10, the line rises by 5 for every extra unit, and making 20 units costs 110](images/ee-02-cost-equation.svg)

The picture is the equation drawn: it leaves the cost axis at the fixed cost, $10$, and climbs $5$ with every unit. The marked point is worked example 1's answer.

## Worked example 2: making nothing still costs
<!-- bite: ff7ee38b-2118-4607-a807-39f6c483df47 -->

**Formula.** The same cost equation. **Knowns:** $y = 10 + 5x$ as before, but now $x = 0$. **Want:** $\text{Total cost at } x = 0 = ?$

**Put in the values:** $\text{Total cost} = 10 + 5 \times 0 = \mathbf{10}$. The $10$ fixed cost is there even if you make nothing — that is what "fixed" means. Dropping it at zero output is the slip this example exists to catch; look at the red point where the line meets the axis in the picture above.

## Worked example 3: money already gone does not vote
<!-- bite: b04dccaa-2e7d-4ebf-97fb-4584306e3323 -->

**Formula.** Sort each amount with three questions — already paid and unrecoverable? changes per unit? same however much you make? — then compare only the amounts that change with the decision.

**Knowns:** a firm has already paid ₦2,000,000 for a design. Finishing it needs ₦7,000,000 more; abandoning it costs a ₦1,000,000 penalty. **Want:** which future amount matters, and by how much do the two futures differ?

## Worked example 3 continued: only future money votes
<!-- bite: 06efd15c-78f1-4538-b613-c596fcddb6a0 -->

**Put in the values:** the ₦2,000,000 is sunk — spent in both futures, so it cannot vote. The futures differ by $7{,}000{,}000 - 1{,}000{,}000 = \mathbf{₦6{,}000{,}000}$ of future money. That ₦6,000,000, not the ₦2,000,000 already gone, is what the decision should weigh.

![Sorting a cost with three questions: if it is already paid and cannot be recovered it is a sunk cost to ignore, if it changes with each unit made it is a variable cost to count per unit, and if it is the same however much you make it is a fixed cost to count once per period](images/ee-02-cost-sorting.svg)

## Worked example 4: a bill with both parts in it
<!-- bite: e839a48d-feaa-420f-a250-9b3128014c9e -->

**Formula.** A semi-variable total is a fixed charge plus a per-unit charge times usage: $\text{Total} = \text{fixed charge} + \text{rate} \times \text{usage}$.

**Knowns:** standing charge ₦6,000 a month, ₦85 per kilowatt-hour, usage $240$ kilowatt-hours. **Want:** $\text{Total bill} = ?$

**Put in the values:** $\text{Total} = 6{,}000 + 85 \times 240 = 6{,}000 + 20{,}400 = \mathbf{₦26{,}400}$.

![Semi-variable electricity cost: a fixed standing charge of 6,000 naira plus 85 naira for every kilowatt-hour used, so 240 kilowatt-hours cost 26,400 naira; the line starts at 6,000 on the cost axis, not at zero](images/ee-02-semivariable.svg)

## Other cost classifications (from the textbook material)
<!-- bite: fafe1e3c-1031-4b76-beb4-d760f47ce6a0 -->

The textbook sorts costs in a few more ways. Each pair answers a different question.

- **Semi-variable (mixed) cost:** has a fixed part and a variable part. A phone bill is the usual example: a fixed line rental plus a charge for use. It moves in the same direction as output but not in direct proportion.
- **Direct and indirect cost:** direct costs can be traced to a product (raw materials, wages of the workers who make it). Indirect costs are shared overheads (factory manager's salary, rent, supervision, security, utilities, depreciation of machines).
- **Product and period cost:** product costs are tied to making the goods (direct materials, direct labour, variable factory overhead). Period costs are not tied to production, such as fixed costs for the period.

## Relevant, irrelevant and real cost
<!-- bite: 99160ae5-f171-4be4-a9d6-eb86319a7238 -->

- **Relevant and irrelevant cost:** relevant costs change with a decision (incremental costs, opportunity costs, out-of-pocket costs). Irrelevant costs will not change whatever you decide, so you ignore them.
- **Real cost:** the sacrifice society makes to produce something (the worker's effort, pollution, the saver's waiting), beyond the money paid. It is hard to measure, so money cost is used in practice.

Notice that sunk cost is the classic irrelevant cost: it's gone, whatever you choose.

## Explicit and implicit cost
<!-- bite: d08d3604-8c85-437e-b6e7-d64892fd5b57 -->

A tailor leaves a job that paid ₦150,000 a month and opens a shop. Every month customers pay ₦400,000. Rent is ₦50,000 and an assistant is paid ₦80,000. Is the shop doing well?

> **An explicit cost is money the business actually pays out to someone else.**

Here it is the rent and the assistant. It has a receipt and goes in the accounts.

> **An implicit cost is the value of something the owner already has and uses in the business, so no money is paid.**

Here it is the ₦150,000 salary the tailor gave up. Nobody sends a bill for it, but it is a real cost: the opportunity cost of the tailor's time.

So there are two profits:

1. **Accounting profit** takes off only the explicit costs: 400,000 − 50,000 − 80,000 = **₦270,000**.
2. **Economic profit** takes off the implicit costs too: 270,000 − 150,000 = **₦120,000**.

![The tailor's 400,000 naira of sales, twice. Accounting profit: 130,000 of explicit cost and 270,000 of profit. Economic profit: 130,000 of explicit cost, 150,000 of implicit cost and 120,000 of profit.](images/ecn451-two-profits.svg)

The shop beats the old job by ₦120,000 a month.

## Common pitfalls
<!-- bite: da876a3c-a49a-442e-9c6e-0520540d2acd -->

1. **Letting a sunk cost decide.** "We've already spent ₦2 million on this design, so we must finish it" is the trap. The ₦2 million is gone either way. Compare only what happens from now on.
2. **Calling every rising cost variable.** Variable cost is tied to production. A cost that rises because the car is getting old is not a variable cost of production.
3. **Confusing incremental with variable.** Incremental cost is the extra cost of one decision, and it can include a new fixed cost like a machine.

## Common pitfalls continued
<!-- bite: 1fa16e5a-04bf-4d88-b2b1-09551b6aa110 -->

4. **Treating opportunity cost as a bill to pay.** It is usually a concept, not a cash amount. Money locked in one project cannot be used in another — that trade-off matters even though no invoice arrives.
5. **Reading a semi-variable bill as purely fixed or purely variable.** Split it: the standing charge is there at zero use, and the per-unit part grows from there (worked example 4).
6. **Losing the fixed cost at zero output.** $10 + 5 \times 0$ is still $10$ (worked example 2). Fixed means fixed.

So we have the types. [[engineering-economics/03-cost-concepts-2|Lesson 03]] does the arithmetic: cost per unit, the cost of one more unit, and the cost sheet that builds a total cost up in layers.

## Limits: where the sorting stops being simple
<!-- bite: 147d3067-a656-4c3c-91fd-702e16840283 -->

- **Fixed or variable depends on the decision and its size.** Rent is fixed when you choose how much to cook this month; it becomes a variable, step-by-step cost if you decide how many shops to open. Sort costs for the decision in front of you.
- **The cost equation assumes a constant per-unit charge.** Real variable cost per unit can change with bulk buying or overtime rates. The straight line is a model, useful until the per-unit figure itself moves.
- **Some costs resist a figure.** Opportunity cost and real cost (the worker's effort, pollution, the saver's waiting) are real sacrifices, but they rarely come with an exact naira value, which is why money cost is used in practice.

## Check your understanding
<!-- bite: 21a58ac3-0efc-4755-8fdc-fb960287c8ad -->

Try each one before you open the answer.

1. <!-- q: mcq id="ac037070" -->
   A firm spent ₦3 million on a feasibility study last year. It is now choosing between two plant designs. How should the ₦3 million be treated?

   - [ ] As a fixed cost of both designs
   - [x] Ignored, because it is a sunk cost
   - [ ] As an opportunity cost
   - [ ] Added to whichever design is cheaper

   <details><summary>Answer</summary>

   Ignored. It is a sunk cost: already committed and not recoverable, and it is the same whichever design is chosen, so it cannot change the decision.

   </details>

2. <!-- q: gap id="9f1ab857" answers="25;8" -->
   A workshop's total cost is y = 25 + 8x, where x is the number of chairs made. Fill in the gaps. The fixed cost is ___ and the variable cost per chair is ___.

   <details><summary>Answer</summary>

   The fixed cost is 25 (the intercept) and the variable cost is 8 per chair (the slope).

   </details>

3. <!-- q: exact id="b14cb3aa" answer="345" -->
   A workshop's total cost is y = 25 + 8x, where x is the number of chairs made. What is the total cost of making 40 chairs?

   <details><summary>Answer</summary>

   25 + 8 × 40 = 25 + 320 = 345.

   </details>

4. <!-- q: mcq id="e94ccd49" -->
   A factory's electricity bill has a fixed monthly charge plus a charge for every kilowatt-hour used. What kind of cost is it?

   - [ ] Fixed cost
   - [ ] Sunk cost
   - [x] Semi-variable (mixed) cost
   - [ ] Opportunity cost

   <details><summary>Answer</summary>

   Semi-variable: a fixed part plus a variable part, like the phone bill example. It moves with use but not in direct proportion.

   </details>

5. <!-- q: mcq id="9751df9b" -->
   Which of these is an indirect cost of making bicycles?

   - [ ] Steel tubing for the frames
   - [ ] Wages of the welders who build the frames
   - [x] The factory security guard's salary
   - [ ] Tyres fitted to each bicycle

   <details><summary>Answer</summary>

   The security guard's salary. It is a shared overhead that can't be traced to one bicycle. The tubing, tyres and welders' wages are direct costs.

   </details>

6. <!-- q: open id="12ec1dc5" -->
   What is opportunity cost, and why does it force engineers to think about trade-offs?

   <details><summary>Answer</summary>

   Opportunity cost is the value of the next best alternative you give up. Because resources are scarce, money or effort used in one project cannot be used in another, so every choice has an opportunity cost. That makes engineers weigh what they lose by not choosing the other option, which is a trade-off. It is a concept, so it usually can't be given an exact figure.

   </details>

7. <!-- q: mcq id="f224515d" -->
   A woman runs a bakery in a building she owns. She could rent the building out for ₦200,000 a month. What kind of cost is that ₦200,000 to the bakery?

   - [ ] An explicit cost
   - [x] An implicit cost
   - [ ] A sunk cost
   - [ ] It is not a cost, because she pays nobody

   <details><summary>Answer</summary>

   An implicit cost. She pays no rent, so it isn't in the accounts, but she gives up ₦200,000 a month by using the building herself.

   </details>

8. <!-- q: open id="a5d5a50b" -->
   With an example of each, differentiate between explicit and implicit costs. (4 marks)

   <details><summary>Answer</summary>

   An **explicit cost** is money the business actually pays out to someone else, so it is in the accounts. Example: a farmer pays ₦60,000 for fertiliser.

   An **implicit cost** is the value of something the owner already has and uses in the business, so no money is paid and it is not in the accounts. Example: the farmer uses their own tractor, which they could have hired out for ₦90,000.

   Accounting profit takes off only explicit costs. Economic profit takes off both.

   </details>

## Check your understanding: worked problems
<!-- bite: cccab47c-9ebc-4b0d-86aa-b5add0c234f2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="5a498ec6" answer="12700" accept="12,700" -->
   A bakery's total cost is $y = 7000 + 95x$, where $x$ is the number of loaves made. What is the total cost of making 60 loaves, in naira?

   <details><summary>Answer</summary>

   Formula: $\text{Total} = \text{fixed} + \text{variable per unit} \times x$. Knowns: fixed $7{,}000$, variable $95$, $x = 60$. Put in the values: $7{,}000 + 95 \times 60 = 7{,}000 + 5{,}700 = \mathbf{12{,}700}$.

   </details>

2. <!-- q: exact id="74f61609" answer="15000" accept="15,000" -->
   A printer's total cost is $y = 15000 + 120x$, where $x$ is the number of copies printed. What is the total cost if it prints nothing at all, in naira?

   <details><summary>Answer</summary>

   $15{,}000 + 120 \times 0 = \mathbf{15{,}000}$. The fixed cost is there even at zero output — that is the slip this question checks.

   </details>

3. <!-- q: exact id="f77f4049" answer="16600" accept="16,600" -->
   A water bill has a fixed charge of ₦4,000 plus ₦70 for every kilolitre used. A factory uses 180 kilolitres in a month. What is the bill, in naira?

   <details><summary>Answer</summary>

   $\text{Total} = 4{,}000 + 70 \times 180 = 4{,}000 + 12{,}600 = \mathbf{16{,}600}$. It is semi-variable: a fixed part plus a per-unit part.

   </details>

4. <!-- q: mcq id="7454c25b" -->
   A town can spend its road budget on a borehole project or on solar streetlights, but not both. The town chooses the borehole. What has the borehole decision cost the town, in the language of this lesson?

   - [ ] The borehole's construction bill
   - [x] The opportunity cost: the streetlights given up
   - [ ] A sunk cost
   - [ ] The fixed cost of the town office

   <details><summary>Answer</summary>

   The opportunity cost — the value of the next best alternative given up. The borehole's own bill is its cash cost; what choosing it *costs* is everything the same resources could have done instead.

   </details>

5. <!-- q: exact id="341ac924" answer="150000" accept="150,000|₦150,000" -->
   A fish farm sells ₦900,000 of fish in a season. It pays ₦500,000 for feed and workers. The owner uses their own land, which could be rented out for ₦150,000, and gave up a job paying ₦100,000 for the season. What is the economic profit, in naira?

   <details><summary>Answer</summary>

   $\text{Economic profit} = \text{sales} - \text{explicit costs} - \text{implicit costs}$

   - Implicit costs = 150,000 + 100,000 = ₦250,000
   - 900,000 − 500,000 = ₦400,000, which is the accounting profit
   - 400,000 − 250,000 = **₦150,000**

   </details>

## Before moving on
<!-- bite: 07950c10-c09b-4af6-8a8d-729c048f0a28 -->

You can name and define the basic cost types, read fixed and variable cost from a cost equation, say which costs are relevant to a decision, and count the implicit costs that nobody sends a bill for. **Next:** [[engineering-economics/03-cost-concepts-2|Cost Concepts 2]]: average cost, marginal cost and the cost sheet.

## Related
<!-- bite: 400cd98a-49ba-4fd8-bd3c-31e5ce8b38a4 -->

- Previous: [[engineering-economics/01-introduction-to-engineering-economics|01 — Introduction to Engineering Economics]] — what the subject is and the seven decision steps.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: b314aee5-c2b6-405e-be01-b37963bc6212 -->

**Level:** Beginner. **Covers:** fixed, variable, sunk, opportunity and incremental cost, the cost equation, and the textbook's other classifications (semi-variable, direct and indirect, product and period, relevant and irrelevant, real cost), explicit and implicit cost with accounting and economic profit, in four formula-first worked examples (reading a cost equation, zero output, sunk money not voting, and splitting a semi-variable bill), each pictured, with pitfalls extended to six, a limits bite, and a worked-problems quiz.

**Where it sits:** part 1 of 2 on cost concepts.

**Source:** the author's own GEG 501 note, section 2.
