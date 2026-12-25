---
id: b9e6c4d4-6be3-41f8-bcaf-1b3b1f350e64
---

# After-Tax Economic Analysis

**What matters to a business is not the money it makes, but the money it is allowed to keep.**

## Before you start
<!-- bite: 7314ac76-b76e-4b8e-aa56-71e1a065c3df -->

Read [[engineering-economics/18-depreciation-4|Depreciation 4]] first. It shows how depreciation reduces tax, and what happens to tax when you sell a machine. Present worth comes from [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], and the IRR from [[engineering-economics/13-comparing-alternatives-3|Comparing Alternatives 3]].

By the end of this lesson you can:

1. build the after-tax cash flow of a project, year by year;
2. find its present worth and rate of return after tax;
3. include the tax on selling the asset;
4. compare two options after tax, with a tax credit;
5. find what a loan really costs after tax.

## What after-tax analysis is
<!-- bite: d0ac316d-3a49-4620-acae-2958e19324c4 -->

We bought the oven because its present worth was above zero. But we counted the full ₦700,000 every year as if the baker keeps it all. She doesn't. The tax office takes a part.

> **An after-tax economic analysis compares alternatives using the cash flows that remain after tax has been paid.**

It's the same present worth, the same IRR and the same rules you already know. Only two things change:

1. The **cash flow** of each year becomes the cash flow after tax.
2. The **MARR** becomes an after-tax MARR.

## Think of it like this
<!-- bite: 59515414-1410-45cb-a8c2-6fb0e1995913 -->

Your friend says: "I got a job! ₦200,000 a month." You're happy for him. But on payday, ₦172,000 enters his account. Tax and pension went out before he saw the money.

If he promises rent, school fees and data from ₦200,000, he is in trouble by the 25th. He must plan with ₦172,000, the money that really enters.

A project is the same. Plan with what enters the account.

**Where the picture stops working.** A worker's tax is taken from the whole salary, more or less. A business is taxed only on its profit, so its costs and its depreciation make the tax smaller.

## Terms used in after-tax analysis
<!-- bite: 12ecb607-4f58-439d-b902-20516481b9c5 -->

1. **Before-tax cash flow (BTCF)**: This is the money that comes in during a year, minus the cash expenses.
2. **Taxable profit**: This is the profit that tax is charged on: the BTCF minus depreciation.
3. **Tax rate ($T$)**: This is the part of the taxable profit that goes to the government, written as a decimal. So 30% is 0.30.
4. **After-tax cash flow (ATCF)**: This is what is left in your account after tax.
5. **Tax credit**: This is an amount you subtract from the tax itself.

## From before tax to after tax
<!-- bite: 29744ff4-180b-4972-9abe-af24b1c6f16f -->

You did these steps in [[engineering-economics/18-depreciation-4|lesson 18]]. Here they are with the new names:

$$\begin{aligned}
\text{Taxable profit} &= BTCF - D &&\text{take depreciation out} \\
\text{Tax} &= \text{taxable profit} \times T &&\text{the government's part} \\
ATCF &= BTCF - \text{tax} &&\text{what you keep}
\end{aligned}$$

![The after-tax cash flow in four boxes: money in minus expenses, minus depreciation gives taxable profit; times the tax rate gives the tax; money in minus expenses minus tax gives the after-tax cash flow](images/ees-40-route.svg)

Look at where the depreciation $D$ goes. It enters only to make the tax smaller. It's never subtracted from the cash, because nobody pays it to anybody.

There's also a short way, to check your answer:

$$ATCF = BTCF \times (1 - T) + D \times T$$

## Worked example 1: the oven after tax
<!-- bite: 1cd7f70e-ad96-4f90-ae5b-5a19a32b7ab2 -->

**The question.** The oven costs ₦2,500,000. It brings ₦700,000 a year for 5 years, then sells for ₦300,000. Depreciation is straight line, ₦440,000 a year, down to a book value of ₦300,000. The tax rate is 30%, and the after-tax MARR is 10%. Find the after-tax present worth.

**The formulas.** $ATCF = BTCF - (BTCF - D) \times T$, then $PW = ATCF \times (P/A) + SV \times (P/F) - \text{cost}$

**What we know:** $BTCF$ = ₦700,000, $D$ = ₦440,000, $T$ = 0.30, $(P/A, 10\%, 5)$ = 3.7908, $(P/F, 10\%, 5)$ = 0.6209. **What we want:** $PW$ = ?

**Step 1: what she keeps each year.**

$$\begin{aligned}
\text{Taxable profit} &= BTCF - D &&\text{put the values in} \\
\text{Taxable profit} &= 700{,}000 - 440{,}000 &&\text{subtract} \\
\text{Taxable profit} &= 260{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Tax} &= \text{taxable profit} \times T &&\text{put the values in} \\
\text{Tax} &= 260{,}000 \times 0.30 &&\text{multiply} \\
\text{Tax} &= 78{,}000
\end{aligned}$$

$$\begin{aligned}
ATCF &= BTCF - \text{tax} &&\text{put the values in} \\
ATCF &= 700{,}000 - 78{,}000 &&\text{subtract} \\
ATCF &= \mathbf{622{,}000}
\end{aligned}$$

![One year of the oven. 700,000 naira comes in: 78,000 goes to tax and 622,000 stays with the baker](images/ees-40-oven-year.svg)

**Step 2: the salvage value.** She sells at ₦300,000 and the book value is also ₦300,000. No gain, so no tax on the sale.

**Step 3: the present worth.**

$$\begin{aligned}
PW &= ATCF \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 622{,}000 \times 3.7908 + 300{,}000 \times 0.6209 - 2{,}500{,}000 &&\text{multiply} \\
PW &= 2{,}357{,}878 + 186{,}270 - 2{,}500{,}000 &&\text{add} \\
PW &= 2{,}544{,}148 - 2{,}500{,}000 &&\text{subtract} \\
PW &= \mathbf{44{,}148}
\end{aligned}$$

It's above zero, so she should still buy the oven. But it is no longer an easy yes.

## The after-tax MARR
<!-- bite: f5551c0a-268e-4e86-81a6-20905ea892e5 -->

In worked example 1 we used 10%, but earlier the MARR was 12% and more. Did we cheat?

No. The MARR is what your money could earn somewhere else. And that other place also pays tax! If a business can earn 14.3% before tax, and the tax rate is 30%, it keeps:

$$\begin{aligned}
\text{After-tax MARR} &= \text{before-tax MARR} \times (1 - T) &&\text{put the values in} \\
\text{After-tax MARR} &= 14.3\% \times (1 - 0.30) &&\text{subtract} \\
\text{After-tax MARR} &= 14.3\% \times 0.70 &&\text{multiply} \\
\text{After-tax MARR} &= 10.0\%
\end{aligned}$$

So cash flow after tax goes with a MARR after tax. Don't mix them:

1. After-tax cash with a before-tax MARR makes a good project look bad.
2. Before-tax cash with an after-tax MARR makes a bad project look good.

## Worked example 2: what the oven earns after tax
<!-- bite: a7a8e77f-fda3-4159-83fa-f381326cb07d -->

**The question.** The oven costs ₦2,500,000 and gives ₦622,000 a year after tax for 5 years, plus ₦300,000 at the end. Before tax it earned 14.93%. What is its rate of return after tax?

**The method.** Find the rate that makes $PW = 0$, by trying two rates and drawing a line between them, as in [[engineering-economics/13-comparing-alternatives-3|lesson 13]].

**At 10%** we already have $PW$ = 44,148.

**At 12%**, $(P/A)$ = 3.6048 and $(P/F)$ = 0.5674:

$$\begin{aligned}
PW &= ATCF \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 622{,}000 \times 3.6048 + 300{,}000 \times 0.5674 - 2{,}500{,}000 &&\text{multiply} \\
PW &= 2{,}242{,}186 + 170{,}220 - 2{,}500{,}000 &&\text{add} \\
PW &= 2{,}412{,}406 - 2{,}500{,}000 &&\text{subtract} \\
PW &= -87{,}594
\end{aligned}$$

One is above zero and the other is below, so the answer is between 10% and 12%.

$$\begin{aligned}
IRR &= \text{low rate} + \text{gap} \times \frac{\text{PW at low}}{\text{PW at low} - \text{PW at high}} &&\text{put the values in} \\
IRR &= 10 + 2 \times \frac{44{,}148}{44{,}148 + 87{,}594} &&\text{add} \\
IRR &= 10 + 2 \times \frac{44{,}148}{131{,}742} &&\text{divide} \\
IRR &= 10 + 2 \times 0.3351 &&\text{multiply} \\
IRR &= 10 + 0.6702 &&\text{add} \\
IRR &= \mathbf{10.67\%}
\end{aligned}$$

So the oven earns about **10.7%** after tax. It was 14.93% before.

**A quick guess.** Multiply the before-tax rate by $(1 - T)$: 14.93 × 0.70 = 10.45. That's close, but not exact. Use it only to check that your answer makes sense.

## When you sell for more or less
<!-- bite: d911acc2-0a8a-4e94-bf6f-c3003f70fd77 -->

In worked example 1, the selling price and the book value were equal. Often they aren't. Then the last year needs one more line:

$$\text{Tax on the sale} = (\text{selling price} - BV) \times T$$

1. **You sell for more than the book value.** The extra is a gain, so you pay tax on it.
2. **You sell for less than the book value.** That's a loss. The formula gives a **minus** tax, which means your other tax gets smaller. So **add** that saving.

What enters your account is the selling price minus the tax on the sale.

(The gain can have its own rate in some countries. In this lesson we use one rate for everything.)

## Worked example 3: closing the bakery early
<!-- bite: b79c780f-1cce-41bc-a32e-1508fe4c0513 -->

**The question.** After 3 years the baker travels and sells the oven for ₦900,000. Its book value is ₦1,180,000. The oven gave ₦622,000 a year after tax, the tax rate is 30% and the after-tax MARR is 10%. (a) What does she keep from the sale? (b) Was the oven worth buying in the end?

**The formulas.** $\text{She keeps} = \text{price} - (\text{price} - BV) \times T$, then $PW$ as before

**What we know:** price = ₦900,000, $BV$ = ₦1,180,000, $(P/A, 10\%, 3)$ = 2.4869, $(P/F, 10\%, 3)$ = 0.7513. **What we want:** what she keeps, and $PW$ = ?

**(a) The sale:**

$$\begin{aligned}
\text{Tax on the sale} &= (\text{price} - BV) \times T &&\text{put the values in} \\
\text{Tax on the sale} &= (900{,}000 - 1{,}180{,}000) \times 0.30 &&\text{subtract} \\
\text{Tax on the sale} &= -280{,}000 \times 0.30 &&\text{multiply} \\
\text{Tax on the sale} &= -84{,}000
\end{aligned}$$

$$\begin{aligned}
\text{She keeps} &= \text{price} - \text{tax on the sale} &&\text{put the values in} \\
\text{She keeps} &= 900{,}000 - (-84{,}000) &&\text{minus a minus is plus} \\
\text{She keeps} &= 900{,}000 + 84{,}000 &&\text{add} \\
\text{She keeps} &= \mathbf{984{,}000}
\end{aligned}$$

**(b) The present worth:**

$$\begin{aligned}
PW &= ATCF \times (P/A) + \text{sale} \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 622{,}000 \times 2.4869 + 984{,}000 \times 0.7513 - 2{,}500{,}000 &&\text{multiply} \\
PW &= 1{,}546{,}852 + 739{,}279 - 2{,}500{,}000 &&\text{add} \\
PW &= 2{,}286{,}131 - 2{,}500{,}000 &&\text{subtract} \\
PW &= \mathbf{-213{,}869}
\end{aligned}$$

**No.** It needed more years to pay for itself. The loss saved her ₦84,000 of tax, but that is only a small comfort.

## Comparing two options after tax
<!-- bite: 799cf388-7c42-4cac-9679-5f1546cd20b6 -->

Sometimes two options do the same job, so they bring the same income. Then compare only the costs. After tax, a cost is smaller than it looks:

1. **An expense of $E$ costs you only $E \times (1 - T)$.** You spend it, your profit gets smaller, and so does your tax. With a 30% tax, ₦100 of diesel costs you ₦70.
2. **Depreciation of $D$ gives you $D \times T$.** You spend nothing that year, but you still pay less tax.

$$\text{Cost in a year after tax} = E \times (1 - T) - D \times T$$

Running costs are helped at once, and the price of the machine is helped slowly, through depreciation. So look at each option after tax before you choose.

## Worked example 4: solar pump or diesel pump?
<!-- bite: cc0052db-9180-4774-940a-48354b1bdf90 -->

**The question.** A farm needs a pump for 5 years. The solar one costs ₦3,000,000 and ₦200,000 a year to run. The diesel one costs ₦1,500,000 and ₦600,000 a year to run. Both have no salvage value, and depreciation is straight line. The tax rate is 30% and the after-tax MARR is 10%. (a) Which one is cheaper after tax? (b) What if the government gives a tax credit of 20% of the solar price, at the end of year 1?

**The formulas.** $\text{Yearly cost} = E(1 - T) - D \times T$, then $PW \text{ of cost} = \text{price} + \text{yearly cost} \times (P/A)$

**What we know:** $D$ is 3,000,000 ÷ 5 = ₦600,000 for solar and 1,500,000 ÷ 5 = ₦300,000 for diesel. $(P/A, 10\%, 5)$ = 3.7908. **What we want:** the two costs in today's money = ?

**Solar:**

$$\begin{aligned}
\text{Yearly cost} &= E \times (1 - T) - D \times T &&\text{put the values in} \\
\text{Yearly cost} &= 200{,}000 \times 0.70 - 600{,}000 \times 0.30 &&\text{multiply} \\
\text{Yearly cost} &= 140{,}000 - 180{,}000 &&\text{subtract} \\
\text{Yearly cost} &= -40{,}000
\end{aligned}$$

A cost with a minus sign! It means the tax saved by the depreciation is more than the running cost.

$$\begin{aligned}
PW &= \text{price} + \text{yearly cost} \times (P/A) &&\text{put the values in} \\
PW &= 3{,}000{,}000 + (-40{,}000) \times 3.7908 &&\text{multiply} \\
PW &= 3{,}000{,}000 - 151{,}632 &&\text{subtract} \\
PW &= \mathbf{2{,}848{,}368}
\end{aligned}$$

**Diesel:**

$$\begin{aligned}
\text{Yearly cost} &= E \times (1 - T) - D \times T &&\text{put the values in} \\
\text{Yearly cost} &= 600{,}000 \times 0.70 - 300{,}000 \times 0.30 &&\text{multiply} \\
\text{Yearly cost} &= 420{,}000 - 90{,}000 &&\text{subtract} \\
\text{Yearly cost} &= 330{,}000
\end{aligned}$$

$$\begin{aligned}
PW &= \text{price} + \text{yearly cost} \times (P/A) &&\text{put the values in} \\
PW &= 1{,}500{,}000 + 330{,}000 \times 3.7908 &&\text{multiply} \\
PW &= 1{,}500{,}000 + 1{,}250{,}964 &&\text{add} \\
PW &= \mathbf{2{,}750{,}964}
\end{aligned}$$

**(a)** Diesel is cheaper, by 2,848,368 − 2,750,964 = **₦97,404**.

**(b)** The credit is 3,000,000 × 0.20 = ₦600,000. It comes after one year, so bring it back with $(P/F, 10\%, 1)$ = 0.9091:

$$\begin{aligned}
\text{Solar with the credit} &= 2{,}848{,}368 - \text{credit} \times (P/F) &&\text{put the values in} \\
\text{Solar with the credit} &= 2{,}848{,}368 - 600{,}000 \times 0.9091 &&\text{multiply} \\
\text{Solar with the credit} &= 2{,}848{,}368 - 545{,}460 &&\text{subtract} \\
\text{Solar with the credit} &= \mathbf{2{,}302{,}908}
\end{aligned}$$

![Present worth cost of the two pumps after tax. Solar pump: 2,848,368 naira without the tax credit and 2,302,908 with it. Diesel pump: 2,750,964](images/ees-40-pumps.svg)

Now **solar** wins. This is exactly why governments give tax credits: to change your answer.

## Borrowed money and tax
<!-- bite: 95522c9a-079e-43d5-a03f-91dc81f634a1 -->

If you borrow to buy the machine, the interest you pay is an expense. So it makes your tax smaller too. (The part of the loan you pay back is not an expense. It was never your money.)

$$\text{Cost of the loan after tax} = i \times (1 - T)$$

> **The after-tax cost of debt is the interest rate on a loan after subtracting the tax that the interest saves.**

**Debt** means money you owe. This is why many businesses borrow even when they have money of their own.

## Worked example 5: what a 20% loan really costs
<!-- bite: d28ac104-8bd0-4108-ba03-93e08d1fb4a8 -->

**The question.** A business borrows ₦1,000,000 for one year at 20% interest. The tax rate is 30%. What does the loan really cost, in naira and as a percentage?

**The formula.** $\text{Real cost} = \text{interest} - \text{interest} \times T$

**What we know:** interest = 1,000,000 × 0.20 = ₦200,000, $T$ = 0.30. **What we want:** the real cost = ?

$$\begin{aligned}
\text{Real cost} &= \text{interest} - \text{interest} \times T &&\text{put the values in} \\
\text{Real cost} &= 200{,}000 - 200{,}000 \times 0.30 &&\text{multiply} \\
\text{Real cost} &= 200{,}000 - 60{,}000 &&\text{subtract} \\
\text{Real cost} &= \mathbf{140{,}000}
\end{aligned}$$

![Interest of 200,000 naira on a loan of 1,000,000 naira. The tax saving pays 60,000 of it and the business pays 140,000](images/ees-40-loan.svg)

**Check it** with the short formula: 20 × (1 − 0.30) = 14. So it's **14%**, and 14% of ₦1,000,000 is ₦140,000. The same!

## Your turn
<!-- bite: 07ea97f3-56fc-490a-b965-92d98b5f2706 -->

A printer costs ₦900,000 and lasts 3 years with no salvage value. Depreciation is straight line. It brings ₦420,000 a year before tax. The tax rate is 30% and the after-tax MARR is 10%, so $(P/A, 10\%, 3)$ = 2.4869. Should you buy it?

<details><summary>Check</summary>

$D$ is 900,000 ÷ 3 = ₦300,000 a year.

The tax is (420,000 − 300,000) × 0.30 = ₦36,000, so $ATCF$ is 420,000 − 36,000 = ₦384,000.

The present worth of the money is 384,000 × 2.4869 = ₦954,970. Take away the price: 954,970 − 900,000 = **₦54,970**. It's above zero, so buy it.

</details>

## Common pitfalls
<!-- bite: 06e5a18f-c109-4ace-a99d-395300d4b254 -->

1. **Subtracting depreciation from the cash.** It only goes in to find the tax.
2. **Using the before-tax MARR.** After-tax cash needs an after-tax MARR.
3. **Forgetting the tax on the sale.** Compare the selling price with the book value every time.
4. **Taking a tax credit through the tax rate.** ₦600,000 of credit saves ₦600,000, not 30% of it.
5. **Counting the loan repayment as an expense.** Only the interest reduces your tax.
6. **Taking interest out of the cash flow and also using a MARR.** The MARR already pays for the money you use. Leave the interest out unless the question asks for the owner's view.

## Limits: tax is somebody's law
<!-- bite: 4afbeed6-c324-41dc-b240-b81f7cf30b22 -->

1. **The tax rate can change** in the middle of your project. Try the sums again with a higher rate, as in [[engineering-economics/25-sensitivity-analysis|sensitivity analysis]].
2. **You need a profit to save tax.** A business that makes a loss pays no tax this year, so its savings must wait. Our examples expect the whole business to be making a profit.
3. **The law chooses the depreciation.** Nigeria uses **capital allowances**, with their own rates, in place of the depreciation in your books. Use the numbers that the question gives you.
4. **When can you skip tax?** When you compare quickly, or for a body that pays no tax, such as a government agency.

## Check your understanding
<!-- bite: 5f7d7393-5a20-44b7-9497-fdde69ef9f7e -->

Try each one before you open the answer.

1. <!-- q: mcq id="1ed83f61" -->
   In an after-tax analysis, why is depreciation subtracted before finding the tax, but not subtracted from the cash?

   - [ ] Because depreciation is always small
   - [x] Because it reduces taxable profit, but no cash is paid out for it
   - [ ] Because the tax office pays it back
   - [ ] Because it is already inside the MARR

   <details><summary>Answer</summary>

   Depreciation makes the taxable profit smaller, so it changes the tax. But nobody receives that money, so your cash doesn't fall by it.

   </details>

2. <!-- q: mcq id="0139fd34" -->
   A machine with a book value of ₦500,000 is sold for ₦350,000. The tax rate is 30%, and the business makes a good profit. What happens to its tax?

   - [ ] It pays ₦45,000 more
   - [x] It pays ₦45,000 less
   - [ ] It pays ₦105,000 more
   - [ ] Nothing changes

   <details><summary>Answer</summary>

   It lost ₦150,000 on the sale. The loss makes the taxable profit smaller, so the tax falls by 150,000 × 0.30 = ₦45,000.

   </details>

3. <!-- q: mcq id="07351f83" -->
   Which of these saves a business the most tax, if the tax rate is 25%?

   - [ ] ₦1,000,000 of depreciation
   - [ ] ₦1,000,000 of diesel
   - [ ] ₦1,000,000 of interest on a loan
   - [x] A tax credit of ₦1,000,000

   <details><summary>Answer</summary>

   The credit comes straight off the tax, so it saves ₦1,000,000. The other three only reduce the profit, so each saves ₦250,000.

   </details>

4. <!-- q: open id="98642007" -->
   Why can two options change places when you compare them after tax instead of before tax? Give two reasons. (4 marks)

   <details><summary>Answer</summary>

   1. **Running costs and first costs are treated differently.** A running cost reduces tax in the same year, but the price of a machine reduces tax slowly, through depreciation. So the option with high running costs is helped sooner.
   2. **Tax credits and depreciation rules can favour one option.** For example, a tax credit on solar equipment lowers the cost of the solar option only.

   You can also say that a sale above or below the book value brings a tax or a saving for one option and not the other.

   </details>

## Check your understanding: worked problems
<!-- bite: d58668e8-84ec-493a-b902-95f31907e075 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="ee5aa59e" answer="780000" accept="780,000|₦780,000" -->
   A machine brings ₦900,000 a year before tax. Its depreciation is ₦500,000 a year and the tax rate is 30%. What is the after-tax cash flow of one year, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   ATCF &= BTCF - (BTCF - D) \times T &&\text{put the values in} \\
   ATCF &= 900{,}000 - (900{,}000 - 500{,}000) \times 0.30 &&\text{subtract inside the bracket} \\
   ATCF &= 900{,}000 - 400{,}000 \times 0.30 &&\text{multiply} \\
   ATCF &= 900{,}000 - 120{,}000 &&\text{subtract} \\
   ATCF &= \mathbf{780{,}000}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="194acb90" answer="75.42" sigfigs="3" tolerance="0.1" -->
   A machine costs ₦2,000 thousand and gives ₦600 thousand a year after tax for 4 years. It is then sold at its book value of ₦254 thousand. The after-tax MARR is 10%, with $(P/A, 10\%, 4)$ = 3.1699 and $(P/F, 10\%, 4)$ = 0.6830. What is the present worth, in thousands of naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   PW &= ATCF \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
   PW &= 600 \times 3.1699 + 254 \times 0.6830 - 2{,}000 &&\text{multiply} \\
   PW &= 1{,}901.94 + 173.48 - 2{,}000 &&\text{add} \\
   PW &= 2{,}075.42 - 2{,}000 &&\text{subtract} \\
   PW &= \mathbf{75.42}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="fe8e69c5" answer="710000" accept="710,000|₦710,000" -->
   A van with a book value of ₦500,000 is sold for ₦800,000. The tax rate is 30%. How much does the business keep after tax, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Tax on the sale} &= (\text{price} - BV) \times T &&\text{put the values in} \\
   \text{Tax on the sale} &= (800{,}000 - 500{,}000) \times 0.30 &&\text{subtract} \\
   \text{Tax on the sale} &= 300{,}000 \times 0.30 &&\text{multiply} \\
   \text{Tax on the sale} &= 90{,}000
   \end{aligned}$$

   It keeps 800,000 − 90,000 = **₦710,000**.

   </details>

4. <!-- q: exact id="142a6d42" answer="16.8" accept="16.8%" -->
   A company borrows at 24% a year, and its tax rate is 30%. What is the after-tax cost of the loan, as a percentage?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{After-tax cost} &= i \times (1 - T) &&\text{put the values in} \\
   \text{After-tax cost} &= 24 \times (1 - 0.30) &&\text{subtract} \\
   \text{After-tax cost} &= 24 \times 0.70 &&\text{multiply} \\
   \text{After-tax cost} &= \mathbf{16.8}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="372b3dc7" answer="200000" accept="200,000|₦200,000" -->
   A generator costs ₦500,000 a year to run and has ₦500,000 of depreciation a year. The tax rate is 30%. What does it cost in one year after tax, not counting its price, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Yearly cost} &= E \times (1 - T) - D \times T &&\text{put the values in} \\
   \text{Yearly cost} &= 500{,}000 \times 0.70 - 500{,}000 \times 0.30 &&\text{multiply} \\
   \text{Yearly cost} &= 350{,}000 - 150{,}000 &&\text{subtract} \\
   \text{Yearly cost} &= \mathbf{200{,}000}
   \end{aligned}$$

   </details>

## Before moving on
<!-- bite: 6089df85-0cf6-40be-807c-ad09b11539ed -->

You can turn any project into its after-tax cash flow and judge it with an after-tax MARR. If you can explain why a 20% loan costs a business only 14%, move on.

**Next:** [[engineering-economics/41-software-for-engineering-economics|Software for Engineering Economics]]. Your hand is tired, and so is your calculator. Let a spreadsheet do the work.

## Related
<!-- bite: 0f034efc-ba77-4d23-b472-908fc0e86961 -->

- [[engineering-economics/18-depreciation-4|Depreciation 4]]: the tax saving from depreciation, and how the method changes it.
- [[engineering-economics/39-replacement-and-retention-analysis|Replacement and Retention Analysis]]: selling the old machine often brings a tax or a saving.
- [[engineering-economics/10-inflation-2|Inflation 2]]: how rising prices make you pay more tax.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 1e0bf67d-8058-4fae-8f13-ad39c4441e6a -->

**Level:** Beginner.

**Covers:** after-tax cash flow, present worth and rate of return after tax, the after-tax MARR, tax on selling an asset, comparing options with a tax credit, and the after-tax cost of a loan, with five worked examples.

**Source:** standard engineering economics method, for the "after-tax economic analysis" topic. The amounts and tax rates are made-up numbers, not Nigerian tax rates.
