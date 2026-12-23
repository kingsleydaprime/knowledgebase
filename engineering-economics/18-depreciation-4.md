---
id: efa7ed65-3d80-4da0-a3fe-0e82e206eaf5
---

# Depreciation 4: Depreciation, Tax and Cash Flow

**Depreciation takes no money out of your pocket, but it keeps some money in.**

## Before you start
<!-- bite: be80b4e3-3275-4689-b4b8-78484c02362c -->

You should have read [[engineering-economics/16-depreciation-2|Depreciation 2]], because we use its two methods on the oven again. Present worth and the MARR come from [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]].

By the end of this lesson you can:

1. find how much tax depreciation saves;
2. find the cash flow of a project after tax;
3. explain how the depreciation method changes cash flow, NPV and tax;
4. find the tax when you sell a machine for more than its book value;
5. say what rising prices do to the tax saving.

## What depreciation does to tax
<!-- bite: a9f60f66-99fa-4b1b-8366-0431b7766d12 -->

The government takes a part of your profit as tax. So the smaller your profit looks, the smaller your tax.

And what does depreciation do? It makes the profit smaller in the books, without taking any cash. So you pay less tax, and the money you didn't pay stays with you:

$$\text{Tax saving} = D \times T$$

$D$ is the depreciation of the year. $T$ is the **tax rate**, the part of the profit that goes to the government, written as a decimal. So 30% is 0.30. (Many exam papers write it as a small $t$. We use $t$ for the year.)

> **The depreciation tax shield is the amount of tax a business saves because depreciation is deducted from its taxable profit.**

**Deducted** means subtracted. **Taxable profit** is the profit that tax is charged on. A **shield** protects you, and this one protects a part of your profit from tax.

## Think of it like this
<!-- bite: 1d0248cb-d04f-4401-88cf-3392e598ba19 -->

You sell puff-puff, and your uncle collects 30% of your profit every evening. Today you made ₦10,000, so he wants ₦3,000.

But you say, "Uncle, my frying pan is getting old. ₦2,000 of its value went today." He agrees and counts your profit as ₦8,000. Now he takes ₦2,400.

Nobody gave you ₦2,000. But ₦600 that would have gone to him is still in your pocket. That is ₦2,000 × 0.30.

**Where the picture stops working.** You can beg your uncle. With tax, the law says exactly how much depreciation you may deduct.

## Terms used in depreciation and tax
<!-- bite: 4c69eaba-58fb-4115-a530-e062781e8e55 -->

1. **Sales ($S$)**: This is the money customers pay you in the year.
2. **Expenses ($E$)**: This is the cash you spend to run the business in the year.
3. **Gross profit ($GP$)**: This is sales minus expenses, before depreciation and tax.
4. **Taxable profit**: This is the profit that tax is charged on, $GP - D$.
5. **Net profit ($NP$)**: This is what is left of the taxable profit after tax.
6. **Cash flow after tax ($CF$)**: This is the real money left with you at the end of the year.
7. **Tax credit**: This is an amount the government lets you subtract from the tax itself.

Other books may use *gross profit* in a slightly different way. In this lesson it always means $S - E$.

## Worked example 1: the oven saves tax
<!-- bite: e015b689-1aa9-4990-8957-b0238e228764 -->

**The question.** The oven brings the baker ₦700,000 a year. Its depreciation is ₦440,000 a year, and the tax rate is 30%. How much tax does she pay without depreciation, and with it? How much does she save?

**The formulas.** $\text{Tax} = \text{taxable profit} \times T$, and $\text{Tax saving} = D \times T$

**What we know:** ₦700,000 a year, $D$ = ₦440,000, $T$ = 0.30. **What we want:** the two taxes and the saving = ?

$$\begin{aligned}
\text{Tax without } D &= 700{,}000 \times 0.30 = \mathbf{210{,}000} &&\text{all of it is taxed} \\
\text{Taxable profit} &= 700{,}000 - 440{,}000 = 260{,}000 &&\text{subtract } D \\
\text{Tax with } D &= 260{,}000 \times 0.30 = \mathbf{78{,}000} &&\text{only this is taxed} \\
\text{Tax saving} &= 210{,}000 - 78{,}000 = \mathbf{132{,}000} &&\text{the difference}
\end{aligned}$$

![The baker's 700,000 naira. Without depreciation, 210,000 goes to tax and she keeps 490,000. With depreciation, 78,000 goes to tax and she keeps 622,000.](images/ecn451-oven-tax.svg)

**Check it.** $D \times T$ = 440,000 × 0.30 = ₦132,000. The same!

She keeps **₦132,000** more, every year, because of something she wrote in a book.

## From profit to cash
<!-- bite: 317753d8-e228-4bfd-94bd-133c23ed4812 -->

Profit is not the same as cash. The profit has depreciation taken out of it, but that money never left. So to find the cash, do it in four steps:

$$\begin{aligned}
GP &= S - E &&\text{what the business made} \\
\text{Tax} &= (GP - D) \times T &&\text{take } D \text{ out to find the tax} \\
NP &= GP - D - \text{Tax} &&\text{what is left in the books} \\
CF &= NP + D &&\text{put } D \text{ back, it never left}
\end{aligned}$$

> **Cash flow after tax is the net profit plus the depreciation.**

Why take it out and put it back? Because $D$ has only one job here: to make the tax smaller. After it has done that job, bring it back.

## Worked example 2: one year of a block factory
<!-- bite: c09641c3-d2f9-4bee-88ca-f7425184af17 -->

**The question.** A block factory has sales of ₦5,000,000 and expenses of ₦3,800,000 this year. Its depreciation is ₦400,000, and the tax rate is 30%. Find the tax, the net profit and the cash flow after tax.

**The formulas.** $GP = S - E$, then $\text{Tax} = (GP - D) \times T$, then $NP = GP - D - \text{Tax}$, then $CF = NP + D$

**What we know:** $S$ = ₦5,000,000, $E$ = ₦3,800,000, $D$ = ₦400,000, $T$ = 0.30. **What we want:** the tax, $NP$ and $CF$ = ?

$$\begin{aligned}
GP &= 5{,}000{,}000 - 3{,}800{,}000 = 1{,}200{,}000 &&\text{subtract} \\
\text{Tax} &= (1{,}200{,}000 - 400{,}000) \times 0.30 &&\text{put the values in} \\
\text{Tax} &= 800{,}000 \times 0.30 = \mathbf{240{,}000} &&\text{multiply} \\
NP &= 1{,}200{,}000 - 400{,}000 - 240{,}000 = \mathbf{560{,}000} &&\text{subtract} \\
CF &= 560{,}000 + 400{,}000 = \mathbf{960{,}000} &&\text{put } D \text{ back}
\end{aligned}$$

![The gross profit of 1,200,000 naira: 240,000 goes to tax, 560,000 is net profit and 400,000 is depreciation. The last two stay, 960,000 in all.](images/ecn451-block-factory.svg)

The books say the factory made ₦560,000. But the bank account grew by **₦960,000**.

## The short way to the cash flow
<!-- bite: f948b840-7064-48e6-9e8e-75befbc60873 -->

You can join the four steps into one line:

$$CF = GP \times (1 - T) + D \times T$$

Read it in two parts:

1. $GP \times (1 - T)$ is what you would keep if there was no depreciation at all. With a 30% tax, you keep 70%.
2. $D \times T$ is the tax saving, added on top.

Try it on the block factory:

$$\begin{aligned}
CF &= 1{,}200{,}000 \times 0.70 + 400{,}000 \times 0.30 &&\text{put the values in} \\
CF &= 840{,}000 + 120{,}000 &&\text{multiply} \\
CF &= \mathbf{960{,}000} &&\text{add}
\end{aligned}$$

The same answer. In an exam, use one way to solve and the other way to check.

## Does the method matter?
<!-- bite: 675af0be-10b7-478d-9fee-43821294cf55 -->

The oven will lose ₦2,200,000, whichever method you use. So the total tax saving is also the same:

$$2{,}200{,}000 \times 0.30 = 660{,}000$$

Then why do businesses argue about the method? Because of **when** the saving comes.

Double declining balance (DDB) writes a lot of depreciation early. So it saves a lot of tax early. And you know that ₦100,000 today is better than ₦100,000 in five years, because you can put it to work.

So to compare two methods, don't compare the totals. Compare the **present worth** of their tax savings.

## Worked example 3: straight line or DDB?
<!-- bite: f3d89db6-4730-4870-9e72-1a51ea9ecd2a -->

**The question.** The oven's depreciation is ₦440,000 a year by straight line. By DDB it is ₦1,000,000, ₦600,000, ₦360,000, ₦216,000 and ₦24,000. The tax rate is 30% and the MARR is 10%. Which method gives the better tax savings in today's money?

**The formulas.** $\text{Tax saving} = D \times T$, then $PW = \text{saving} \times (P/F, 10\%, \text{year})$ for each year

**What we know:** the depreciation of each year, $T$ = 0.30, and $(P/A, 10\%, 5)$ = 3.7908. **What we want:** the two present worths = ?

**Straight line.** The saving is 440,000 × 0.30 = ₦132,000 every year, so use $(P/A)$:

$$PW = 132{,}000 \times 3.7908 = \mathbf{500{,}386}$$

**DDB.** The saving changes, so do each year:

| Year | Tax saving ($D$ × 0.30) | $(P/F)$ | Present worth |
| --- | --- | --- | --- |
| 1 | 300,000 | 0.9091 | 272,730 |
| 2 | 180,000 | 0.8264 | 148,752 |
| 3 | 108,000 | 0.7513 | 81,140 |
| 4 | 64,800 | 0.6830 | 44,258 |
| 5 | 7,200 | 0.6209 | 4,470 |
| **Total** | **660,000** | | **551,350** |

![Tax saved each year. DDB: 300,000, 180,000, 108,000, 64,800 and 7,200 naira. Straight line: 132,000 every year.](images/ecn451-tax-timing.svg)

Both save ₦660,000. But **DDB is better by ₦50,964** in today's money, because its savings come early.

## What the method changes, and what it doesn't
<!-- bite: a86a3134-4dce-443a-964e-15d52644447b -->

Examiners like this question, so here is the answer in three parts. An accelerated method, such as DDB or sum-of-the-years digits (SYD), does this:

1. **Cash flow timing.** It gives more depreciation early. So tax is lower and cash flow is higher in the early years. In the later years it turns around.
2. **Net present value (NPV).** The total tax saved is the same, but it comes earlier. Early money is worth more, so the NPV is higher.
3. **Tax liability.** This is the tax you owe. The total over the whole life is the same. You only pay less now and more later.

Paying later is like a loan from the government with no interest. Who will refuse that?

All of this is true only if the tax rate stays the same.

## Selling the asset, and tax credits
<!-- bite: 09e82ae4-a38c-4c7a-919c-cbfee9c5e383 -->

**When you sell.** The books say the oven is worth ₦1,180,000, but someone pays you more. The extra is a gain, so it is taxed:

$$\text{Tax on the sale} = (\text{selling price} - BV) \times T$$

If you sell it for **less** than its book value, you made a loss. The loss makes your taxable profit smaller, so it saves tax.

**Tax credits.** Sometimes the government rewards you for buying something, such as solar panels. A tax credit comes out of the **tax**, not out of the profit. Look at the difference when $T$ is 30%:

1. ₦100,000 of depreciation saves you ₦30,000.
2. ₦100,000 of tax credit saves you ₦100,000.

So never mix the two up.

## Worked example 4: the oven is sold early
<!-- bite: 29d6751e-055a-4d4b-aacf-9f61f65233eb -->

**The question.** After 3 years, the oven's book value is ₦1,180,000. The baker sells it for ₦1,400,000. The tax rate is 30%. How much tax does she pay on the sale, and how much does she keep?

**The formulas.** $\text{Tax on the sale} = (\text{selling price} - BV) \times T$, then $\text{She keeps} = \text{selling price} - \text{tax}$

**What we know:** selling price = ₦1,400,000, $BV$ = ₦1,180,000, $T$ = 0.30. **What we want:** the tax and what she keeps = ?

$$\begin{aligned}
\text{Tax on the sale} &= (1{,}400{,}000 - 1{,}180{,}000) \times 0.30 &&\text{put the values in} \\
\text{Tax on the sale} &= 220{,}000 \times 0.30 &&\text{the gain} \\
\text{Tax on the sale} &= \mathbf{66{,}000} &&\text{multiply} \\
\text{She keeps} &= 1{,}400{,}000 - 66{,}000 = \mathbf{1{,}334{,}000} &&\text{subtract}
\end{aligned}$$

![The selling price of 1,400,000 naira: 1,180,000 is the book value, 154,000 is the gain she keeps and 66,000 is tax.](images/ecn451-oven-sold.svg)

Only the gain is taxed, not the whole ₦1,400,000.

## When prices rise
<!-- bite: c3f859a7-2215-4892-9a1f-eb3e0cc8d4ca -->

Every year, things cost more. The baker sells her bread for more, and she pays more for flour. But her depreciation stays at ₦440,000, because it comes from the price she paid long ago. So don't raise it.

Now there are two ways to write money in a future year:

1. **Nominal**: the naira you will really count in your hand that year.
2. **Real**: what that money can buy, measured in today's prices.

Whichever one you choose, the interest rate must match:

1. Nominal cash flows go with a nominal rate, which has rising prices inside it.
2. Real cash flows go with a real rate, which has rising prices taken out.

If you mix them, your answer is wrong. Nominal cash with a real rate makes the project look too good. Real cash with a nominal rate makes it look too bad.

[[engineering-economics/09-inflation-1|Inflation 1]] shows how to change one into the other.

## Worked example 5: the saving that gets weaker
<!-- bite: 67b366f2-0554-46e6-a4b9-df622f633beb -->

**The question.** The oven saves the baker ₦132,000 of tax every year. Prices rise by 10% a year. What are the savings of year 1 and year 3 worth in today's prices?

**The formula.** $\text{Real value} = \dfrac{\text{nominal value}}{(1 + f)^t}$, where $f$ is how fast prices rise

**What we know:** nominal value = ₦132,000, $f$ = 0.10. **What we want:** the real values for years 1 and 3 = ?

$$\begin{aligned}
\text{Year 1} &= \frac{132{,}000}{1.1^1} = \mathbf{120{,}000} &&\text{one year of rising prices} \\
\text{Year 3} &= \frac{132{,}000}{1.1^3} = \frac{132{,}000}{1.331} = \mathbf{99{,}174} &&\text{three years}
\end{aligned}$$

![The tax saving is 132,000 naira every year, but in today's prices it is worth 120,000, 109,091, 99,174, 90,158 and 81,962.](images/ecn451-shrinking-saving.svg)

She still counts ₦132,000 in year 3. But it buys only what **₦99,174** buys today.

This is one more reason to like the methods that save tax early.

## Common pitfalls
<!-- bite: 010b6ef8-ab12-47cd-8df7-b78d4bf5893f -->

1. **Forgetting to put $D$ back.** Net profit is not cash. Add the depreciation.
2. **Taxing the gross profit.** Tax is on $GP - D$.
3. **Adding the tax saving twice.** $NP + D$ already has it inside. Don't add $D \times T$ again.
4. **Saying one method saves more tax in total.** The total is the same. Only the timing and the present worth change.
5. **Taxing the whole selling price.** Tax only the part above the book value.
6. **Raising depreciation when prices rise.** It stays with the old price.

## Limits: the shield needs a profit
<!-- bite: 1fa51ba6-a5d9-49b5-9e0e-e48d14fa5a2b -->

1. **No profit, no saving.** If the baker makes a loss this year, there is no tax to reduce. The law may let her use the depreciation in a later year, but late money is worth less.
2. **The tax rate can change.** If it goes up later, a method that saves early may not be the best one.
3. **The tax office has its own rules.** In Nigeria, the depreciation in your books is not used for tax. The law gives its own version, called a **capital allowance**, with its own rates. The idea is the same, so use the numbers your question gives you.

## Check your understanding
<!-- bite: 71599502-989c-48d1-b7b2-40f7c930b813 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0864f292" -->
   An asset costs ₦600,000 with a 3-year life and no salvage. The tax rate is 30% and the MARR is 12%. Straight line gives tax savings of ₦60,000 a year (present worth ₦144,110). SYD gives ₦90,000, ₦60,000 and ₦30,000 (present worth ₦149,542). Which statement is true?

   - [ ] SYD saves more tax in total
   - [x] Both save ₦180,000 in total, but SYD's savings have a higher present worth
   - [ ] Straight line gives the higher NPV
   - [ ] The method makes no difference to NPV

   <details><summary>Answer</summary>

   Both save 600,000 × 0.30 = ₦180,000 in total. SYD saves more of it early, and early money is worth more, so its present worth and the NPV are higher.

   </details>

2. <!-- q: mcq id="895d4fda" -->
   A project's revenues and expenses are forecast in nominal naira, rising with inflation. Which of these should NOT be raised?

   - [ ] Revenues
   - [ ] Operating expenses
   - [x] Depreciation
   - [ ] Maintenance cost

   <details><summary>Answer</summary>

   Depreciation. It comes from the price paid at the start, so it doesn't change when prices rise.

   </details>

3. <!-- q: mcq id="4e8b13da" -->
   A new factory makes a loss this year, before depreciation is even counted. The tax rate is 30%, and its depreciation is ₦5,000,000. How much tax does the depreciation save this year?

   - [x] ₦0
   - [ ] ₦1,500,000
   - [ ] ₦3,500,000
   - [ ] ₦5,000,000

   <details><summary>Answer</summary>

   ₦0. A firm that makes a loss has no taxable profit, so it has no tax to save.

   </details>

4. <!-- q: open id="b67854a7" -->
   Under inflation, why must you be careful not to mix real and nominal cash flows when you evaluate a project? (2 marks)

   <details><summary>Answer</summary>

   Nominal cash flows include rising prices, and real cash flows don't. So nominal cash flows must go with a nominal rate, and real cash flows with a real rate.

   If you use nominal cash flows with a real rate, the NPV is too high. If you use real cash flows with a nominal rate, rising prices are taken off twice, and the NPV is too low.

   You can add: depreciation is fixed in nominal naira, so its tax saving loses real value as prices rise.

   </details>

5. <!-- q: open id="90c7f5b6" -->
   Explain how choosing an accelerated depreciation method, instead of straight line, affects (i) cash flow timing, (ii) net present value and (iii) tax liability. (3 marks)

   <details><summary>Answer</summary>

   1. **Cash flow timing:** more depreciation is deducted early, so tax is lower and cash flow is higher in the early years, and the opposite in the later years.
   2. **Net present value:** the total tax saved is the same, but it comes earlier, so the NPV is higher.
   3. **Tax liability:** the total tax over the life is the same if the tax rate doesn't change. Some of it is only paid later.

   </details>

## Check your understanding: worked problems
<!-- bite: b091690e-82f9-4927-91f4-5cf5ce9ce5de -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="0ea93ea4" answer="600000" accept="600,000|₦600,000" -->
   A firm charges ₦2,000,000 of depreciation a year, and the tax rate is 30%. What is the yearly tax saving from depreciation, in naira?

   <details><summary>Answer</summary>

   $\text{Tax saving} = D \times T$

   - 2,000,000 × 0.30 = **₦600,000**

   </details>

2. <!-- q: exact id="d1031a04" answer="175" -->
   In one year a project has sales of 800, expenses of 450 and depreciation of 100, all in thousands of naira. The tax rate is 30%. What is its net profit after tax, in thousands of naira?

   <details><summary>Answer</summary>

   $GP = S - E$

   - 800 − 450 = 350

   $\text{Tax} = (GP - D) \times T$

   - (350 − 100) × 0.30 = 75

   $NP = GP - D - \text{Tax}$

   - 350 − 100 − 75 = **175**

   </details>

3. <!-- q: exact id="48cde367" answer="350" -->
   In one year a project has sales of 1,000, expenses of 600 and depreciation of 150, all in thousands of naira. The tax rate is 20%. What is its cash flow after tax, in thousands of naira?

   <details><summary>Answer</summary>

   $GP = S - E$

   - 1,000 − 600 = 400

   $CF = GP \times (1 - T) + D \times T$

   - 400 × 0.80 + 150 × 0.20
   - 320 + 30 = **350**

   </details>

4. <!-- q: gap id="b3f2608e" answers="3000000|3,000,000;6000000|6,000,000" -->
   Equipment costs ₦50,000,000, lasts 5 years and has no salvage value. The tax rate is 30%. Find the tax saving of year 1, in naira. By straight line it is ___, and by double declining balance it is ___.

   <details><summary>Answer</summary>

   Straight line: $D = \dfrac{FC - SV}{n}$, then $\text{Tax saving} = D \times T$

   - 50,000,000 ÷ 5 = ₦10,000,000
   - 10,000,000 × 0.30 = **₦3,000,000**

   Double declining balance: $k = \dfrac{2}{n}$, then $D_1 = k \times FC$

   - 2 ÷ 5 = 0.4, and 0.4 × 50,000,000 = ₦20,000,000
   - 20,000,000 × 0.30 = **₦6,000,000**

   </details>

5. <!-- q: exact id="9b3a7ee1" answer="221893" sigfigs="4" tolerance="30" -->
   An asset costs ₦800,000, has no salvage value and lasts 4 years. It is depreciated by straight line. The tax rate is 35% and the MARR is 10%, with $(P/A, 10\%, 4) = 3.1699$. What is the present worth of its yearly tax savings, in naira?

   <details><summary>Answer</summary>

   $\text{Tax saving} = D \times T$

   - $D$ = 800,000 ÷ 4 = ₦200,000
   - 200,000 × 0.35 = ₦70,000 a year

   $PW = \text{saving} \times (P/A, i, n)$

   - 70,000 × 3.1699 = **₦221,893**

   </details>

6. <!-- q: exact id="d57a19c3" answer="150000" accept="150,000|₦150,000" -->
   A generator has a book value of ₦900,000. It is sold for ₦1,500,000, and the tax rate is 25%. How much tax is paid on the sale, in naira?

   <details><summary>Answer</summary>

   $\text{Tax on the sale} = (\text{selling price} - BV) \times T$

   - (1,500,000 − 900,000) × 0.25
   - 600,000 × 0.25 = **₦150,000**

   </details>

## Before moving on
<!-- bite: 173b79d0-f7df-49c8-ba0b-bde82f9d89dc -->

You can find the tax saving, build a cash flow after tax, and say why an early saving is better. If you can explain why we subtract $D$ and then add it back, move on.

**Next:** [[engineering-economics/19-cost-estimation-1|Cost Estimation 1]]. In all these lessons, somebody handed us the first cost and the yearly cost. But who worked them out, before anything was built?

## Related
<!-- bite: 18e36e43-9b1d-4d20-8864-88fe02339dca -->

- [[engineering-economics/40-after-tax-economic-analysis|After-Tax Economic Analysis]]: comparing whole projects after tax.
- [[engineering-economics/09-inflation-1|Inflation 1]]: rising prices, real values and nominal values.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: b6e3a9db-e1a8-4194-8c98-d7eebd49cdce -->

**Level:** Beginner.

**Covers:** the tax saving from depreciation, cash flow after tax, how the method affects cash flow, NPV and tax, tax on selling an asset, tax credits, and rising prices, with five worked examples: the baker's oven, a block factory, the oven by two methods, the oven sold early, and a tax saving that loses value.

**Source:** the author's own GEG 501 note, sections 7 and 14.5. The comparison of two methods, the sale of the oven and the three-part answer on cash flow, NPV and tax were added for this lesson. The amounts are made-up numbers.
