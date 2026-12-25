---
id: 2b072286-26ea-4bcf-b1f8-f99cdb82f63e
---

# Break-Even Analysis 3: Several Products

**Multi-product break-even treats a fixed mix of products as a single bundle, and finds how many bundles cover the fixed cost.**

## Before you start
<!-- bite: db01e4df-a8ce-4fa4-9261-a1fd127dc974 -->

You should know contribution, the C/S ratio and the margin of safety from [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]].

After this lesson you will be able to:

1. find the break-even point for several products sold in a constant mix, in mixes, units and revenue;
2. find it a second way with the average C/S ratio, and work the margin of safety and target profit for a mix;
3. describe multi-product charts, and the limitations and advantages of CVP analysis.

## What multi-product break-even is
<!-- bite: b3841a10-e46f-462c-b4b3-b875ddbaee8f -->

If customers always buy five of one product for every one of another, what exactly is the "unit" at break-even? With one product, break-even = fixed cost ÷ contribution per unit. With two products there's a problem: whose contribution? Each product has its own.

The trick is the **mix**. If the firm always sells 5 units of M for every 1 unit of N, treat "5 M + 1 N" as one bundle, called a mix. A mix has one contribution, so the old formula works again with "mix" in place of "unit". This is assumption 3 of CVP from [[engineering-economics/26-break-even-analysis-1|lesson 26]]: the sales mix is constant.

## Think of it like this
<!-- bite: 54c217d1-6f46-4a95-a984-ee811b56443d -->

Mama Put sells a set plate — rice, meat and plantain in fixed amounts — for one dressed price. Nobody asks what break-even is for rice alone; the plate is the unit of sale. A constant sales mix works identically: "5 M + 1 N" is one plate, with one price and one contribution, and break-even counts plates before it counts anything else.

**Where the analogy stops working.** Real customers unbundle plates: they buy extra meat, skip plantain, change the mix daily. The whole method leans on the mix holding still (CVP assumption 3, [[engineering-economics/26-break-even-analysis-1|lesson 26]]) — and lesson 28's limits bite below is what happens when it does not.

## Terms used in multi-product break-even
<!-- bite: ded4d509-e730-4dd8-938d-9103377d8051 -->

1. **Sales mix**: This is the fixed proportion in which products sell, such as $5$ M to every $1$ N. CVP assumes it constant.
2. **Mix (bundle)**: This is one selling of the mix in its ratio — here $5\text{ M} + 1\text{ N}$ treated as a single unit.
3. **Contribution per mix**: This is the mix's total contribution, here $5 \times 4.06 + 10.50 = 30.80$. Break-even mixes $=$ fixed cost $\div$ contribution per mix.
4. **Average C/S ratio**: This is contribution per mix $\div$ revenue per mix, used to get break-even sales value directly: $\frac{\text{fixed}}{\text{average C/S}}$.
5. **Margin of safety (mix)**: This is budgeted sales minus break-even sales for the whole mix, in naira or percent.

## Worked example 1: two products in a mix
<!-- bite: bc15a297-5ef6-4d09-8567-b1b73d760b9d -->

**Formula.** $\text{Contribution per mix} = \sum (\text{mix qty} \times \text{unit contribution})$; $\text{BEP mixes} = \frac{\text{fixed cost}}{\text{contribution per mix}}$, rounded **up** to whole mixes.

**Knowns:** product M sells at $7$ with variable cost $2.94$; product N sells at $15$ with variable cost $4.50$; ratio $5$ M to $1$ N; fixed cost $36{,}000$. **Want:** contribution per mix, break-even mixes, units and revenue $=?$

**Put in the values:**

## Worked example 1 continued: contribution per mix
<!-- bite: f4478229-0e6c-4ed8-82ee-329af7288997 -->

1. Contribution per unit: M $= 7 - 2.94 = 4.06$, N $= 15 - 4.50 = 10.50$.
2. Contribution per mix $(5\text{ M} + 1\text{ N}) = 5 \times 4.06 + 10.50 = \mathbf{30.80}$.
3. Mixes to break even $= 36{,}000 \div 30.80 = 1{,}168.8 \to \mathbf{1{,}169}$ mixes (round up: $1{,}168$ mixes contribute only $35{,}974.40$, still short).
4. Units: $1{,}169 \times 5 = 5{,}845$ of M and $1{,}169$ of N.
5. Revenue $= 5{,}845 \times 7 + 1{,}169 \times 15 = 40{,}915 + 17{,}535 = \mathbf{58{,}450}$.

## Seeing worked example 1
<!-- bite: 3985d575-e918-4766-88b0-d00f4a65905b -->

![Contribution per mix for worked example 2: five units of M at contribution 4.06 give 20.30 and one unit of N at contribution 10.50 gives 10.50, totalling 30.80 per mix of 5 M plus 1 N against fixed cost 36,000](images/ee-28-mix-contrib.svg)

This is the exact question on the 2025/2026 exam paper (with N called A), so make sure you can do it without looking.

## Worked example 2: the same example by average C/S ratio
<!-- bite: a24e1a3e-f3a3-434b-b7bf-ba8a44c0e0f6 -->

**Formula.** $\text{Average C/S} = \frac{\text{contribution per mix}}{\text{revenue per mix}}$; $\text{BEP sales} = \frac{\text{fixed cost}}{\text{average C/S}}$.

**Knowns:** worked example 1's mix: contribution per mix $30.80$, $5\times7 + 15$ revenue per mix, fixed $36{,}000$. **Want:** BEP sales $=?$

**Put in the values:**

## Worked example 2 continued: dividing by revenue per mix
<!-- bite: 105d0b08-eeba-45c8-9fd3-691c401ada7a -->

- Revenue per mix $= 5 \times 7 + 15 = 50$.
- Average C/S ratio $= 30.80 \div 50 = 61.6\%$.
- Break-even sales $= 36{,}000 \div 0.616 = \mathbf{58{,}442}$ (58,441.56 before rounding).

![Break-even sales for worked example 2 by two methods: the mix method, rounding 1,168.8 mixes up to 1,169 whole mixes, gives revenue 58,450, while the average C/S ratio method gives 58,442, the small gap being rounding of whole mixes](images/ee-28-bep-methods.svg)

That matches, apart from rounding (the first method rounded 1,168.8 mixes up to 1,169).

## Worked example 3: margin of safety for several products
<!-- bite: 97c06eb0-4783-4c0d-8616-d19aa60960a3 -->

**Formula.** Mixes $= \frac{\text{fixed}}{\text{contribution per mix}}$; MOS $=$ budgeted $-$ break-even, in naira and $\%$.

**Knowns (example 4):** fixed cost $43{,}890$; W: price $8$, variable $3.80$ (contribution $4.20$); R: price $14$, variable $4.20$ (contribution $9.80$); ratio $5$ W to $6$ R; budgeted sales $74{,}400$. **Want:** mixes, break-even revenue, MOS $=?$

**Put in the values:**

## Worked example 3 continued: mixes to margin of safety
<!-- bite: 48bdb228-75cb-4287-9af0-24b458fae2b3 -->

1. Contribution per mix $= 5 \times 4.20 + 6 \times 9.80 = 21 + 58.80 = 79.80$.
2. Mixes $= 43{,}890 \div 79.80 = \mathbf{550}$.
3. Break-even units: $550 \times 5 = 2{,}750$ of W and $550 \times 6 = 3{,}300$ of R.
4. Break-even revenue $= 2{,}750 \times 8 + 3{,}300 \times 14 = 22{,}000 + 46{,}200 = \mathbf{68{,}200}$.
5. Margin of safety $= 74{,}400 - 68{,}200 = \mathbf{6{,}200}$, or $\frac{6{,}200}{74{,}400}\times100 = \mathbf{8.3\%}$ of budget — a thin cushion, and the chart below shows how thin.

## Seeing worked example 3
<!-- bite: df822da1-bd7a-45a5-8ec4-2048c1bcb3e2 -->

![Margin of safety for worked example 4: break-even revenue 68,200 against budgeted sales of 74,400, a margin of safety of 6,200 naira or 8.3 percent of budget](images/ee-28-mos-bars.svg)

## Worked example 4: target profit for several products
<!-- bite: be3c31a7-13da-4aee-a7c8-84f9803f28b1 -->

**Formula.** $\text{Mixes} = \frac{\text{fixed} + \text{target profit}}{\text{contribution per mix}}$.

**Knowns (example 5):** products F, G, H in ratio $2{:}1{:}3$; prices $22, 15, 19$; variable costs $16, 12, 13$; fixed cost $80{,}000$, target profit $52{,}000$. **Want:** mixes, units and sales revenue $=?$

**Put in the values:**

## Worked example 4 continued: mixes for the target
<!-- bite: 541716dc-e958-4d4d-abad-a9976a35bf2c -->

- Contribution per unit: F $= 6$, G $= 3$, H $= 6$.
- Contribution per mix $= 2 \times 6 + 1 \times 3 + 3 \times 6 = \mathbf{33}$.
- Mixes needed $= \frac{80{,}000 + 52{,}000}{33} = \mathbf{4{,}000}$.
- Units: F $8{,}000$, G $4{,}000$, H $12{,}000$. Sales revenue $= 176{,}000 + 60{,}000 + 228{,}000 = \mathbf{464{,}000}$.

## Seeing worked example 4
<!-- bite: 7f11edb4-cb31-4f6c-bd4e-1f0de1f9db8e -->

![Target-profit sales revenue for worked example 5: 4,000 mixes of 2 F, 1 G and 3 H give 8,000 F at 22, 4,000 G at 15 and 12,000 H at 19, revenues of 176,000, 60,000 and 228,000 totalling 464,000 to cover fixed cost 80,000 plus target profit 52,000](images/ee-28-target-stack.svg)

> **Watch out:** G's variable cost is 12 (contribution 3), not 19.

If the mix changes, the contribution per mix and the break-even point change too. A shift toward products with a lower contribution raises the break-even point and cuts profit.

## Worked example 5: the multi-product chart data
<!-- bite: e6adfa60-c248-4d9b-94df-742cbc6b2028 -->

With a constant mix you can draw one chart for the whole range in three ways: output in sales value, products plotted in sequence, or output as a percentage of forecast sales.

**Formula.** $\text{Overall C/S} = \frac{\text{budgeted revenue} - \text{budgeted variable cost}}{\text{budgeted revenue}}$; $\text{BEP sales} = \frac{\text{fixed}}{\text{overall C/S}}$.

## Worked example 5 continued: overall ratio and break-even
<!-- bite: 7029aa14-dd30-4fad-931c-5e7b35994625 -->

**Knowns:** X, Y, Z with budgeted revenue $58{,}000$, variable cost $37{,}000$, fixed cost $10{,}000$. **Want:** overall C/S, break-even sales, MOS $=?$

**Put in the values:** overall C/S $= \frac{58{,}000-37{,}000}{58{,}000} = \frac{21{,}000}{58{,}000} = \mathbf{36.21\%}$, so break-even sales $= \frac{10{,}000}{0.3621} = \mathbf{27{,}619}$ (about 27,500 if you round early) and MOS $= 58{,}000 - 27{,}619 = \mathbf{30{,}381}$.

## Seeing worked example 5
<!-- bite: c2840e2f-cd3f-430d-a637-8de2948b6329 -->

![Contribution-to-sales ratios in the multi-product chart data: X at 62.5 percent, Y at 33.3 percent and Z at 16.7 percent, plotted highest first so the overall break-even and each product segment can be read off](images/ee-28-cs-bars.svg)

A **multi-product P/V chart** plots products from left to right in order of C/S ratio (highest first), here X (62.5%), Y (33.3%), Z (16.7%). It shows the overall break-even point, which products to expand or drop, and the effect of price or volume changes.

## Common pitfalls
<!-- bite: a0b8e9e3-cd2d-4a4c-885c-a65a0c291263 -->

1. **Averaging contributions per unit instead of per mix.** Worked example 1's $30.80$ weights M by its $5$ in the mix. A plain average of $4.06$ and $10.50$ answers a mix nobody sells.
2. **Forgetting to round mixes up.** $1{,}168$ mixes contribute ₦35,974.40 — still ₦25.60 short of fixed cost. Whole mixes round **up** (worked example 1).
3. **Using one product's C/S for the whole firm.** The average C/S must be mix-weighted (worked example 2's $61.6\%$). A single product's ratio quietly assumes the mix is all that product.
4. **Computing MOS from mixes instead of sales.** MOS % is on *sales value* (worked example 3: $6{,}200/74{,}400$). Mix counts and naira gaps answer different questions.
5. **Adding target profit to revenue instead of to fixed cost in the numerator.** Mixes $= \frac{\text{fixed} + \text{target}}{\text{contribution per mix}}$ (worked example 4). Target profit rides with fixed cost, never with price.
6. **Assuming the mix survives a price change.** Changing one price changes both its contribution and (usually) the mix itself. Recompute the mix from the new ratio; do not just reprice the old bundle.

## Limitations of CVP analysis
<!-- bite: f58a5012-f45b-4b5a-a34c-eaf635d18f18 -->

- It assumes fixed cost stays the same in total and variable cost per unit stays the same. In reality fixed costs come in steps, and unit variable cost falls with economies of scale and later rises.
- It is valid only in the normal (relevant) range of output.
- It assumes the price is constant, but a higher volume may need a lower price.
- It assumes production equals sales, so changes in inventory are ignored.
- It treats estimates of cost as certain.

## Advantages of CVP analysis
<!-- bite: 296f1e6a-b8ad-494f-9790-a6364feb4880 -->

- Charts are easy for non-finance managers to understand.
- It shows profit or loss at any level of activity within the valid range.
- The break-even point and margin of safety give a feel for risk.

That finishes part 7. Notice that the limits keep saying "in reality, price falls when you sell more" and "costs change with scale". Part 8 explains why: demand, production and markets.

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

Work each one out on paper first, then type your answer.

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

You can find the break-even point of a product mix in mixes, units and revenue, use the average C/S ratio, work the margin of safety and target profit for a mix, and give CVP's limits and advantages. **Next:** [[engineering-economics/29-demand-1|Demand 1]]: what demand is and the law of demand.

## Related
<!-- bite: 4713304d-06d1-4ad3-a094-492ae134e22c -->

- Previous: [[engineering-economics/27-break-even-analysis-2|27 — Break-Even Analysis 2]] — single-product sorting and operating leverage these mixes extend.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: d5b4e267-9fa5-4f72-9575-5f912cd08cb6 -->

**Level:** Beginner. **Covers:** break-even for a constant product mix, the average C/S method, margin of safety and target profit for a mix, multi-product charts, and CVP's limits and advantages, in five formula-first worked examples (lecture example 2 by mixes and by C/S ratio, example 4's margin of safety, example 5's target profit, and the X/Y/Z chart data), each pictured, with a pitfalls bite and a worked-problems quiz.

**Where it sits:** part 3 of 3 on break-even analysis, and the end of part 7.

**Source:** the author's own GEG 501 note, section 10 (lecture 9), with a correction from section 15 of the note.
