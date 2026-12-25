---
id: 2aa3ef98-3f35-4712-8667-2fbfccd5ebd7
---

# Inflation 2: Inflation and Tax

**Inflation can raise your tax without raising your real income.**

## Before you start
<!-- bite: 443156d6-5ece-4148-b28c-137928a22a40 -->

You should know nominal and real values from [[engineering-economics/09-inflation-1|Inflation 1]].

After this lesson you will be able to:

1. explain bracket creep and money illusion with a worked example;
2. explain how indexation of tax brackets fixes bracket creep;
3. show how inflation raises company tax through depreciation and FIFO inventory, and why firms prefer LIFO during inflation.

## What inflation does to tax
<!-- bite: 1c845971-5a63-4f1c-b88d-8efd78651fcc -->

Your pay went up, prices went up by the same amount, and somehow your tax went up too. How? Taxes are charged on **nominal** values, but your welfare depends on **real** values. So when prices and pay rise together, the tax rises too, even though you can't buy any more than before.

- If nominal income rises 12% and inflation is 10%, real income rises only about 2%.
- In a progressive tax system (higher income, higher tax), inflation pushes you into a higher bracket, you pay more tax, and your real disposable income falls. This is **bracket creep**.

We look at people first (bracket creep and indexation), then at companies (depreciation and inventory).

## Think of it like this
<!-- bite: 74f49176-aa65-4e03-a634-ba5a83b6955e -->

Every month you buy the same bag of rice, but each year the bag holds a little less grain while the price tag stays in the same place. Tax works the other way round: the taxman counts the price tag, not the grain. If your pay rises exactly with prices, you are buying the same smaller bag as before — yet the bigger price tag can push you into a tax bracket meant for people who genuinely buy more.

**Where the analogy stops working.** A bag of rice is one good; inflation moves every price by a different amount, and the tax bands are fixed in naira, not in bags. That fixing in nominal terms is precisely the mechanism: nothing real changed, but the nominal thresholds did not move.

## Terms used in inflation and tax
<!-- bite: 0cf78191-037a-4844-9643-21f42d73e7d2 -->

1. **Bracket creep**: This is inflation pushing a taxpayer into a higher tax bracket, or over a threshold, without any rise in real income, so more tax is paid on the same purchasing power.
2. **Money illusion**: This is mistaking a bigger nominal number for a real gain — feeling richer because income rose by the same percentage as prices.
3. **Indexation (of tax brackets)**: This is adjusting tax thresholds each year by a price index, usually the CPI, so brackets keep their real meaning.
4. **FIFO**: This means first in, first out — the oldest stock is sold first, so the oldest (cheapest, in inflation) cost is charged against today's revenue.
5. **LIFO**: This means last in, first out — the newest stock is sold first, so the newest (dearest, in inflation) cost is charged.
6. **Inventory holding gain**: This is also called a paper gain. It is the part of FIFO profit that comes only from old stock being charged at old prices against new revenue.

## Bracket creep: an example
<!-- bite: 585ee1b9-2f68-4df4-943b-9ce9f3895951 -->

**Example:** the tax threshold is ₦1,000,000 and your income is ₦950,000. After 10% inflation your income is 950,000 × 1.1 = ₦1,045,000, now over the threshold, yet your purchasing power has not changed.

Income rising by the same percentage as prices means no real gain. Mistaking the bigger number for a real gain is **money illusion**.

So the government collects more tax from you, and you're not one kobo richer.

## Worked example 1: bracket creep with fresh numbers
<!-- bite: 262ee5f0-c7d5-4478-90d8-ba6d53bcd4bb -->

**Formula.** Inflated income $=$ income $\times (1 + \text{inflation})$. Real income $=$ inflated income $\div (1 + \text{inflation})$.

**Knowns:** threshold ₦1,200,000; income ₦1,150,000; inflation $8\%$. **Want:** this year's income $=?$, and the real income $=?$

**Put in the values:** income $= 1{,}150{,}000 \times 1.08 = \mathbf{₦1{,}242{,}000}$ — now over the ₦1,200,000 threshold, so the higher bracket bites. Real income $= 1{,}242{,}000 \div 1.08 = \mathbf{₦1{,}150{,}000}$: exactly where it started. The tax rise is real; the income rise is not.

![Bracket creep without indexation: income of 1,150,000 naira rises by 8 percent inflation to 1,242,000 naira, crossing the unchanged tax threshold of 1,200,000 naira, even though dividing by 1.08 shows the real income is still exactly 1,150,000 naira](images/ee-10-bracket-creep.svg)

## Indexation of tax brackets
<!-- bite: 095b0a6f-0b73-4c0c-87e7-95f27303271c -->

**Indexation of tax brackets** fixes this by adjusting thresholds each year using a price index, usually the CPI. With 10% inflation, the ₦1,000,000 threshold becomes 1,000,000 × 1.1 = ₦1,100,000, so 10% tax applies up to ₦1,100,000 and 20% above it.

Now your ₦1,045,000 is still under the threshold, as it should be, since your real income hasn't changed.

Without indexation: brackets stay in nominal terms, inflation raises nominal wages even if real wages are unchanged, taxpayers cross thresholds because of inflation, government revenue rises automatically, and bracket creep occurs. Indexation is designed to solve exactly these problems.

## Worked example 2: indexation stops the creep
<!-- bite: 63aec673-f312-409f-bee9-81bf9841af68 -->

**Formula.** Indexed threshold $=$ threshold $\times (1 + \text{inflation})$.

**Knowns:** threshold ₦1,200,000, inflation $8\%$, income after inflation ₦1,242,000 from worked example 1. **Want:** the indexed threshold $=?$, and is the income over it?

**Put in the values:** indexed threshold $= 1{,}200{,}000 \times 1.08 = \mathbf{₦1{,}296{,}000}$. The ₦1,242,000 income is **under** the indexed threshold, so the taxpayer stays in the same bracket — correct, because real income never moved.

![Indexation moves the threshold with prices: the threshold of 1,200,000 naira becomes 1,296,000 naira after 8 percent inflation, safely above the inflated income of 1,242,000 naira, so no bracket creep occurs and the taxpayer stays in the same bracket as before](images/ee-10-indexation.svg)

## Inflation and company tax: depreciation
<!-- bite: c4f15be8-1d29-4dfd-abf2-2630f8022dd7 -->

Companies get a hidden tax rise too, through depreciation. (Depreciation, spreading an asset's cost over its life, has its own lessons from [[engineering-economics/15-depreciation-1|lesson 15]]. For now, it's a yearly amount a firm subtracts before tax.)

1. **Depreciation** is based on historical cost, not replacement cost. During inflation the allowance is understated in real terms.
2. So taxable profit is overstated.
3. So the effective tax rate goes up.

## Worked example 3: the hidden tax in a historical-cost allowance
<!-- bite: d98ea566-385c-4558-a317-5ca99259c894 -->

**Formula.** Yearly allowance on historical cost, and its tax saving $=$ allowance $\times$ tax rate. The same asset at today's replacement cost gives the allowance inflation has quietly shrunk.

**Knowns:** an asset bought years ago for ₦10,000,000, straight allowance ₦2,000,000 a year (previewing [[engineering-economics/16-depreciation-2|lesson 16]]); to replace it today costs ₦14,000,000, allowance ₦2,800,000; tax rate $30\%$. **Want:** tax saving allowed vs tax saving the replacement figure would give $=?$

## Worked example 3 continued: the ₦240,000 shortfall
<!-- bite: eb73db03-3ed6-49d1-a30a-78e081b6955f -->

**Put in the values:** historical saving $= 2{,}000{,}000 \times 0.30 = \mathbf{₦600{,}000}$ a year. Replacement-basis saving would be $2{,}800{,}000 \times 0.30 = ₦840{,}000$. The firm loses $840{,}000 - 600{,}000 = \mathbf{₦240{,}000}$ of tax saving every year — taxable profit overstated by the same ₦800,000 of missing allowance, purely because the allowance is frozen at historical prices.

![Yearly depreciation tax saving at 30 percent on an asset bought for 10,000,000 naira: on the historical cost the allowance is 2,000,000 naira saving 600,000 naira of tax, but on the replacement cost of 14,000,000 naira the allowance would be 2,800,000 naira saving 840,000 naira, so inflation hides 240,000 naira of tax saving a year](images/ee-10-depreciation-tax.svg)

## Inventory valuation: FIFO and LIFO
<!-- bite: 94cebcab-4e08-4156-906c-4e7ece97d4cb -->

The second route is how a firm values the stock it sells.

- **FIFO** means first in, first out: the oldest stock is sold first.
- **LIFO** means last in, first out: the newest stock is sold first.

When prices are rising, the oldest stock is the cheapest. So the method changes the cost the firm reports, and with it the profit and the tax.

## Worked example 4: FIFO in inflation
<!-- bite: c0abc109-ac07-4d2b-99a7-addeaa37595b -->

**Formula.** FIFO cost of goods sold $=$ oldest units first, at their purchase prices; profit $=$ revenue $-$ cost of goods sold.

**Knowns:** 100 units at ₦10, 100 at ₦12 and 100 at ₦14; sells 150 at ₦20, revenue ₦3,000. **Want:** FIFO cost and profit $=?$, and profit at today's replacement cost $=?$

## Worked example 4 continued: reading the two profits
<!-- bite: 3339175c-c54f-4607-9a5e-10220f928d7c -->

- FIFO cost of goods sold = (100 × 10) + (50 × 12) = ₦1,600. Profit = 3,000 − 1,600 = ₦1,400.
- Replacing the stock at today's price costs 150 × 14 = ₦2,100. Profit at current cost = 3,000 − 2,100 = ₦900.
- So FIFO overstates profit by ₦500. Why: FIFO uses old, low costs while revenue reflects today's higher prices.

![The lesson FIFO example: buying 100 units at 10, 100 at 12 and 100 at 14 naira and selling 150 at 20 naira, FIFO cost of goods sold is 1,600 naira for a profit of 1,400 naira, while at current replacement cost of 14 naira the profit is only 900 naira, so 500 naira is an inventory holding gain](images/ee-10-fifo-author.svg)

## Worked example 5: FIFO against LIFO on rising prices
<!-- bite: f4674c78-5d55-4eca-864a-eef5547699ca -->

**Formula.** FIFO charges oldest first, LIFO newest first; profit $=$ revenue $-$ cost of goods sold either way.

**Knowns:** buy 200 units at ₦40, then 200 at ₦55; sell 250 at ₦80, revenue ₦20,000. **Want:** FIFO profit $=?$, LIFO profit $=?$, and current-cost profit $=?$

## Worked example 5 continued: three profit figures
<!-- bite: a5de3541-2c21-429d-b1f6-dacbb04100b8 -->

**Put in the values:** FIFO cost $= 200 \times 40 + 50 \times 55 = 8{,}000 + 2{,}750 = ₦10{,}750$, profit $= \mathbf{₦9{,}250}$. LIFO cost $= 200 \times 55 + 50 \times 40 = 11{,}000 + 2{,}000 = ₦13{,}000$, profit $= \mathbf{₦7{,}000}$. At today's ₦55 the cost to replace those 250 units is ₦13,750, profit $= \mathbf{₦6{,}250}$. FIFO overstates real profit by $9{,}250 - 6{,}250 = ₦3{,}000$ of holding gain — and the firm pays tax on all ₦9,250.

![Profit on selling 250 units at 80 naira each, revenue 20,000 naira, under three cost measures: FIFO charges the oldest cheap stock for a profit of 9,250 naira, LIFO charges the newest stock for 7,000 naira, and current replacement cost gives the real profit of 6,250 naira, so FIFO overstates profit by 3,000 naira of inventory holding gain](images/ee-10-fifo.svg)

## The hidden tax increase
<!-- bite: 5bd7968d-92da-4f11-9b2c-dd0ea6b98c0e -->

Part of that ₦1,400 profit is only due to inflation, not real productive profit. It is called an **inventory holding gain** or paper gain.

Because accounting profit is higher, the firm pays more company tax although real profit did not rise. So **inflation + FIFO = a hidden tax increase**, and the reverse happens under LIFO. That is why firms prefer LIFO during inflation.

That finishes part 2: you can now move money through time and allow for inflation. Part 3 uses all of it to answer the question the course is for: which project should we pick?

## Common pitfalls
<!-- bite: 7b850c45-ab71-47d1-b52b-566e460f3cac -->

1. **Feeling richer on a nominal rise.** A $10\%$ raise in a $10\%$ inflation year buys exactly the same as before. Check the real figure before spending the imagined gain.
2. **Forgetting that thresholds are nominal too.** Brackets that are not indexed creep: the ₦1,242,000 income in worked example 1 crossed a threshold without any real rise.
3. **Indexing the income but not the threshold (or the reverse).** Indexation only works when the threshold moves with prices; moving one side alone recreates the creep.
4. **Charging FIFO costs at today's prices.** FIFO means the *old* prices: 100 at ₦10 before 50 at ₦12 in worked example 4. Mixing in the newest price destroys the method's meaning.
5. **Counting the holding gain as trading profit.** FIFO profit minus current-cost profit is paper gain from inflation; it is taxed, but it cannot be spent twice — the stock must be replaced at the new price.
6. **Inflating the depreciation allowance.** The allowance stays on historical cost. Inflating it in a forecast understates future tax and flatters the project ([[engineering-economics/18-depreciation-4|lesson 18]] returns to this).

## Limits: what these adjustments cannot fix
<!-- bite: fa5dd982-e564-43ce-ad64-6b647ca23e9b -->

- **Indexation uses one index for everyone.** CPI-indexed thresholds track the average basket, not your personal inflation. A worker whose rent rose faster than CPI still creeps a little.
- **Historical-cost depreciation is a convention, not a valuation.** It understates the allowance in real terms (worked example 3), and no FIFO/LIFO choice repairs that — it only changes which year's prices the inventory charge uses.
- **LIFO is a tax-era answer to an inflation problem, not a law of nature.** If prices fall, the preference reverses: FIFO then charges the dearest old stock and reports the lower profit. The method follows the price direction, not the firm.

## Check your understanding
<!-- bite: 4d80e10f-486b-48f1-a36c-7c2444d84246 -->

Try each one before you open the answer.

1. <!-- q: mcq id="895d4fd9" -->
   Your income rises from ₦800,000 to ₦880,000 in a year when prices also rise 10%. You feel richer and spend more. What is this called?

   - [ ] Bracket creep
   - [x] Money illusion
   - [ ] Indexation
   - [ ] An inventory holding gain

   <details><summary>Answer</summary>

   Money illusion: mistaking a bigger nominal number for a real gain. Income rose by the same percentage as prices, so there is no real gain.

   </details>

2. <!-- q: exact id="b67854a6" answer="2300000" accept="2,300,000|₦2,300,000" -->
   A tax threshold is ₦2,000,000 and inflation this year is 15%. With indexation of tax brackets, what is next year's threshold, in naira?

   <details><summary>Answer</summary>

   2,000,000 × 1.15 = ₦2,300,000.

   </details>

3. <!-- q: gap id="950e5b93" answers="16000;14000;2000" -->
   A shop buys 200 units at ₦50, then 200 units at ₦60. It sells 300 units at ₦100 each (revenue ₦30,000). Today's price to replace stock is ₦60. Fill in the gaps. FIFO cost of goods sold is ₦___, FIFO profit is ₦___, and FIFO overstates profit compared with current cost by ₦___.

   <details><summary>Answer</summary>

   - FIFO cost of goods sold = 200 × 50 + 100 × 60 = ₦16,000, so profit = 30,000 − 16,000 = ₦14,000.
   - At current cost: 300 × 60 = ₦18,000, so profit = ₦12,000.
   - FIFO overstates profit by 14,000 − 12,000 = ₦2,000, a paper gain.

   </details>

4. <!-- q: mcq id="57a3ce7a" -->
   During inflation, why is a firm's depreciation allowance understated in real terms?

   - [ ] Because depreciation is based on replacement cost
   - [x] Because depreciation is based on historical cost
   - [ ] Because depreciation is not tax-deductible
   - [ ] Because LIFO is used

   <details><summary>Answer</summary>

   Depreciation is based on historical cost, not replacement cost. So it is too small in real terms, taxable profit is overstated, and the effective tax rate goes up.

   </details>

5. <!-- q: open id="c8fcd473" -->
   Why do firms prefer LIFO to FIFO during inflation?

   <details><summary>Answer</summary>

   During inflation the oldest stock is the cheapest. FIFO charges that old, low cost against revenue at today's higher prices, so it reports a higher profit. Part of that profit is only an inventory holding (paper) gain caused by inflation, but the firm still pays company tax on it. LIFO charges the newest, dearer stock, so reported profit is closer to real profit and the firm pays less tax.

   </details>

## Check your understanding: worked problems
<!-- bite: 043aa7b8-33d4-48de-8125-726f8f013660 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="bd8a000a" answer="2800000" accept="2,800,000|₦2,800,000" -->
   A tax threshold is ₦2,500,000 and inflation this year is 12%. With indexation of tax brackets, what is next year's threshold, in naira?

   <details><summary>Answer</summary>

   $2{,}500{,}000 \times 1.12 = \mathbf{₦2{,}800{,}000}$.

   </details>

2. <!-- q: exact id="0947cae9" answer="3000" accept="3,000|₦3,000" -->
   A shop buys 300 units at ₦25, then 300 units at ₦35. It sells 400 units at ₦60 each. Today's price to replace stock is ₦35. By how much does FIFO overstate profit compared with current cost, in naira?

   <details><summary>Answer</summary>

   FIFO cost $= 300 \times 25 + 100 \times 35 = ₦11{,}000$. Current-cost charge $= 400 \times 35 = ₦14{,}000$. Overstatement $= 14{,}000 - 11{,}000 = \mathbf{₦3{,}000}$.

   </details>

3. <!-- q: exact id="af32f8d1" answer="640000" accept="640,000|₦640,000" -->
   A worker's income is ₦640,000. Prices rise 25% and the nominal income rises by the same 25% to ₦800,000. What is the real income, in original prices, in naira?

   <details><summary>Answer</summary>

   $\text{Real income} = 800{,}000 \div 1.25 = \mathbf{₦640{,}000}$ — unchanged, whatever the bigger number feels like.

   </details>

4. <!-- q: mcq id="ff8a19ff" -->
   Prices are rising. A firm wants its reported profit to be as close to real (current-cost) profit as possible, for tax reasons. Which stock method charges the newest, dearest cost against revenue?

   - [ ] FIFO
   - [x] LIFO
   - [ ] Indexation
   - [ ] Straight line depreciation

   <details><summary>Answer</summary>

   LIFO: last in, first out charges the newest stock, whose cost is closest to today's replacement cost, so reported profit is nearer real profit and tax is lower than under FIFO.

   </details>

## Before moving on
<!-- bite: be899c24-1db1-4983-a8a1-6160d0c632bc -->

You can explain bracket creep, money illusion and indexation, and show how depreciation and FIFO raise company tax during inflation. **Next:** [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]]: the ground rules, the MARR, and the present worth method.

## Related
<!-- bite: cf016ae4-c5c1-47ae-aafb-9f493046484b -->

- Previous: [[engineering-economics/09-inflation-1|09 — Inflation 1]] — inflation, real values and the Fisher equation this lesson taxes.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: 26612949-b66f-4a13-a280-c58cc6223ec5 -->

**Level:** Beginner. **Covers:** inflation and personal tax (bracket creep, money illusion, indexation), and inflation and company tax (depreciation and FIFO and LIFO inventory valuation), in five formula-first worked examples (fresh bracket creep and indexation cases, the historical-cost tax shortfall, the lesson FIFO example converted, and a fresh FIFO-versus-LIFO comparison), each pictured, with pitfalls and limits bites and a worked-problems quiz.

**Where it sits:** part 2 of 2 on inflation, and the end of part 2 (time value of money).

**Source:** the author's own GEG 501 note, section 5.
