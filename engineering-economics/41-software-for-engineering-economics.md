---
id: 54fc16df-9123-41d7-bb3b-2a05253c0a8f
---

# Software for Engineering Economics

**A spreadsheet can find a present worth in one second, and it will also give you a wrong one in one second.**

## Before you start
<!-- bite: 159204b6-43ef-472c-b554-fd246f0ef7a1 -->

You should be able to find a present worth by hand, from [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], and an internal rate of return, from [[engineering-economics/13-comparing-alternatives-3|Comparing Alternatives 3]]. If you have never typed a formula in a spreadsheet, read [[excel/02-cells-formulas-and-references|Cells, Formulas and References]] first.

You need a computer or a phone with **LibreOffice Calc** (free), **Google Sheets** (free) or **Microsoft Excel**. The formulas are the same in all three.

By the end of this lesson you can:

1. use the money functions of a spreadsheet, and get the signs right;
2. avoid the famous NPV mistake;
3. build a sheet that answers "what if?" by itself;
4. let the computer find a switching value and an economic service life;
5. name other software that engineers use.

## What the software does for you
<!-- bite: b1677209-84a3-47bc-a3b5-0490fec06214 -->

You have done all these sums by hand: look for a factor, multiply, add, subtract. Then the seller changes his price, and you start again. Ehn?!

A **spreadsheet** is a page of boxes that can calculate. Each box is called a **cell**. It has a name from its column letter and row number, such as B6. You put your numbers in some cells and a **formula** in another. When a number changes, the answer changes by itself.

A **function** is a ready-made formula with a name. Spreadsheets have functions for almost every method in this subject.

But the software doesn't know what your numbers mean. It can't tell you that you forgot the salvage value. So you must still understand the method. That's why we did it by hand first.

## Think of it like this
<!-- bite: fb7572bc-1819-414f-a101-c8deb474fa4f -->

A calculator is a very fast classmate who is good at sums and understands nothing. If you say "700 times 5", he shouts the answer. If you should have said "times 4", he will still shout the answer to "times 5", and he will sound very sure.

**Where the picture stops working.** A classmate may ask, "Are you sure?" A spreadsheet never asks.

## The functions you need
<!-- bite: 179f8247-7831-4017-b47b-c967ee388b09 -->

An `=` tells the spreadsheet that a formula is coming. Each function wants its numbers in a fixed order.

| What you want | Type this | What we called it |
| --- | --- | --- |
| Value today | `=PV(rate, years, payment, future)` | $P/A$ and $P/F$ |
| Value later | `=FV(rate, years, payment, present)` | $F/A$ and $F/P$ |
| Equal payment | `=PMT(rate, years, present, future)` | $A/P$ and $A/F$ |
| Number of years | `=NPER(rate, payment, present, future)` | solve for $n$ |
| Interest rate | `=RATE(years, payment, present, future)` | solve for $i$ |
| Uneven money | `=NPV(rate, cells)` | $P/F$ each year |
| Rate of return | `=IRR(cells)` | IRR |
| External rate | `=MIRR(cells, finance rate, reinvest rate)` | ERR |

If your computer refuses the commas, try `;` between the numbers. Some countries' settings want that.

## The minus sign rule
<!-- bite: aecacdf6-79eb-4422-b79c-711ae784b7d7 -->

Type this:

```
=PV(12%, 5, 700000)
```

It shows **−2,523,343**. Why minus? Because of the rule all these functions follow:

**Money that enters your pocket is plus. Money that leaves your pocket is minus.**

The function thinks like this: "You will receive 700,000 every year. For that, you must pay 2,523,343 today." Paying is minus.

So if you want a plus answer, put a minus in front of the payment:

```
=PV(12%, 5, -700000)
```

Now it shows **2,523,343**. By hand we got ₦2,523,360. The small difference is there because our tables stop at four decimal places, and the computer doesn't.

## Worked example 1: the oven in six cells
<!-- bite: 75346437-37b7-4b61-96d0-03a1284c1ec9 -->

**The question.** The oven costs ₦2,500,000. It brings ₦700,000 a year for 5 years, then sells for ₦300,000. The MARR is 12%. Build a sheet that finds its present worth.

**Step 1.** Type the words in column A and the numbers in column B, as in the picture. One number in each cell.

**Step 2.** In B6, type this formula and press Enter:

```
=PV(B4, B3, -B2, -B5) - B1
```

Read it slowly:

1. B4 is the rate and B3 is the number of years.
2. −B2 is the yearly money and −B5 is the salvage value. Both have a minus, so the answer comes out plus.
3. − B1 takes away the price.

![A spreadsheet with the oven. A1 to B5 hold the price 2,500,000, the money a year 700,000, the years 5, the interest rate 12 percent and the salvage value 300,000. B6 shows the present worth, 193,571](images/ees-41-oven-sheet.svg)

**Check it.** By hand, we got ₦193,580. The sheet says **₦193,571**. They agree, except for the rounding in the tables.

Now change B2 to 600000. B6 changes at once, to −₦166,906. That is the whole beauty of it.

## The famous NPV mistake
<!-- bite: c48ea256-e24d-4f04-b693-5e98e0468495 -->

Now put the money of each year in its own cell:

| | A | B |
| --- | --- | --- |
| 1 | Year | Cash flow |
| 2 | 0 | −2,500,000 |
| 3 | 1 | 700,000 |
| 4 | 2 | 700,000 |
| 5 | 3 | 700,000 |
| 6 | 4 | 700,000 |
| 7 | 5 | 1,000,000 |

Most people type `=NPV(12%, B2:B7)`. (B2:B7 means "all the cells from B2 to B7".) They get **172,832**. But we know the answer is 193,571!

What happened? The NPV function thinks that the **first** cell you give it comes at the **end of year 1**. So it moved the price of the oven by one year, and everything else too.

The correct way is to give it only years 1 to 5, and then add year 0 yourself:

```
=NPV(12%, B3:B7) + B2
```

It shows **193,571**. Correct! We write + B2 and not − B2, because B2 already has its minus sign.

IRR doesn't have this problem. Give it all the cells, with year 0 inside.

## Worked example 2: the rates of return
<!-- bite: 49b603ad-5d2a-4482-91fd-fe602ef03749 -->

**The question.** For the same six cells, B2 to B7, find the internal rate of return, and the external rate of return if the money is reinvested at 12%.

```
=IRR(B2:B7)
=MIRR(B2:B7, 12%, 12%)
```

The first shows **14.93%** and the second shows **13.68%**. These are the answers we found by hand in [[engineering-economics/13-comparing-alternatives-3|lesson 13]], after a full page of trying rates.

MIRR means "modified internal rate of return". It's the name spreadsheets use for the external rate of return. Its two rates are the rate you pay for borrowed money and the rate you earn when you reinvest.

If the cell shows 15% and not 14.93%, it's only hiding the decimals. Ask for two decimal places in the cell's format.

**A warning.** If the money changes sign more than once, a project can have two IRRs. The spreadsheet shows you **one** of them and says nothing about the other. Look at the signs yourself.

## Worked example 3: a loan you pay every month
<!-- bite: 03c875fb-75e4-47fa-9fe4-0a3032a7aec4 -->

**The question.** You borrow ₦1,000,000 at 2% a month for 12 months. What is the equal payment each month, and how much interest do you pay in all?

The rate is per month, so the number of payments must also be in months.

```
=PMT(2%, 12, -1000000)
```

It shows **94,559.60**, so you pay ₦94,559.60 a month.

$$\begin{aligned}
\text{Interest} &= \text{all the payments} - \text{loan} &&\text{put the values in} \\
\text{Interest} &= 94{,}559.60 \times 12 - 1{,}000{,}000 &&\text{multiply} \\
\text{Interest} &= 1{,}134{,}715.20 - 1{,}000{,}000 &&\text{subtract} \\
\text{Interest} &= \mathbf{134{,}715.20}
\end{aligned}$$

A common mistake is to type 24% and 12. That means 24% **every month**. Ah! Even the loan apps won't do that to you.

## Worked example 4: a "what if?" table
<!-- bite: b70da916-7403-4e97-928c-53529887dfe2 -->

**The question.** Use the six cells of worked example 1. What is the present worth of the oven if the yearly money changes by −20%, −10%, 0%, +10% and +20%?

**Step 1.** Type the five percentages in A9 to A13.

**Step 2.** In B9, type this:

```
=PV($B$4, $B$3, -$B$2*(1+A9), -$B$5) - $B$1
```

**Step 3.** Copy B9 down to B13.

What are the dollar signs? When you copy a formula down, the spreadsheet moves every cell name down too: A9 becomes A10. We want that for the percentage. But the rate must stay in B4! **A dollar sign means "don't move this one".**

![A what-if table in the spreadsheet. Changes of minus 20, minus 10, 0, plus 10 and plus 20 percent give present worths of minus 311,097, minus 58,763, 193,571, 445,906 and 698,240](images/ees-41-what-if.svg)

That is a full [[engineering-economics/25-sensitivity-analysis|sensitivity analysis]] in three steps. Select the two columns and insert a line chart, and you have one leg of the spider.

## Let the computer find the switching value
<!-- bite: 63b8ed6d-1d9a-4f2b-9fb6-8e6853c8425a -->

By hand, we put $PW = 0$ and solved. A spreadsheet can search for you. It's called **Goal Seek**.

1. Open it. In LibreOffice it's under **Tools**. In Excel it's under **Data**, then **What-If Analysis**. In Google Sheets you install it as an add-on.
2. Tell it the cell that holds the formula: B6.
3. Tell it the value you want there: 0.
4. Tell it which cell it may change: B2.

It tries many values of B2 until B6 is zero, and stops near **646,301**. By hand we got ₦646,299, so the tables did well.

You can also get it with one formula, because it's the same as asking for an equal payment:

```
=PMT(B4, B3, -B1, B5)
```

## Worked example 5: the economic service life
<!-- bite: fd909086-00d0-4cee-bc9d-fb082aa1e5d8 -->

**The question.** In [[engineering-economics/39-replacement-and-retention-analysis|lesson 39]] we needed two big tables to find how long to keep a generator. Do it with one formula, copied down.

Put the price in B1 and the rate in B2. Put the years in A5 to A10, the resale values in B5 to B10 and the running costs in C5 to C10. In D5, type this:

```
=-PMT($B$2, A5, $B$1 + NPV($B$2, C$5:C5) - B5/(1+$B$2)^A5)
```

Then copy it down to D10. Read it from the inside:

1. `NPV($B$2, C$5:C5)` is the running costs so far, in today's money. The first C5 has a dollar sign, so it stays. The second one moves, so the list grows by one year in each row.
2. `B5/(1+$B$2)^A5` is the resale value in today's money. We subtract it.
3. `-PMT(…)` turns everything into an equal cost per year.

![A spreadsheet of the generator kept 1 to 6 years, with resale value, running cost and equal yearly cost. The yearly costs are 720,000, 624,762, 590,091, 584,684, 602,754 and 627,670. The lowest is year 4](images/ees-41-service-life.svg)

The lowest is ₦584,684, at **4 years**. To make the sheet find it, type `=MIN(D5:D10)`.

## Depreciation and interest functions
<!-- bite: a0d74192-9078-47aa-a1d4-3409178a4619 -->

| What you want | Type this | It shows |
| --- | --- | --- |
| Straight line | `=SLN(2500000, 300000, 5)` | 440,000 |
| Double declining balance, year 1 | `=DDB(2500000, 300000, 5, 1)` | 1,000,000 |
| Double declining balance, year 5 | `=DDB(2500000, 300000, 5, 5)` | 24,000 |
| Sum-of-the-years digits, year 1 | `=SYD(2500000, 300000, 5, 1)` | 733,333 |
| Effective rate of 12% paid monthly | `=EFFECT(12%, 12)` | 12.68% |

The order is always cost, salvage, life, and then the year.

Look at DDB in year 5. It gives 24,000, because the function knows it must stop at the salvage value. You had to remember that rule yourself in [[engineering-economics/16-depreciation-2|lesson 16]].

## How to build a sheet people can trust
<!-- bite: 765d71f4-92b8-40cb-9f7a-7e1846646269 -->

1. **Put every number in its own cell, with a name beside it.** Never hide 12% inside a formula. Nobody will find it later.
2. **Keep the inputs at the top** and the formulas below. Give the input cells a colour.
3. **Write the unit**: naira, thousands of naira, per month, per year.
4. **Check one answer by hand** before you believe the sheet.
5. **Test it with silly numbers.** Put the yearly money at 0. Is the answer minus the price, plus the small salvage value? Good.
6. **Save a copy** before you change anything big.

## Other software
<!-- bite: 02e22e08-1860-49dd-b99a-13529de76971 -->

1. **Python, MATLAB and R**: You write instructions as text. Use them when you want to try thousands of cases, such as a simulation with random prices.
2. **Project software**, such as Microsoft Project and Primavera P6: They plan the work and its cost over time.
3. **Cost estimating software**: It keeps lists of prices for materials and labour, for building work.
4. **Accounting software**: It keeps the real income, costs and depreciation of a business. Your next estimate can start from its records.

For most engineering economics, a spreadsheet is enough. It's also the one your boss can open.

## Your turn
<!-- bite: 7d4a486d-569d-4656-aad3-15bb326ff3ae -->

Open a spreadsheet and do this one yourself. A machine costs ₦80,000,000 and brings ₦25,000,000 a year for 5 years. The rate is 10%, and there is no salvage value. Find the present worth, the IRR and the switching value of the yearly money.

<details><summary>Check</summary>

1. `=PV(10%, 5, -25000000) - 80000000` shows about **14,769,669**.
2. `=RATE(5, 25000000, -80000000)` shows about **16.99%**. You can also list the six cash flows and use IRR.
3. `=PMT(10%, 5, -80000000)` shows about **21,103,798**.

If your first answer is about −174,769,669, you forgot the minus in front of 25000000.

</details>

## Common pitfalls
<!-- bite: e03dc528-fd87-4d06-b5b7-c5720ab7a9f0 -->

1. **Putting year 0 inside NPV.** Add it outside.
2. **Forgetting the minus sign** in PV, FV and PMT.
3. **Mixing months and years.** A monthly rate goes with a number of months.
4. **Typing 12 when you mean 12%.** 12 is 1,200%.
5. **Copying a formula without dollar signs.** The rate walks away to an empty cell, and the sheet uses 0%.
6. **Leaving a year out because its cash flow is 0.** Type the 0. NPV and IRR jump over an empty cell and move the later years.

## Limits: what the sheet can't do
<!-- bite: e5afbad3-9b62-4e59-9e32-aba45aa208e8 -->

1. It can't tell you that a guess is bad. Bad numbers in, bad answer out.
2. It can't choose the method. Two machines with different lives still need the annual worth or the LCM, and only you know that.
3. It won't be in the exam hall. There you have a calculator and a table, so keep practising by hand.

## Check your understanding
<!-- bite: 864d9574-e5e8-4a47-aef1-078e29f9f0bf -->

Try each one before you open the answer.

1. <!-- q: mcq id="ab021a2c" -->
   The cash flows of years 0 to 4 are in cells C1 to C5, and the rate is 10%. Which formula gives the present worth at year 0?

   - [ ] `=NPV(10%, C1:C5)`
   - [x] `=NPV(10%, C2:C5) + C1`
   - [ ] `=NPV(10%, C1:C5) + C1`
   - [ ] `=NPV(10%, C2:C5) - C1`

   <details><summary>Answer</summary>

   NPV treats its first cell as the end of year 1. So give it years 1 to 4, and add year 0 outside. C1 already carries its own minus sign.

   </details>

2. <!-- q: mcq id="840fdaab" -->
   `=PV(10%, 5, 100000)` shows a minus number. Why?

   - [ ] The rate is too high
   - [ ] The formula is wrong
   - [x] To receive money every year, you must pay money today, and paying is minus
   - [ ] The present worth of any project is minus

   <details><summary>Answer</summary>

   In these functions, money in is plus and money out is minus. Receiving ₦100,000 a year is worth paying for, so the value today comes out as a payment.

   </details>

3. <!-- q: mcq id="7a3c7697" -->
   You copy the formula `=B1*A5` from row 5 down to row 6. What does it become?

   - [ ] `=B1*A5`
   - [ ] `=B1*A6`
   - [x] `=B2*A6`
   - [ ] `=B2*A5`

   <details><summary>Answer</summary>

   Both cell names move down by one row. To keep B1 in its place, write `$B$1`.

   </details>

4. <!-- q: gap id="0569b85c" answers="Goal Seek|goalseek" -->
   The spreadsheet tool that changes one cell until a formula reaches the value you want is called ___.

   <details><summary>Answer</summary>

   **Goal Seek**. Use it to find a switching value, by asking for a present worth of 0.

   </details>

5. <!-- q: open id="5a34e52f" -->
   A company says, "We have the software, so our engineers don't need to learn engineering economics." Do you agree? Explain. (4 marks)

   <details><summary>Answer</summary>

   No. Software only does the arithmetic.

   1. The engineer chooses the method, such as annual worth when the lives are different.
   2. The engineer chooses the inputs: which costs matter, which are sunk, and which MARR to use.
   3. Software can be used wrongly and still show an answer. For example, NPV with year 0 inside gives a wrong present worth and no warning.
   4. The engineer has to explain the result and check whether it makes sense.

   </details>

## Check your understanding: worked problems
<!-- bite: 64ec8526-8d90-4bab-a715-e5ba69a91584 -->

Use a spreadsheet for these.

1. <!-- q: exact id="8a21ec56" answer="263797.48" sigfigs="6" tolerance="1" -->
   You borrow ₦1,000,000 at 10% a year and pay it back in 5 equal yearly payments. How much is each payment, in naira?

   <details><summary>Answer</summary>

   `=PMT(10%, 5, -1000000)` shows **263,797.48**.

   </details>

2. <!-- q: exact id="2f655bb7" answer="133100" accept="133,100|₦133,100" -->
   You save ₦100,000 today at 10% a year. How much will you have after 3 years, in naira?

   <details><summary>Answer</summary>

   `=FV(10%, 3, 0, -100000)` shows **133,100**. The 0 is there because you make no yearly payments.

   </details>

3. <!-- q: exact id="d56104cd" answer="7.2725" sigfigs="2" tolerance="0.05" -->
   Money earns 10% a year. In how many years does ₦100,000 become ₦200,000? Give one decimal place.

   <details><summary>Answer</summary>

   `=NPER(10%, 0, -100000, 200000)` shows 7.27, so about **7.3 years**.

   </details>

4. <!-- q: exact id="52f7cdff" answer="12.6825" sigfigs="4" accept="12.68%" -->
   A bank charges 12% a year, compounded monthly. What is the effective yearly rate, as a percentage with two decimal places?

   <details><summary>Answer</summary>

   `=EFFECT(12%, 12)` shows **12.68%**.

   </details>

## Before moving on
<!-- bite: 86f678b4-1de7-4786-a1a1-7e6652040d4d -->

You can build a sheet that finds a present worth, a rate of return and an economic service life, and you know why the NPV function can lie to you. Keep your oven sheet, because you can use it for any project.

**Next:** [[engineering-economics/42-input-markets-and-general-equilibrium|Input Markets and General Equilibrium]]. We've been typing prices and wages as if they fall from the sky. Who decides what a worker or a machine costs?

## Related
<!-- bite: 32110057-647f-4159-950b-0fdc1ffe895c -->

- [[excel/index|Excel]]: spreadsheets from the beginning, with charts and tables.
- [[engineering-economics/06-interest-factors-1|Interest Factors 1]]: what PV, FV and PMT are doing inside.
- [[engineering-economics/25-sensitivity-analysis|Sensitivity Analysis]]: the "what if?" table by hand.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 75352411-c465-47dd-acc9-19c7cf643828 -->

**Level:** Beginner.

**Covers:** the financial functions of a spreadsheet, the sign rule, the NPV mistake, what-if tables, Goal Seek, the economic service life in one formula, depreciation functions, and good habits, with five worked examples.

**Checked with:** every formula was run in LibreOffice Calc 26.2, except the Goal Seek window, whose answer was checked with PMT. Excel and Google Sheets were not opened.

**Source:** for the "software for engineering economic analysis" topic. The amounts are made-up numbers.
