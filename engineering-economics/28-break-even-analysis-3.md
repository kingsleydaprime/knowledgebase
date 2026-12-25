---
id: 2b072286-26ea-4bcf-b1f8-f99cdb82f63e
---

# Break-Even Analysis 3: Many Products

**When you sell many products, you can still find one break-even point, if you count baskets and not items.**

## Before you start
<!-- bite: db01e4df-a8ce-4fa4-9261-a1fd127dc974 -->

You should know the break-even formulas from [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]].

By the end of this lesson you can:

1. find the break-even point of a firm with two or more products;
2. do it by the mix method and by the average C/S ratio;
3. find the margin of safety and a target profit for many products;
4. read a multi-product P/V chart;
5. give the limits and the advantages of CVP analysis.

## What multi-product break-even is
<!-- bite: b3841a10-e46f-462c-b4b3-b875ddbaee8f -->

With one product, you divided the fixed cost by the contribution of one unit. Now a shop sells bread and cake. Bread gives ₦100, and cake gives ₦1,000. Which one do you divide by?

Neither. Look at how people buy. If for every 5 breads the shop sells 1 cake, then put 5 breads and 1 cake in a basket. That basket is your new "unit". Find the contribution of one basket, and use the old formula.

> **The sales mix is the proportion in which a firm sells its products, and multi-product break-even treats one set of that mix as a single unit.**

It works only if the proportion stays the same. That was one of the assumptions in [[engineering-economics/26-break-even-analysis-1|lesson 26]].

## Think of it like this
<!-- bite: 54c217d1-6f46-4a95-a984-ee811b56443d -->

A caterer sells a party pack: 1 drink, 1 meat pie and 2 pieces of chicken. She doesn't ask, "How many pieces of chicken must I sell to break even?" She asks, "How many **packs**?" When she knows the packs, she can find the chicken.

**Where the picture stops working.** The pack is sealed, so everybody buys the same thing. In a shop, customers choose, and the mix can change every week.

## Terms used in multi-product break-even
<!-- bite: ded4d509-e730-4dd8-938d-9103377d8051 -->

1. **Mix**: This is also known as a **bundle** or a **basket**. It is one set of products in their usual proportion, such as 5 M and 1 N.
2. **Contribution per mix**: This is all the contribution inside one basket.
3. **Revenue per mix**: This is the money from selling one basket.
4. **Average C/S ratio**: This is the contribution per mix divided by the revenue per mix.

## The method
<!-- bite: 9c3469a4-001c-4444-a0a2-9d7adce17100 -->

Follow these steps every time:

1. Find the contribution of one unit of each product.
2. Find the contribution of one mix.
3. Divide the fixed cost by it. That gives the number of mixes, rounded up.
4. Multiply back to get the units of each product.
5. Multiply by the prices to get the sales in naira.

## Worked example 1: products M and N
<!-- bite: bc15a297-5ef6-4d09-8567-b1b73d760b9d -->

This question came out in the 2025/2026 exam, with N called A.

**The question.** Product M sells at ₦7 and its variable cost is ₦2.94. Product N sells at ₦15 and its variable cost is ₦4.50. The firm sells 5 M for every 1 N. The fixed cost is ₦36,000. Find the break-even point in units and in naira.

**The formula.** $\text{BEP in mixes} = \dfrac{\text{fixed cost}}{\text{contribution per mix}}$

**Step 1.** M gives 7 − 2.94 = ₦4.06, and N gives 15 − 4.50 = ₦10.50.

**Step 2.**

$$\begin{aligned}
\text{Contribution per mix} &= 5 \times \text{M} + 1 \times \text{N} &&\text{put the values in} \\
\text{Contribution per mix} &= 5 \times 4.06 + 1 \times 10.50 &&\text{multiply} \\
\text{Contribution per mix} &= 20.30 + 10.50 &&\text{add} \\
\text{Contribution per mix} &= 30.80
\end{aligned}$$

![Contribution per mix: five units of M at contribution 4.06 give 20.30 and one unit of N at contribution 10.50 gives 10.50, totalling 30.80 per mix of 5 M plus 1 N against fixed cost 36,000](images/ee-28-mix-contrib.svg)

**Step 3.**

$$\begin{aligned}
\text{Mixes} &= \frac{\text{fixed cost}}{\text{contribution per mix}} &&\text{put the values in} \\
\text{Mixes} &= \frac{36{,}000}{30.80} &&\text{divide} \\
\text{Mixes} &= 1{,}168.83
\end{aligned}$$

Round up to **1,169 mixes**.

**Step 4.** M is 1,169 × 5 = **5,845 units**, and N is 1,169 × 1 = **1,169 units**.

**Step 5.**

$$\begin{aligned}
\text{Sales} &= \text{units of M} \times \text{price} + \text{units of N} \times \text{price} &&\text{put the values in} \\
\text{Sales} &= 5{,}845 \times 7 + 1{,}169 \times 15 &&\text{multiply} \\
\text{Sales} &= 40{,}915 + 17{,}535 &&\text{add} \\
\text{Sales} &= \mathbf{58{,}450}
\end{aligned}$$

## Worked example 2: the shorter way
<!-- bite: a24e1a3e-f3a3-434b-b7bf-ba8a44c0e0f6 -->

If the question asks only for the sales in naira, you don't need the units. Use the average C/S ratio.

**The question.** For the same firm, find the break-even sales in naira, using the C/S ratio.

**The formulas.** $\text{Average C/S ratio} = \dfrac{\text{contribution per mix}}{\text{revenue per mix}}$, then $\text{BEP in naira} = \dfrac{\text{fixed cost}}{\text{average C/S ratio}}$

$$\begin{aligned}
\text{Revenue per mix} &= 5 \times \text{price of M} + 1 \times \text{price of N} &&\text{put the values in} \\
\text{Revenue per mix} &= 5 \times 7 + 1 \times 15 &&\text{multiply} \\
\text{Revenue per mix} &= 35 + 15 &&\text{add} \\
\text{Revenue per mix} &= 50
\end{aligned}$$

$$\begin{aligned}
\text{C/S ratio} &= \frac{\text{contribution per mix}}{\text{revenue per mix}} &&\text{put the values in} \\
\text{C/S ratio} &= \frac{30.80}{50} &&\text{divide} \\
\text{C/S ratio} &= 0.616
\end{aligned}$$

$$\begin{aligned}
\text{BEP in naira} &= \frac{\text{fixed cost}}{\text{C/S ratio}} &&\text{put the values in} \\
\text{BEP in naira} &= \frac{36{,}000}{0.616} &&\text{divide} \\
\text{BEP in naira} &= \mathbf{58{,}441.56}
\end{aligned}$$

![Break-even sales by two methods: the mix method, rounding 1,168.8 mixes up to 1,169 whole mixes, gives revenue 58,450, while the average C/S ratio method gives 58,442, the small gap being rounding of whole mixes](images/ee-28-bep-methods.svg)

It was ₦58,450 before, and now it's ₦58,441.56. Neither is wrong. The first method rounded up to a whole basket. The second didn't.

## Worked example 3: the margin of safety
<!-- bite: 97c06eb0-4783-4c0d-8616-d19aa60960a3 -->

**The question.** W sells at ₦8 with a variable cost of ₦3.80. R sells at ₦14 with a variable cost of ₦4.20. The mix is 5 W to 6 R. The fixed cost is ₦43,890 and the budgeted sales are ₦74,400. Find the break-even sales and the margin of safety.

**The formulas.** $\text{BEP in mixes} = \dfrac{\text{fixed cost}}{\text{contribution per mix}}$ and $\text{MOS} = \text{budgeted sales} - \text{break-even sales}$

W gives 8 − 3.80 = ₦4.20, and R gives 14 − 4.20 = ₦9.80.

$$\begin{aligned}
\text{Contribution per mix} &= 5 \times 4.20 + 6 \times 9.80 &&\text{multiply} \\
\text{Contribution per mix} &= 21 + 58.80 &&\text{add} \\
\text{Contribution per mix} &= 79.80
\end{aligned}$$

$$\begin{aligned}
\text{Mixes} &= \frac{43{,}890}{79.80} &&\text{divide} \\
\text{Mixes} &= 550
\end{aligned}$$

The units are 550 × 5 = 2,750 of W and 550 × 6 = 3,300 of R.

$$\begin{aligned}
\text{Break-even sales} &= 2{,}750 \times 8 + 3{,}300 \times 14 &&\text{multiply} \\
\text{Break-even sales} &= 22{,}000 + 46{,}200 &&\text{add} \\
\text{Break-even sales} &= \mathbf{68{,}200}
\end{aligned}$$

$$\begin{aligned}
\text{MOS} &= \text{budgeted sales} - \text{break-even sales} &&\text{put the values in} \\
\text{MOS} &= 74{,}400 - 68{,}200 &&\text{subtract} \\
\text{MOS} &= \mathbf{6{,}200}
\end{aligned}$$

$$\begin{aligned}
\text{MOS as a percentage} &= \frac{6{,}200}{74{,}400} \times 100 &&\text{divide, then multiply} \\
\text{MOS as a percentage} &= \mathbf{8.3\%}
\end{aligned}$$

![Margin of safety: break-even revenue 68,200 against budgeted sales of 74,400, a margin of safety of 6,200 naira or 8.3 percent of budget](images/ee-28-mos-bars.svg)

Only **8.3%**. One bad month, and this firm is losing money.

## Worked example 4: a target profit with three products
<!-- bite: be3c31a7-13da-4aee-a7c8-84f9803f28b1 -->

**The question.** F, G and H are sold in the mix 2 : 1 : 3. Their prices are ₦22, ₦15 and ₦19, and their variable costs are ₦16, ₦12 and ₦13. The fixed cost is ₦80,000. What sales give a profit of ₦52,000?

**The formula.** $\text{Mixes} = \dfrac{\text{fixed cost} + \text{target profit}}{\text{contribution per mix}}$

The contributions are F: 22 − 16 = 6, G: 15 − 12 = 3 and H: 19 − 13 = 6.

$$\begin{aligned}
\text{Contribution per mix} &= 2 \times 6 + 1 \times 3 + 3 \times 6 &&\text{multiply} \\
\text{Contribution per mix} &= 12 + 3 + 18 &&\text{add} \\
\text{Contribution per mix} &= 33
\end{aligned}$$

$$\begin{aligned}
\text{Mixes} &= \frac{\text{fixed cost} + \text{target profit}}{\text{contribution per mix}} &&\text{put the values in} \\
\text{Mixes} &= \frac{80{,}000 + 52{,}000}{33} &&\text{add} \\
\text{Mixes} &= \frac{132{,}000}{33} &&\text{divide} \\
\text{Mixes} &= \mathbf{4{,}000}
\end{aligned}$$

| Product | Units | Price (₦) | Sales (₦) |
| --- | --- | --- | --- |
| F | 4,000 × 2 = 8,000 | 22 | 176,000 |
| G | 4,000 × 1 = 4,000 | 15 | 60,000 |
| H | 4,000 × 3 = 12,000 | 19 | 228,000 |
| **Total** | | | **464,000** |

![Target-profit sales revenue: 4,000 mixes of 2 F, 1 G and 3 H give 8,000 F at 22, 4,000 G at 15 and 12,000 H at 19, revenues of 176,000, 60,000 and 228,000 totalling 464,000 to cover fixed cost 80,000 plus target profit 52,000](images/ee-28-target-stack.svg)

The firm must sell **₦464,000**.

## If the mix changes
<!-- bite: 7464ca36-62ea-4c5f-a430-0680e307589b -->

Suppose customers of M and N begin to buy more M, which gives ₦4.06, and less N, which gives ₦10.50. The shop looks just as busy. But each basket now brings less, so you need more baskets to fill the same hole. **The break-even point goes up, and the profit falls.**

It works the other way too. That's why the seller always asks, "Won't you take a cold drink with that?" The drink has a better contribution.

## The multi-product P/V chart
<!-- bite: 651a9543-331a-49f5-8898-289a0d93c933 -->

A **P/V chart** shows the profit as the sales grow. With many products, you draw one after the other, starting from the one with the **highest C/S ratio**.

## Worked example 5: three products on one chart
<!-- bite: e6adfa60-c248-4d9b-94df-742cbc6b2028 -->

**The question.** Three products have these budgets. The fixed cost is ₦10,000. Find the overall C/S ratio and the break-even sales.

| Product | Sales (₦) | Contribution (₦) | C/S ratio |
| --- | --- | --- | --- |
| X | 16,000 | 10,000 | 62.5% |
| Y | 24,000 | 8,000 | 33.3% |
| Z | 18,000 | 3,000 | 16.7% |
| **Total** | **58,000** | **21,000** | |

**The formulas.** $\text{Overall C/S ratio} = \dfrac{\text{total contribution}}{\text{total sales}}$, then $\text{BEP in naira} = \dfrac{\text{fixed cost}}{\text{overall C/S ratio}}$

$$\begin{aligned}
\text{Overall C/S ratio} &= \frac{21{,}000}{58{,}000} &&\text{divide} \\
\text{Overall C/S ratio} &= \mathbf{0.36207}
\end{aligned}$$

$$\begin{aligned}
\text{BEP in naira} &= \frac{10{,}000}{0.36207} &&\text{divide} \\
\text{BEP in naira} &= \mathbf{27{,}619}
\end{aligned}$$

![P/V chart. Profit starts at a loss of 10 thousand naira. Selling X first brings it to zero at sales of 16 thousand, Y raises it to 8 and Z to 11 thousand at sales of 58 thousand. The dashed line of the normal mix crosses zero at 27.6 thousand](images/ees-28-pv.svg)

The dashed line is the whole firm, selling its normal mix. It crosses zero at about **₦27,600**. The solid line sells X first, then Y, then Z. The steepest part is X, so X earns the fastest, and Z is almost flat.

So the chart tells a manager which product to push (X), and which to think about again (Z).

## Limits and advantages of CVP analysis
<!-- bite: f58a5012-f45b-4b5a-a34c-eaf635d18f18 -->

The exam likes both lists.

**The limits:**

1. It says that the price stays the same. To sell more, you often reduce it.
2. It says that costs move in straight lines. Fixed costs jump, and big orders get discounts.
3. It says that everything you make is sold.
4. It says that the mix doesn't change.
5. It's true only near your normal level of output. This is called the **relevant range**.
6. It treats guesses as if they were certain.

**The advantages:**

1. It's simple, and people who don't know accounting can read the chart.
2. It shows the profit or loss at any level of sales.
3. The margin of safety shows how risky the business is.
4. It helps you decide on prices, on products and on machines.

## Common pitfalls
<!-- bite: a0b8e9e3-cd2d-4a4c-885c-a65a0c291263 -->

1. **Adding the contributions and forgetting the mix.** Multiply each one by its number in the basket first.
2. **Finding a separate break-even for each product.** They share one fixed cost.
3. **Averaging the C/S ratios.** (62.5 + 33.3 + 16.7) ÷ 3 is wrong, because the products don't sell equally. Use the totals.
4. **Stopping at the mixes.** The question usually wants the units or the naira.
5. **Rounding the units.** Round the **mixes** up, and then multiply.

## Check your understanding
<!-- bite: b807c121-1713-4655-a224-e93f4cfe13ec -->

Try each one before you open the answer.

1. <!-- q: exact id="1b132571" answer="20" -->
   Product P sells for ₦10 with variable cost ₦6. Product Q sells for ₦20 with variable cost ₦12. They sell in the ratio 3 P to 1 Q. What is the contribution per mix, in naira?

   <details><summary>Answer</summary>

   Contribution: P = 4, Q = 8. Per mix (3 P + 1 Q) = 3 × 4 + 8 = ₦20.

   </details>

2. <!-- q: gap id="ef1f6728" answers="1200|1,200;3600|3,600;1200|1,200;60000|60,000" -->
   Product P sells for ₦10 with variable cost ₦6. Product Q sells for ₦20 with variable cost ₦12. They sell in the ratio 3 P to 1 Q, and fixed cost is ₦24,000. Fill in the gaps. Break-even is ___ mixes, which is ___ units of P and ___ units of Q, and revenue of ₦___.

   <details><summary>Answer</summary>

   Contribution per mix = 20, so mixes = 24,000 ÷ 20 = 1,200. Units: P = 3 × 1,200 = 3,600, Q = 1,200. Revenue = 3,600 × 10 + 1,200 × 20 = 36,000 + 24,000 = ₦60,000.

   </details>

3. <!-- q: exact id="5308a1ba" answer="0.4" accept="40%|40" -->
   Product P sells for ₦10 with variable cost ₦6. Product Q sells for ₦20 with variable cost ₦12. They sell in the ratio 3 P to 1 Q. What is the average C/S ratio of the mix, as a decimal?

   <details><summary>Answer</summary>

   Contribution per mix = 20. Revenue per mix = 3 × 10 + 20 = 50. C/S = 20 ÷ 50 = 0.4, or 40%.

   </details>

4. <!-- q: exact id="78f8cef9" answer="20" accept="20%" -->
   A two-product firm's break-even revenue is ₦60,000 and its budgeted revenue is ₦75,000. What is its margin of safety as a percentage of budgeted revenue?

   <details><summary>Answer</summary>

   MOS = 75,000 − 60,000 = ₦15,000. MOS % = 15,000 ÷ 75,000 × 100 = 20%.

   </details>

5. <!-- q: mcq id="8b578308" -->
   A firm sells a high-contribution product and a low-contribution product in a fixed mix. Customers start buying more of the low-contribution product. What happens to the break-even point?

   - [x] It rises
   - [ ] It falls
   - [ ] It stays the same, because fixed cost hasn't changed

   <details><summary>Answer</summary>

   It rises. The contribution per mix falls, so more sales are needed to cover the same fixed cost, and profit falls.

   </details>

6. <!-- q: open id="a19dc9b6" -->
   Give three limitations of cost-volume-profit analysis.

   <details><summary>Answer</summary>

   Any three of: it assumes fixed cost is constant in total and variable cost per unit is constant, though fixed costs come in steps and unit variable cost changes with scale; it is valid only in the relevant range of output; it assumes a constant price, though higher volume may need a lower price; it assumes production equals sales, ignoring inventory changes; it treats cost estimates as certain; for several products it assumes a constant sales mix.

   </details>

## Check your understanding: worked problems
<!-- bite: 5970b36a-1380-4ccb-b965-f7d8fdddf7e8 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="f7b1a7aa" answer="31" accept="₦31" -->
   Product A sells for ₦14 with variable cost ₦9. Product B sells for ₦19 with variable cost ₦12. They sell in the ratio $2$ A to $3$ B. What is the contribution per mix, in naira?

   <details><summary>Answer</summary>

   Contributions: A $= 14-9 = 5$, B $= 19-12 = 7$. Per mix $= 2 \times 5 + 3 \times 7 = \mathbf{₦31}$.

   </details>

2. <!-- q: exact id="c4434794" answer="2000" accept="2,000 mixes" -->
   Product A sells for ₦14 with variable cost ₦9. Product B sells for ₦19 with variable cost ₦12. They sell in the ratio $2$ A to $3$ B, and fixed cost is ₦62,000. How many mixes are needed to break even?

   <details><summary>Answer</summary>

   Contribution per mix $= ₦31$ (from the figures above), so mixes $= \frac{62{,}000}{31} = \mathbf{2{,}000}$ mixes.

   </details>

3. <!-- q: exact id="a9bb5f42" answer="3000" accept="3,000 mixes" -->
   Product A sells for ₦14 with variable cost ₦9. Product B sells for ₦19 with variable cost ₦12. They sell in the ratio $2$ A to $3$ B. Fixed cost is ₦62,000 and the target profit is ₦31,000. How many mixes are needed?

   <details><summary>Answer</summary>

   Contribution per mix $= ₦31$, so mixes $= \frac{62{,}000 + 31{,}000}{31} = \mathbf{3{,}000}$ mixes.

   </details>

## Before moving on
<!-- bite: a58bd26e-f8aa-461f-95e1-2da01cc51ceb -->

You can find one break-even point for a whole shop. If you can explain why the seller offers you a cold drink, move on.

**Next:** [[engineering-economics/29-demand-1|Demand 1]]. In all three lessons we said, "The price stays the same, and people will buy." But will they? What happens to your customers when you add ₦10 to the price?

## Related
<!-- bite: 4713304d-06d1-4ad3-a094-492ae134e22c -->

- [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]]: one product, and the assumptions.
- [[engineering-economics/27-break-even-analysis-2|Break-Even Analysis 2]]: sorting costs, and operating leverage.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: d5b4e267-9fa5-4f72-9575-5f912cd08cb6 -->

Part 3 of 3 on break-even analysis.

**Level:** Beginner.

**Covers:** the sales mix, break-even by mixes and by the average C/S ratio, the margin of safety, a target profit, the multi-product P/V chart, and the limits and advantages of CVP analysis, with five worked examples.

**Source:** the author's own GEG 501 note, section 10, with a correction from section 15. In worked example 5, the note gives the totals and the three ratios. The sales of each product were worked out here to match them.
