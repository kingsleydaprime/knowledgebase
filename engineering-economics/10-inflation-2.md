---
id: 2aa3ef98-3f35-4712-8667-2fbfccd5ebd7
---

# Inflation 2: Inflation and Tax

**You can pay more tax this year even though you can't buy one extra cup of rice.**

## Before you start
<!-- bite: 443156d6-5ece-4148-b28c-137928a22a40 -->

You should know real and nominal values from [[engineering-economics/09-inflation-1|Inflation 1]].

By the end of this lesson you can:

1. explain bracket creep and money illusion;
2. show how indexation of tax brackets stops the creep;
3. show how inflation raises a company's tax through depreciation;
4. find a company's profit with FIFO and with LIFO, and say which one gives less tax when prices rise.

## What inflation does to tax
<!-- bite: 1c845971-5a63-4f1c-b88d-8efd78651fcc -->

Your salary went up by 10%. You're dancing. Then you enter the market, and everything there also went up by 10%. So you can buy exactly what you bought last year.

Now the tax man comes. He doesn't look at what your money can buy. He looks at the number on your payslip, and that number is bigger. So he takes more.

That's the whole problem: **tax is charged on nominal values, but we live on real values.**

It happens to people through their salaries. It also happens to companies, through their machines and the goods in their store. We'll take people first.

## Think of it like this
<!-- bite: 74f49176-aa65-4e03-a634-ba5a83b6955e -->

A small bus takes children free if they are below 1.2 metres. The conductor uses a mark on the door.

One day, somebody lifts the floor of the bus by 10 centimetres. The children didn't grow. But now many of them reach the mark, and they must pay.

Inflation lifts the floor. The mark on the door is the tax threshold. To be fair, you must lift the mark too.

**Where the picture stops working.** The floor lifts everybody by the same amount. Inflation doesn't: some salaries rise with prices, and others don't move at all.

## Terms used in inflation and tax
<!-- bite: 0cf78191-037a-4844-9643-21f42d73e7d2 -->

1. **Tax threshold**: This is an income level where a higher tax rate begins.
2. **Tax bracket**: This is the range of income between two thresholds, with its own tax rate.
3. **Progressive tax**: This is a tax with higher rates for higher incomes.
4. **Bracket creep**: This is when inflation pushes your income into a higher bracket although you're not richer.
5. **Money illusion**: This is feeling richer because the number is bigger, when your money buys the same.
6. **Indexation**: This is raising the thresholds each year by the rate of inflation.

## Bracket creep
<!-- bite: 585ee1b9-2f68-4df4-943b-9ce9f3895951 -->

Suppose that income up to ₦1,000,000 is taxed at 10%, and everything above it at 20%. You earn ₦950,000, so you're below the line.

Prices rise by 10%, and so does your salary. Now you earn 950,000 × 1.10 = ₦1,045,000. You've crossed the line, and ₦45,000 of your money is now taxed at 20%.

You crept into a higher bracket like a person walking in their sleep. You did nothing. That's why it's called a creep.

> **Bracket creep is the movement of taxpayers into higher tax brackets because inflation raises their nominal income, while their real income has not risen.**

The government collects more, and it never announced a new tax.

## Worked example 1: is she really richer?
<!-- bite: 262ee5f0-c7d5-4478-90d8-ba6d53bcd4bb -->

**The question.** The tax threshold is ₦1,200,000. A nurse earns ₦1,150,000. Prices rise by 8%, and so does her salary. Does she cross the threshold? What is her new salary worth in last year's prices?

**The formulas.** $\text{New income} = \text{income} \times (1 + f)$, then $\text{Real income} = \dfrac{\text{new income}}{1 + f}$

**What we know:** income = ₦1,150,000, $f$ = 0.08. **What we want:** the new income and the real income = ?

$$\begin{aligned}
\text{New income} &= \text{income} \times (1 + f) &&\text{put the values in} \\
\text{New income} &= 1{,}150{,}000 \times 1.08 &&\text{multiply} \\
\text{New income} &= \mathbf{1{,}242{,}000}
\end{aligned}$$

$$\begin{aligned}
\text{Real income} &= \frac{\text{new income}}{1 + f} &&\text{put the values in} \\
\text{Real income} &= \frac{1{,}242{,}000}{1.08} &&\text{divide} \\
\text{Real income} &= \mathbf{1{,}150{,}000}
\end{aligned}$$

![Bracket creep without indexation: income of 1,150,000 naira rises by 8 percent inflation to 1,242,000 naira, crossing the unchanged tax threshold of 1,200,000 naira, even though dividing by 1.08 shows the real income is still exactly 1,150,000 naira](images/ee-10-bracket-creep.svg)

She **crosses** the threshold, because 1,242,000 is more than 1,200,000. But in last year's prices she earns exactly what she earned before. If she feels richer, that's **money illusion**.

## Indexation: lift the mark too
<!-- bite: 095b0a6f-0b73-4c0c-87e7-95f27303271c -->

The solution is simple. If prices rise by 8%, raise the threshold by 8%.

$$\text{New threshold} = \text{old threshold} \times (1 + f)$$

> **Indexation of tax brackets is the yearly adjustment of tax thresholds by a price index, so that inflation alone can't push people into a higher bracket.**

A **price index** is a number that shows how much prices have risen, such as the consumer price index (CPI).

If a government doesn't index, then each year:

1. salaries rise with prices;
2. more people cross the old thresholds;
3. they pay more tax with the same real income;
4. the government's income rises without any new law.

## Worked example 2: the same nurse, with indexation
<!-- bite: 63aec673-f312-409f-bee9-81bf9841af68 -->

**The question.** The threshold is ₦1,200,000 and prices rise by 8%. The nurse now earns ₦1,242,000. If the brackets are indexed, does she cross?

**The formula.** $\text{New threshold} = \text{old threshold} \times (1 + f)$

**What we know:** old threshold = ₦1,200,000, $f$ = 0.08. **What we want:** the new threshold = ?

$$\begin{aligned}
\text{New threshold} &= \text{old threshold} \times (1 + f) &&\text{put the values in} \\
\text{New threshold} &= 1{,}200{,}000 \times 1.08 &&\text{multiply} \\
\text{New threshold} &= \mathbf{1{,}296{,}000}
\end{aligned}$$

![Indexation moves the threshold with prices: the threshold of 1,200,000 naira becomes 1,296,000 naira after 8 percent inflation, safely above the inflated income of 1,242,000 naira, so no bracket creep occurs and the taxpayer stays in the same bracket as before](images/ee-10-indexation.svg)

₦1,242,000 is less than ₦1,296,000, so she stays where she was. That's correct, because her real income never moved.

## Companies feel it too: depreciation
<!-- bite: c4f15be8-1d29-4dfd-abf2-2630f8022dd7 -->

Now a company. Each year it deducts depreciation from its profit before tax. (Depreciation spreads the price of a machine over the years it is used. It has its own lessons, from [[engineering-economics/15-depreciation-1|lesson 15]]. For now, it's an amount that makes your tax smaller.)

But depreciation comes from the **old** price, the one the company paid years ago. This is the **historical cost**. When prices rise, the machine costs more to replace, but the depreciation doesn't grow. So:

1. the depreciation is too small for today's prices;
2. the profit looks bigger than it really is;
3. the company pays more tax than it should.

## Worked example 3: tax saving that didn't grow
<!-- bite: d98ea566-385c-4558-a317-5ca99259c894 -->

**The question.** A company bought a machine for ₦10,000,000 and deducts ₦2,000,000 a year. Today the same machine costs ₦14,000,000, which would give ₦2,800,000 a year. The tax rate is 30%. How much more tax does it pay each year because of the old price?

**The formula.** $\text{Tax saving} = \text{depreciation} \times \text{tax rate}$

**What we know:** ₦2,000,000 allowed, ₦2,800,000 at today's price, tax rate = 0.30. **What we want:** the difference in tax = ?

$$\begin{aligned}
\text{Saving allowed} &= \text{depreciation} \times \text{tax rate} &&\text{put the values in} \\
\text{Saving allowed} &= 2{,}000{,}000 \times 0.30 &&\text{multiply} \\
\text{Saving allowed} &= 600{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Saving at today's price} &= \text{depreciation} \times \text{tax rate} &&\text{put the values in} \\
\text{Saving at today's price} &= 2{,}800{,}000 \times 0.30 &&\text{multiply} \\
\text{Saving at today's price} &= 840{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Extra tax} &= \text{saving at today's price} - \text{saving allowed} &&\text{put the values in} \\
\text{Extra tax} &= 840{,}000 - 600{,}000 &&\text{subtract} \\
\text{Extra tax} &= \mathbf{240{,}000}
\end{aligned}$$

![Yearly depreciation tax saving at 30 percent on an asset bought for 10,000,000 naira: on the historical cost the allowance is 2,000,000 naira saving 600,000 naira of tax, but on the replacement cost of 14,000,000 naira the allowance would be 2,800,000 naira saving 840,000 naira, so inflation hides 240,000 naira of tax saving a year](images/ee-10-depreciation-tax.svg)

It pays **₦240,000** more, every year. Nobody raised the tax rate.

## Old stock and new prices: FIFO and LIFO
<!-- bite: 94cebcab-4e08-4156-906c-4e7ece97d4cb -->

A shop bought cartons of indomie at three different prices this year. Today it sells one carton. Which price does it write down as the cost?

1. **FIFO** means **first in, first out**. Use the oldest price first.
2. **LIFO** means **last in, first out**. Use the newest price first.

It isn't about which carton leaves the shelf. It's only about which **price** goes into the books.

When prices are rising, the oldest price is the lowest. So FIFO gives a low cost, a high profit and a high tax. LIFO gives a higher cost, a lower profit and a lower tax.

The formulas are the same for both:

$$\text{Profit} = \text{sales} - \text{cost of goods sold}$$

**Cost of goods sold (COGS)** is what you paid for the goods that you sold.

## Worked example 4: profit made of air
<!-- bite: c0abc109-ac07-4d2b-99a7-addeaa37595b -->

**The question.** A shop buys 100 units at ₦10, then 100 at ₦12, then 100 at ₦14. It sells 150 units at ₦20. Find the FIFO profit. Then find the profit if it must replace the goods at today's ₦14.

**What we know:** sales are 150 × 20 = ₦3,000. **What we want:** the two profits = ?

**FIFO.** Take the oldest first: 100 at ₦10, then the other 50 at ₦12.

$$\begin{aligned}
\text{Cost} &= \text{oldest units} \times \text{their price} + \text{next units} \times \text{their price} &&\text{put the values in} \\
\text{Cost} &= 100 \times 10 + 50 \times 12 &&\text{multiply} \\
\text{Cost} &= 1{,}000 + 600 &&\text{add} \\
\text{Cost} &= 1{,}600
\end{aligned}$$

$$\begin{aligned}
\text{Profit} &= \text{sales} - \text{cost} &&\text{put the values in} \\
\text{Profit} &= 3{,}000 - 1{,}600 &&\text{subtract} \\
\text{Profit} &= \mathbf{1{,}400}
\end{aligned}$$

**At today's price.** To fill the shelf again, 150 units cost 150 × 14 = ₦2,100.

$$\begin{aligned}
\text{Profit} &= \text{sales} - \text{cost} &&\text{put the values in} \\
\text{Profit} &= 3{,}000 - 2{,}100 &&\text{subtract} \\
\text{Profit} &= \mathbf{900}
\end{aligned}$$

![The lesson FIFO example: buying 100 units at 10, 100 at 12 and 100 at 14 naira and selling 150 at 20 naira, FIFO cost of goods sold is 1,600 naira for a profit of 1,400 naira, while at current replacement cost of 14 naira the profit is only 900 naira, so 500 naira is an inventory holding gain](images/ee-10-fifo-author.svg)

FIFO says ₦1,400, but only ₦900 is left after filling the shelf. The other 1,400 − 900 = **₦500** came only from rising prices. It's called an **inventory holding gain**, or a paper gain. **Inventory** means the goods in your store.

And the company pays tax on all ₦1,400!

## Worked example 5: FIFO against LIFO
<!-- bite: f4674c78-5d55-4eca-864a-eef5547699ca -->

**The question.** A shop buys 200 units at ₦40, then 200 at ₦55. It sells 250 at ₦80. The tax rate is 30%. Find the profit by FIFO and by LIFO, and the difference in tax.

**What we know:** sales are 250 × 80 = ₦20,000. **What we want:** two profits, and the difference in tax = ?

**FIFO:** 200 at ₦40, then 50 at ₦55.

$$\begin{aligned}
\text{Profit} &= \text{sales} - \text{cost} &&\text{put the values in} \\
\text{Profit} &= 20{,}000 - (200 \times 40 + 50 \times 55) &&\text{multiply} \\
\text{Profit} &= 20{,}000 - (8{,}000 + 2{,}750) &&\text{add} \\
\text{Profit} &= 20{,}000 - 10{,}750 &&\text{subtract} \\
\text{Profit} &= \mathbf{9{,}250}
\end{aligned}$$

**LIFO:** 200 at ₦55, then 50 at ₦40.

$$\begin{aligned}
\text{Profit} &= \text{sales} - \text{cost} &&\text{put the values in} \\
\text{Profit} &= 20{,}000 - (200 \times 55 + 50 \times 40) &&\text{multiply} \\
\text{Profit} &= 20{,}000 - (11{,}000 + 2{,}000) &&\text{add} \\
\text{Profit} &= 20{,}000 - 13{,}000 &&\text{subtract} \\
\text{Profit} &= \mathbf{7{,}000}
\end{aligned}$$

**The tax:**

$$\begin{aligned}
\text{Difference in tax} &= (\text{FIFO profit} - \text{LIFO profit}) \times \text{tax rate} &&\text{put the values in} \\
\text{Difference in tax} &= (9{,}250 - 7{,}000) \times 0.30 &&\text{subtract} \\
\text{Difference in tax} &= 2{,}250 \times 0.30 &&\text{multiply} \\
\text{Difference in tax} &= \mathbf{675}
\end{aligned}$$

![Profit on selling 250 units at 80 naira each, revenue 20,000 naira, under three cost measures: FIFO charges the oldest cheap stock for a profit of 9,250 naira, LIFO charges the newest stock for 7,000 naira, and current replacement cost gives the real profit of 6,250 naira, so FIFO overstates profit by 3,000 naira of inventory holding gain](images/ee-10-fifo.svg)

The same shop, the same goods, the same customers. But with FIFO it pays **₦675** more tax. That's why firms prefer LIFO when prices are rising.

## The hidden tax increase
<!-- bite: 5bd7968d-92da-4f11-9b2c-dd0ea6b98c0e -->

Put the three together:

1. **People** pay more, because the brackets don't move.
2. **Companies** pay more, because depreciation uses the old price.
3. **Companies** pay more, because FIFO makes the profit look bigger.

In each one, the tax rate stayed the same and the real income didn't rise. That's why inflation is sometimes called a hidden tax.

## Common pitfalls
<!-- bite: 7b850c45-ab71-47d1-b52b-566e460f3cac -->

1. **Feeling richer after a 10% rise in a year of 10% inflation.** Divide by $1 + f$ and look again.
2. **Subtracting the inflation from the income.** To find the real income, divide by $1 + f$.
3. **Using the newest price for FIFO.** First in means the **oldest** price.
4. **Finding the cost of all the goods you bought.** Only count the ones you **sold**.
5. **Raising the depreciation with prices.** The law keeps it at the old price. That's exactly the problem.
6. **Saying LIFO always gives less tax.** Only when prices are rising. If prices fall, it's the opposite.

## Limits: what these ideas can't fix
<!-- bite: fa5dd982-e564-43ce-ad64-6b647ca23e9b -->

1. **One index for everybody isn't perfect.** If your rent rises faster than the average price, indexation doesn't help you fully.
2. **LIFO is not allowed everywhere.** The international accounting rules (IFRS), which Nigeria also uses, don't permit it. The United States does. In an exam, you still explain why firms would prefer it.
3. **The tax rates here are made up.** Real tax laws have more brackets, and they change.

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

Take a pen, a paper and a calculator for these.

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
   A worker's income rises from ₦640,000 to ₦800,000 in a year when prices rise by 25%. What is the new income worth in last year's prices, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Real income} &= \frac{\text{new income}}{1 + f} &&\text{put the values in} \\
   \text{Real income} &= \frac{800{,}000}{1.25} &&\text{divide} \\
   \text{Real income} &= \mathbf{640{,}000}
   \end{aligned}$$

   The same as before, so the worker isn't richer.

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

You can show how inflation raises tax without anybody changing the tax rate. If you can explain the lifted floor of the bus to a friend, move on.

**Next:** [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]]. You can now move money through time and allow for rising prices. It's time to use all of it on the question we came for: which project should you choose?

## Related
<!-- bite: cf016ae4-c5c1-47ae-aafb-9f493046484b -->

- [[engineering-economics/09-inflation-1|Inflation 1]]: real and nominal values.
- [[engineering-economics/18-depreciation-4|Depreciation 4]]: how depreciation saves tax, and how inflation weakens the saving.
- [[engineering-economics/40-after-tax-economic-analysis|After-Tax Economic Analysis]]: judging a project with the money left after tax.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 26612949-b66f-4a13-a280-c58cc6223ec5 -->

Part 2 of 2 on inflation.

**Level:** Beginner.

**Covers:** bracket creep, money illusion, indexation, depreciation at the old price, and FIFO and LIFO, with five worked examples.

**Source:** the author's own GEG 501 note, section 5. The amounts and tax rates are made-up numbers.
