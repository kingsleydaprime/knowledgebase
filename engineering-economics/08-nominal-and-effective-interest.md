---
id: 3eec5625-1a15-4511-8072-c8fd0f4553f3
---

# Nominal and Effective Interest

**12% a year can cost you more than 12%.**

## Before you start
<!-- bite: 74f75a0f-abbe-4981-adff-cfaa5b93dd43 -->

You should have read [[engineering-economics/06-interest-factors-1|Interest Factors 1]], because we use $A/P$ again.

By the end of this lesson you can:

1. find the true yearly rate when interest is added every month, every day or all the time;
2. work out a loan that is paid every month;
3. find how much money can pay for something forever.

## What nominal and effective interest are
<!-- bite: b547f4ea-aeff-48f1-807c-073eda7da878 -->

You borrow ₦100,000. The bank says, "12% a year, compounded monthly." So after one year you owe ₦112,000, right?

No. You owe ₦112,683. Who added the ₦683?

"Compounded monthly" did. The bank doesn't wait for December. It adds 1% every month, so in February you are already paying interest on January's interest. By the end of the year, it is really 12.68%.

So there are two rates. The 12% they told you is the nominal rate:

> **The nominal interest rate is the yearly rate that is quoted, without counting the compounding inside the year.**

The 12.68% you really pay is the effective rate:

> **The effective interest rate is the yearly rate actually earned or paid, after counting the compounding inside the year.**

**Nominal** means "in name only". **Effective** means "what really happens".

## Think of it like this
<!-- bite: 0b3986d7-2991-4588-85e2-29b1158b9566 -->

You buy a phone online for ₦100,000. At the end they add delivery, and you pay ₦103,000. The first price is what they shouted. The second is what left your account.

The nominal rate is the shouted price. The effective rate is what you really pay. When you compare two shops, you compare the final prices.

**Where the picture stops working.** Delivery is a separate charge. With interest, nobody adds a new charge. The extra comes from interest on interest, and it works *for* you when you are the one saving.

## Terms used in nominal and effective interest
<!-- bite: 6c41c80a-52ab-4971-8eff-d580defebf5a -->

1. **Nominal rate ($r$)**: This is the yearly rate that is quoted, such as 12%.
2. **Compounding periods per year ($m$)**: This is how many times interest is added in one year. Monthly is 12, quarterly (every 3 months) is 4, and daily is 365.
3. **Rate per period ($i$)**: This is the interest added each time. It is $r \div m$, so 12% a year compounded monthly is 1% a month.
4. **Effective rate ($i_{\text{eff}}$)**: This is the true yearly rate.
5. **Continuous compounding**: This is interest added at every moment, without stopping.
6. **Capitalised cost**: This is the money needed today to pay for something forever. You will also see it spelled "capitalized".

## The effective rate formula
<!-- bite: 6bea94fd-f099-410f-9ce0-2567fc81505d -->

Follow ₦1 through the year. Each period multiplies it by $\left(1 + \frac{r}{m}\right)$, and that happens $m$ times. At the end, take away the ₦1 you started with. What remains is the interest:

$$i_{\text{eff}} = \left(1 + \frac{r}{m}\right)^m - 1$$

It is only $F = P(1 + i)^n$ from [[engineering-economics/05-time-value-of-money-2|lesson 05]], with small periods in place of years.

If interest is added once a year, then $m = 1$, and the formula gives $i_{\text{eff}} = r$. The two rates are equal. They only separate when $m$ is more than 1.

## Worked example 1: 12% compounded monthly
<!-- bite: ed86871a-b37e-4699-9c39-0e9947ac81dd -->

**The question.** A bank charges 12% a year, compounded monthly. What is the effective rate? What will you owe on ₦100,000 after one year?

**The formula.** $i_{\text{eff}} = \left(1 + \dfrac{r}{m}\right)^m - 1$

**What we know:** $r$ = 0.12, $m$ = 12. **What we want:** $i_{\text{eff}}$ = ?

$$\begin{aligned}
i_{\text{eff}} &= \left(1 + \frac{0.12}{12}\right)^{12} - 1 &&\text{put the values in} \\
i_{\text{eff}} &= (1 + 0.01)^{12} - 1 &&\text{divide} \\
i_{\text{eff}} &= 1.01^{12} - 1 &&\text{add inside the bracket} \\
i_{\text{eff}} &= 1.12683 - 1 &&\text{work out the power} \\
i_{\text{eff}} &= 0.12683 &&\text{subtract}
\end{aligned}$$

The effective rate is **12.68%**. After one year you owe 100,000 × 1.12683 = **₦112,683**.

![What you owe on 100,000 naira after one year at 12 percent. Compounded once a year: 112,000. Compounded monthly: 112,683.](images/ecn451-monthly-or-yearly.svg)

₦683 looks small. On a loan of ₦100 million, it is ₦683,000!

## Worked example 2: which bank is cheaper?
<!-- bite: c5db9c4c-6118-4717-8838-4b843da20083 -->

**The question.** You need a loan. Bank A charges 18% a year, compounded yearly. Bank B charges 17.4% a year, compounded monthly. Which one is cheaper?

B looks cheaper. But one rate is yearly and the other is monthly, so find both effective rates first.

**The formula.** $i_{\text{eff}} = \left(1 + \dfrac{r}{m}\right)^m - 1$

**What we know:** for A, $r$ = 0.18 and $m$ = 1. For B, $r$ = 0.174 and $m$ = 12. **What we want:** $i_{\text{eff}}$ of each = ?

**Bank A:** $m$ = 1, so the effective rate is the same **18%**.

**Bank B:**

$$\begin{aligned}
i_{\text{eff}} &= \left(1 + \frac{0.174}{12}\right)^{12} - 1 &&\text{put the values in} \\
i_{\text{eff}} &= 1.0145^{12} - 1 &&\text{divide, then add} \\
i_{\text{eff}} &= 1.1886 - 1 &&\text{work out the power} \\
i_{\text{eff}} &= 0.1886 &&\text{subtract}
\end{aligned}$$

B is really **18.86%**. So **Bank A is cheaper**, even though its number looks bigger.

![What you owe on 100,000 naira after one year. Bank A, 18 percent compounded yearly: 118,000. Bank B, 17.4 percent compounded monthly: 118,857.](images/ecn451-two-banks.svg)

Never compare nominal rates. Compare effective rates.

## Does it help to add interest more often?
<!-- bite: 81778589-0c49-4108-97d5-7fc974c0cb06 -->

If monthly is more than yearly, is daily much more than monthly? Try 12% each way:

| Interest is added | $m$ | Effective rate |
| --- | --- | --- |
| Once a year | 1 | 12.00% |
| Every 6 months | 2 | 12.36% |
| Every 3 months | 4 | 12.55% |
| Every month | 12 | 12.68% |
| Every day | 365 | 12.75% |

![The extra above 12 percent grows from 0 for yearly, to 0.36, 0.55, 0.68 and 0.75 percent for daily, and stays at 0.75 for continuous compounding.](images/ecn451-how-often.svg)

It keeps rising, but by less and less. From yearly to monthly you gain 0.68%. From monthly to daily you gain only 0.07%. There is a ceiling, and we are close to it.

## Continuous compounding
<!-- bite: f75a6b8e-7a00-4878-8b47-4f7fcd9efde5 -->

What if interest is added every second, and even faster? Then we reach the ceiling. That is **continuous compounding**, and the formulas become simple:

$$i_{\text{eff}} = e^r - 1 \qquad\qquad F = Pe^{rn}$$

The letter $e$ is a fixed number, about 2.718. It is like $\pi$: your calculator already has it, on the $e^x$ key.

At 12%: $e^{0.12} - 1$ = 1.1275 − 1 = 0.1275, which is **12.75%**. That is the last column in the picture above.

**A quick example.** You save ₦25,000 for 4 years at 6%, compounded continuously:

$$\begin{aligned}
F &= 25{,}000 \times e^{0.06 \times 4} &&\text{put the values in} \\
F &= 25{,}000 \times e^{0.24} &&\text{multiply the power} \\
F &= 25{,}000 \times 1.27125 &&\text{use the } e^x \text{ key} \\
F &= \mathbf{31{,}781} &&\text{multiply, to the nearest naira}
\end{aligned}$$

To come back to today, divide instead: $P = F \div e^{rn}$.

## Worked example 3: a loan paid every month
<!-- bite: 16999b8e-f77b-4154-b8af-bc8310f0757f -->

**The question.** You borrow ₦1,200,000 at 12% a year, compounded monthly. You pay it back in equal monthly payments for 3 years. How much is each payment?

The payments are monthly, so **count everything in months**.

**The formula.** $A = P \times (A/P, i, n)$, where $(A/P, i, n) = \dfrac{i(1 + i)^n}{(1 + i)^n - 1}$

**What we know:** $P$ = ₦1,200,000, $i$ = 0.12 ÷ 12 = 0.01 a month, $n$ = 3 × 12 = 36 months. **What we want:** $A$ = ?

$$\begin{aligned}
(A/P, 1\%, 36) &= \frac{0.01 \times 1.01^{36}}{1.01^{36} - 1} &&\text{put the values in} \\
(A/P, 1\%, 36) &= \frac{0.01 \times 1.430769}{0.430769} &&1.01^{36} = 1.430769 \\
(A/P, 1\%, 36) &= 0.033214 &&\text{multiply, then divide}
\end{aligned}$$

$$\begin{aligned}
A &= 1{,}200{,}000 \times 0.033214 &&\text{put the values in} \\
A &= \mathbf{39{,}857} &&\text{multiply, to the nearest naira}
\end{aligned}$$

You pay **₦39,857 every month**. In total that is 36 × 39,857 = ₦1,434,852.

![You borrow 1,200,000 naira and pay back 1,434,852 in 36 monthly payments. The extra 234,852 is interest.](images/ecn451-monthly-loan.svg)

**What if the payments are yearly, but interest is monthly?** Then count in years, and use the effective rate, 12.68%.

## A fund that never finishes
<!-- bite: 83c3b507-c3f7-4926-9e49-a6e20f8fa80d -->

A bridge needs repairs every year, and we want it to stand forever. How much money can pay a bill that never ends? It sounds impossible, but look.

Put ₦5,000,000 in a bank at 9%. Each year it earns 0.09 × 5,000,000 = ₦450,000. Spend only that ₦450,000. The ₦5,000,000 is still there, and next year it does it again. Forever!

![A fund of 5,000,000 naira earns 450,000 naira of interest every year. Only the interest is spent, so the fund stays the same.](images/ecn451-forever-fund.svg)

So the interest must equal the yearly bill: $P \times i = A$. Divide both sides by $i$:

$$P = \frac{A}{i}$$

So one division can answer a bill that has no end.

## Capitalised cost
<!-- bite: 2ec0784a-cb8e-4024-bdb0-f3ffbda2d4b4 -->

That fund pays the yearly bill. But somebody must also build the bridge! Add the first cost, and you have its capitalised cost.

> **Capitalised cost is the present amount needed to pay for a project forever: its first cost, plus the present value of all its future costs.**

$$\text{Capitalised cost} = \text{first cost} + \frac{A}{i}$$

## Worked example 4: a borehole for a village
<!-- bite: 97bbeefc-ee6c-4cd9-9146-bff57f03c549 -->

**The question.** A borehole costs ₦3,000,000 to drill and ₦360,000 a year to maintain, forever. The rate is 9%. How much should a donor give today, so that nobody ever pays again?

**The formula.** Capitalised cost = first cost + $\dfrac{A}{i}$

**What we know:** first cost = ₦3,000,000, $A$ = ₦360,000, $i$ = 0.09. **What we want:** capitalised cost = ?

$$\begin{aligned}
\text{Capitalised cost} &= 3{,}000{,}000 + \frac{360{,}000}{0.09} &&\text{put the values in} \\
\text{Capitalised cost} &= 3{,}000{,}000 + 4{,}000{,}000 &&\text{divide} \\
\text{Capitalised cost} &= \mathbf{7{,}000{,}000} &&\text{add}
\end{aligned}$$

The donor gives **₦7,000,000**: ₦3,000,000 to drill, and ₦4,000,000 to keep in the bank.

![The donor's 7,000,000 naira: 3,000,000 drills the borehole and 4,000,000 stays in the bank to pay for maintenance.](images/ecn451-borehole.svg)

## When it must be replaced again and again
<!-- bite: d67fa663-857d-4921-844c-a89d1ad9cb1f -->

A pump doesn't last forever. You buy a new one every 5 years, forever. How much must you keep for that?

Keep an amount $X$ in the bank. After $n$ years it must buy the new pump, *and still be* $X$, so that it can start again. Call the cost of each replacement $C_R$:

$$\begin{aligned}
X(1 + i)^n &= X + C_R &&\text{it grew: enough for } X \text{ and a pump} \\
X(1 + i)^n - X &= C_R &&\text{take } X \text{ from both sides} \\
X\left[(1 + i)^n - 1\right] &= C_R &&\text{take out } X \\
X &= \frac{C_R}{(1 + i)^n - 1} &&\text{divide}
\end{aligned}$$

![A fund of 163,797 naira grows to 263,797 every 5 years. 100,000 buys a new pump and 163,797 stays, again and again.](images/ecn451-replace-forever.svg)

If you sell the old pump each time, that money helps. So $C_R$ = price − salvage value.

## Worked example 5: a pump, forever
<!-- bite: c30b8f7a-6d46-4afb-8eb0-39840465e085 -->

**The question.** A pump costs ₦120,000 and lasts 5 years. Then you sell it for ₦20,000 and buy the same kind again, forever. It costs ₦30,000 a year to run. The rate is 10%. What is its capitalised cost?

**The formula.** Capitalised cost = first cost + $\dfrac{C_R}{(1 + i)^n - 1}$ + $\dfrac{A}{i}$

**What we know:** first cost = ₦120,000, $C_R$ = 120,000 − 20,000 = ₦100,000, $n$ = 5, $A$ = ₦30,000, $i$ = 0.10. **What we want:** capitalised cost = ?

$$\begin{aligned}
\text{Cost} &= 120{,}000 + \frac{100{,}000}{1.1^5 - 1} + \frac{30{,}000}{0.10} &&\text{put the values in} \\
\text{Cost} &= 120{,}000 + \frac{100{,}000}{0.61051} + \frac{30{,}000}{0.10} &&1.1^5 = 1.61051 \\
\text{Cost} &= 120{,}000 + 163{,}797 + 300{,}000 &&\text{divide each one} \\
\text{Cost} &= \mathbf{583{,}797} &&\text{add}
\end{aligned}$$

**₦583,797** today buys the first pump, replaces it every 5 years and runs it, forever.

![Three parts of the capitalised cost: 120,000 naira for the first pump, 163,797 for all the replacements and 300,000 for the running cost.](images/ecn451-pump-forever.svg)

## Common pitfalls
<!-- bite: 13319fba-5df6-4e8d-abc8-b6d654d6b62a -->

1. **Comparing nominal rates.** Change them to effective rates first.
2. **Mixing months and years.** If $i$ is for one month, $n$ must be in months. For 3 years, that is 36, not 3.
3. **Using 12% as the monthly rate.** Divide by 12 first. 12% a *month* is a disaster!
4. **Forgetting the first cost.** $A/i$ pays only the yearly bill.
5. **Using the full price for each replacement.** If you sell the old one, take away its salvage value.

## Limits: forever is a long time
<!-- bite: b23dcded-1c6f-4f30-b40a-d8b027c6da3e -->

1. **Capitalised cost depends strongly on the rate.** ₦360,000 a year needs ₦4,000,000 at 9%, but ₦8,000,000 at 4.5%.
2. **Prices don't stay still.** Repairs that cost ₦360,000 today will cost more in 20 years. That is inflation.
3. **No bank really adds interest every moment.** Continuous compounding is the ceiling, and it makes some sums easier.
4. **"Nominal" has another meaning.** With inflation, a nominal rate is one that still has inflation inside it. Look at what the question is talking about.

## Check your understanding
<!-- bite: 337c570e-b534-4c36-9f29-90978d6018c3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="11ad06af" -->
   A bank says "15% a year, compounded quarterly". What is the 15%?

   - [x] The nominal rate
   - [ ] The effective rate
   - [ ] The rate per quarter
   - [ ] The capitalised cost

   <details><summary>Answer</summary>

   The nominal rate. It is the rate that is quoted. The effective rate will be a little higher.

   </details>

2. <!-- q: mcq id="04020a90" -->
   A 2-year loan is at 12% a year, compounded monthly, with monthly payments. Which i and n should you use in the A/P factor?

   - [ ] i = 12%, n = 2
   - [ ] i = 12%, n = 24
   - [x] i = 1%, n = 24
   - [ ] i = 1%, n = 2

   <details><summary>Answer</summary>

   i = 1% and n = 24. The payments are monthly, so count everything in months: 12% ÷ 12 = 1%, and 2 × 12 = 24.

   </details>

3. <!-- q: mcq id="5af9f06c" -->
   When are the nominal rate and the effective rate equal?

   - [ ] When interest is added every day
   - [ ] When interest is added every month
   - [x] When interest is added once a year
   - [ ] Never

   <details><summary>Answer</summary>

   When interest is added once a year. Then m = 1, and there is no interest on interest inside the year.

   </details>

4. <!-- q: open id="469a6e95" -->
   Define capitalised cost, and explain why a yearly cost A that lasts forever needs only A/i today. (4 marks)

   <details><summary>Answer</summary>

   Capitalised cost is the present amount needed to pay for a project forever: its first cost, plus the present value of all its future costs.

   If you keep P in a bank at a rate i, it earns P × i every year. When P × i is equal to A, the interest alone pays the yearly cost. The money P is never touched, so it can pay forever. So P = A/i.

   </details>

## Check your understanding: worked problems
<!-- bite: 60ac5da2-ae7f-4e21-8e07-adc00624f40a -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="df9fde27" answer="0.0824322" sigfigs="3" accept="8.24%|8.24|8.2%|8.243|8.243%" -->
   A savings account pays 8% a year, compounded quarterly. What is the effective yearly rate? Write it as a decimal or a percentage.

   <details><summary>Answer</summary>

   $i_{\text{eff}} = \left(1 + \dfrac{r}{m}\right)^m - 1$

   - (1 + 0.08 ÷ 4)⁴ − 1
   - 1.02⁴ − 1
   - 1.0824 − 1 = 0.0824, which is **8.24%**

   </details>

2. <!-- q: exact id="323658d5" answer="0.195618" sigfigs="3" accept="19.56%|19.6%|19.56|19.6" -->
   A loan is at 18% a year, compounded monthly. What is the effective yearly rate? Write it as a decimal or a percentage.

   <details><summary>Answer</summary>

   - (1 + 0.18 ÷ 12)¹² − 1
   - 1.015¹² − 1
   - 1.1956 − 1 = 0.1956, which is **19.56%**

   </details>

3. <!-- q: exact id="0274be5c" answer="28619.76" sigfigs="4" tolerance="5" -->
   You borrow ₦900,000 at 9% a year, compounded monthly. You pay it back in 36 equal monthly payments. How much is each payment, in naira?

   <details><summary>Answer</summary>

   Count in months: i = 0.09 ÷ 12 = 0.0075, and n = 36.

   - 1.0075³⁶ = 1.308645
   - $A/P$ = (0.0075 × 1.308645) ÷ 0.308645 = 0.0318
   - A = 900,000 × 0.0318 = **₦28,620**

   </details>

4. <!-- q: exact id="72693226" answer="14918.25" sigfigs="4" tolerance="5" -->
   ₦10,000 is saved for 5 years at 8% a year, compounded continuously. What does it become, in naira?

   <details><summary>Answer</summary>

   $F = Pe^{rn}$

   - $10{,}000 \times e^{0.08 \times 5}$
   - $10{,}000 \times e^{0.4}$
   - 10,000 × 1.4918 = **₦14,918**

   </details>

5. <!-- q: exact id="9d4152bd" answer="2500000" accept="2,500,000|₦2,500,000|N2,500,000" -->
   A town wants a fund that pays ₦200,000 a year for a bridge, forever, without touching the fund itself. The rate is 8%. How much must it keep, in naira?

   <details><summary>Answer</summary>

   $P = A/i$

   - 200,000 ÷ 0.08 = **₦2,500,000**

   </details>

6. <!-- q: exact id="8c070062" answer="81372.70" sigfigs="4" tolerance="5" -->
   A machine costs ₦50,000 and lasts 10 years, with no salvage value. It will be replaced every 10 years, forever. The rate is 10%. What is its capitalised cost, in naira?

   <details><summary>Answer</summary>

   Capitalised cost = first cost + $\dfrac{C_R}{(1 + i)^n - 1}$

   - 1.1¹⁰ − 1 = 2.59374 − 1 = 1.59374
   - 50,000 ÷ 1.59374 = 31,373
   - 50,000 + 31,373 = **₦81,373**

   </details>

## Before moving on
<!-- bite: d2128052-1b83-46e1-bf62-c4860a4383fa -->

You can find the true yearly rate, work out a monthly loan, and find the money that pays a bill forever. If you can explain where the extra ₦683 came from, move on.

**Next:** [[engineering-economics/09-inflation-1|Inflation 1]]. Interest makes your money grow, but prices are growing too. If your money grows by 10% and rice grows by 15%, did you gain anything?

## Related
<!-- bite: fa6a7c9b-6d43-4a74-9dc0-6b93eb254de0 -->

- [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]]: choosing between two projects by their value today.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: b5379d6c-1986-4be8-bad7-98d9691bebb4 -->

**Level:** Beginner.

**Covers:** nominal and effective interest, monthly loans, continuous compounding, and capitalised cost with and without replacement, with five worked examples: a monthly rate, two banks, a monthly loan, a borehole and a pump.

**Source:** the author's own GEG 501 note, sections 5 and 14.5. The amounts are made-up numbers.
