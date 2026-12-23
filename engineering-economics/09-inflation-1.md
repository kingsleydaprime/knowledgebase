---
id: f0d3de4f-78a0-46c3-8dfc-e1271500ef5f
---

# Inflation 1: Inflation, Real Values and the Fisher Equation

**Your money can grow every year and still buy less.**

## Before you start
<!-- bite: 2bf67398-2db0-4050-892f-52a63551ca94 -->

You should have read [[engineering-economics/05-time-value-of-money-2|Time Value of Money 2]], because we move money over many years. One example uses the MARR, which is the lowest rate of return a company will accept.

By the end of this lesson you can:

1. say what inflation is, and find the inflation rate;
2. change a nominal value into a real value, and back;
3. find a real or a nominal interest rate with the Fisher equation;
4. pick the right rate for real and for nominal cash flows.

## What inflation is
<!-- bite: 47f3b7d9-9742-4e5c-9270-72ffd7f7f452 -->

You have ₦800,000, and a bag of rice costs ₦80,000. You can buy 10 bags. But you put the money in a bank that pays 10%.

After one year you have ₦880,000. You are happy! Then you go to the market, and a bag is now ₦92,000. Your money buys only 9 and a half bags. You have more naira, but less rice.

If only rice went up, that is just rice. But when almost everything keeps going up, that is inflation.

> **Inflation is a sustained increase in the general price level of goods and services over time, which reduces the purchasing power of money.**

**Sustained** means it continues, not one jump. **General** means most things, not one thing. **Price level** is how high prices are overall. **Purchasing power** is how much your money can buy.

## Think of it like this
<!-- bite: 0fcb0c9e-b0ae-47a8-9f94-5c1aab408161 -->

You are walking up an escalator that is moving down. Your steps are the interest. The escalator is inflation.

If you climb 10 steps and it takes you down 15, you worked hard, but you are lower than where you started. To know if you really went up, you must look at both.

**Where the picture stops working.** On an escalator you just subtract the steps. With money, both things multiply, so subtracting is only nearly right. You will soon see why.

## Terms used in inflation
<!-- bite: 4c0dda97-094b-49a1-8394-636ff22ad79d -->

1. **Inflation rate ($f$)**: This is how fast prices rise in a year, such as 15%.
2. **Deflation**: This is when prices keep falling. The inflation rate is negative.
3. **Price index**: This is one number that shows how high prices are, compared with a chosen year.
4. **Base year**: This is the chosen year that you compare with.
5. **Nominal value**: This is the naira you really count in your hand.
6. **Real value**: This is what that money can buy, measured in the prices of the base year.
7. **Nominal interest rate**: This is the rate the bank writes on the paper.
8. **Real interest rate**: This is how fast your purchasing power grows.

In an earlier lesson, *nominal rate* meant a yearly rate before compounding. Here it means a rate with inflation inside it. The same word, two jobs!

## Measuring inflation
<!-- bite: 5de034fb-9aa1-441f-9e6f-72cc314b0ca4 -->

You can't check every price in the country. So people take a basket of things that families buy, such as food, rent and transport. They find its price every month and turn it into one number, a price index.

Then the inflation rate is how much the index grew, out of where it started:

$$f = \frac{\text{index now} - \text{index before}}{\text{index before}} \times 100$$

There are three indices you should know:

1. **Consumer price index (CPI)**: the things families buy. This is the one you hear in the news.
2. **Producer price index (PPI)**: what producers are paid for their goods, before they reach the shop.
3. **GDP deflator**: everything produced in the country.

## Worked example 1: the inflation rate
<!-- bite: 48474c91-67e1-4156-92ba-1194bed80218 -->

**The question.** The consumer price index was 120 last year. This year it is 132. (a) What is the inflation rate? (b) In another country, the index went from 210 to 199.5. What is the rate there?

**The formula.** $f = \dfrac{\text{index now} - \text{index before}}{\text{index before}} \times 100$

**What we know:** the indices. **What we want:** $f$ = ?

$$\begin{aligned}
\text{(a)}\quad f &= \frac{132 - 120}{120} \times 100 &&\text{put the values in} \\
f &= \frac{12}{120} \times 100 = \mathbf{10\%} &&\text{prices rose}
\end{aligned}$$

$$\begin{aligned}
\text{(b)}\quad f &= \frac{199.5 - 210}{210} \times 100 &&\text{put the values in} \\
f &= \frac{-10.5}{210} \times 100 = \mathbf{-5\%} &&\text{prices fell}
\end{aligned}$$

![The price index rises from 120 to 132. The extra 12 is 10 percent of 120.](images/ecn451-price-index.svg)

The minus sign is not a mistake. That country has deflation.

The index rose by 12 **points**, but the rate is 10%, because the 12 is out of 120.

## What causes inflation?
<!-- bite: 595c095f-b362-43cd-b544-a6f1f278093b -->

1. **Demand-pull:** too many buyers want too few goods. In December everybody wants chicken, so the seller raises the price.
2. **Cost-push:** it costs more to make things. Fuel goes up, so transport goes up, so tomatoes go up.
3. **Built-in:** workers ask for more pay because prices rose. Bosses raise prices to pay them. Then workers ask again! This is called a **wage-price spiral**.

People also name inflation by its speed. From slowest to fastest: **creeping**, **walking**, **galloping** and **hyperinflation**. In hyperinflation, prices can double in days or weeks.

## Nominal and real values
<!-- bite: 4692000b-7147-45f0-a156-b2f9a48277b2 -->

So a bigger number is not always more money. To be fair, take the rising prices out:

$$\text{Real value} = \frac{\text{nominal value}}{\text{price index}}$$

Here the index is written as a decimal. If prices are 20% higher than the base year, it is 1.2.

> **A nominal value is measured in the prices of its own year. A real value is measured in the constant prices of a base year.**

**Constant prices** means you pretend prices never changed after the base year.

If prices rise by the same rate $f$ every year, then after $t$ years the index is $(1 + f)^t$. So:

$$\text{Real value} = \frac{\text{nominal value}}{(1 + f)^t} \qquad \text{Nominal value} = \text{real value} \times (1 + f)^t$$

It is compound interest again, but for prices.

## Worked example 2: a pay rise that is not a rise
<!-- bite: 8941a380-4e05-4786-b62f-47f6145a2113 -->

**The question.** Your salary went up from ₦150,000 to ₦165,000 a month. In the same time, prices rose by 20%. What is your new salary worth in the old prices?

**The formula.** $\text{Real value} = \dfrac{\text{nominal value}}{\text{price index}}$

**What we know:** nominal value = ₦165,000, price index = 1.2. **What we want:** the real value = ?

$$\begin{aligned}
\text{Real value} &= \frac{165{,}000}{1.2} &&\text{put the values in} \\
\text{Real value} &= \mathbf{137{,}500} &&\text{divide}
\end{aligned}$$

![The old salary is 150,000 naira. The new one is 165,000, but it buys only what 137,500 bought before.](images/ecn451-pay-rise.svg)

They clapped for you at the office. But your new salary buys only what **₦137,500** bought before. You are poorer than when you had ₦150,000!

## Worked example 3: the price of the next oven
<!-- bite: e9f93371-2531-491b-9045-c31ea265e630 -->

**The question.** An oven costs ₦2,500,000 today. Prices rise by 10% a year. What will the same oven cost in 5 years?

**The formula.** $\text{Nominal value} = \text{real value} \times (1 + f)^t$

**What we know:** real value = ₦2,500,000 (today's price), $f$ = 0.10, $t$ = 5. **What we want:** the nominal value = ?

$$\begin{aligned}
\text{Nominal value} &= 2{,}500{,}000 \times 1.1^5 &&\text{put the values in} \\
\text{Nominal value} &= 2{,}500{,}000 \times 1.61051 &&\text{work out the power} \\
\text{Nominal value} &= \mathbf{4{,}026{,}275} &&\text{multiply}
\end{aligned}$$

![The price of the same oven: 2,500,000 naira today, then 2,750,000, 3,025,000, 3,327,500, 3,660,250 and 4,026,275 in year 5.](images/ecn451-next-oven.svg)

It is the same oven, with the same work inside. But if you save only ₦2,500,000, you will be **₦1,526,275** short.

## The real interest rate
<!-- bite: 4b732b34-5b37-425d-bee7-360baf912dca -->

Go back to the bank and the rice. The bank's rate does two jobs. First it must cover the rising prices. Only what remains makes you richer. The two multiply:

$$1 + i_{\text{nominal}} = (1 + i_{\text{real}})(1 + f)$$

> **The Fisher equation says that one plus the nominal interest rate equals one plus the real interest rate, times one plus the inflation rate.**

It is named after Irving Fisher, an American economist.

To find the real rate, divide both sides by $(1 + f)$, then subtract 1:

$$i_{\text{real}} = \frac{1 + i_{\text{nominal}}}{1 + f} - 1$$

Write every rate as a decimal first. So 10% becomes 0.10, and $1 + 0.10 = 1.10$.

## Worked example 4: did the bank make you richer?
<!-- bite: da786c67-9242-43c4-859c-d801353c6ed3 -->

**The question.** The bank paid you 10%, and the price of rice rose by 15%. What was your real interest rate, measured in rice?

**The formula.** $i_{\text{real}} = \dfrac{1 + i_{\text{nominal}}}{1 + f} - 1$

**What we know:** $i_{\text{nominal}}$ = 0.10, $f$ = 0.15. **What we want:** $i_{\text{real}}$ = ?

$$\begin{aligned}
i_{\text{real}} &= \frac{1.10}{1.15} - 1 &&\text{put the values in} \\
i_{\text{real}} &= 0.9565 - 1 &&\text{divide} \\
i_{\text{real}} &= -0.0435 = \mathbf{-4.35\%} &&\text{subtract}
\end{aligned}$$

![Bags of rice: 10 bags before saving, and about 9.57 bags after one year in the bank.](images/ecn451-rice-bags.svg)

**Check it.** ₦880,000 ÷ ₦92,000 = 9.565 bags. You started with 10, so you lost 4.35% of your rice. The two answers agree.

Inflation was faster than the bank. When that happens, the real rate is **negative**.

## The quick way, and when it lies
<!-- bite: b97d03d2-1ae4-4bc9-9493-48ae2fad8df5 -->

Many people only subtract:

$$i_{\text{real}} \approx i_{\text{nominal}} - f$$

The sign $\approx$ means *is about*. When the rates are small, this is fine. See what happens when they grow:

| Nominal | Inflation | Quick answer | True answer |
| --- | --- | --- | --- |
| 5% | 2% | 3% | 2.94% |
| 15% | 10% | 5% | 4.55% |
| 40% | 30% | 10% | 7.69% |

In a country with high inflation, the quick way makes you feel richer than you are. In an exam, use the Fisher equation unless the question tells you to approximate.

## Worked example 5: from a real MARR to a nominal MARR
<!-- bite: ba81b055-dd94-4824-b9e7-2a380bdd2437 -->

**The question.** A company wants a real MARR of 8% a year. Inflation is 15%. What nominal MARR should it use?

**The formula.** $1 + i_{\text{nominal}} = (1 + i_{\text{real}})(1 + f)$

**What we know:** $i_{\text{real}}$ = 0.08, $f$ = 0.15. **What we want:** $i_{\text{nominal}}$ = ?

$$\begin{aligned}
1 + i_{\text{nominal}} &= 1.08 \times 1.15 &&\text{put the values in} \\
1 + i_{\text{nominal}} &= 1.242 &&\text{multiply} \\
i_{\text{nominal}} &= 0.242 = \mathbf{24.2\%} &&\text{subtract 1}
\end{aligned}$$

![100 naira grows by the real rate to 108, then by inflation to 124.20. Together that is 24.2 percent.](images/ecn451-real-then-inflation.svg)

If you only add, you get 8% + 15% = 23%. Where is the other 1.2%? It is 0.08 × 0.15 = 0.012. Prices also rise on the 8% that you gained.

So you can write it in one line. Many books call the answer the **combined rate**, $d$:

$$d = i_{\text{real}} + f + i_{\text{real}} \times f$$

## Which rate goes with which money?
<!-- bite: 8ccd71a2-fcc5-4622-a068-9bb57c24a628 -->

When you bring future money back to today, ask first: is this amount real or nominal? Then match it:

1. **Nominal cash flow → nominal rate.** Both have inflation inside.
2. **Real cash flow → real rate.** Both have inflation taken out.

How do you know which one you have?

1. "The contract will pay ₦600,000 in year 3." That is the amount on the cheque, so it is **nominal**.
2. "It will cost ₦600,000 **in today's prices**." That is **real**.

If you mix them, the answer is wrong:

1. Real cash with a nominal rate takes inflation out **twice**. The project looks too bad.
2. Nominal cash with a real rate **never** takes it out. The project looks too good.

## Worked example 6: one payment, two right ways
<!-- bite: 35d1cb34-85c5-4841-849f-4da9e96f64be -->

**The question.** In 3 years you will get a payment worth ₦500,000 in today's prices. The real rate is 10% and inflation is 6%. Find its present worth with real money, then with nominal money.

**The formula.** $PW = \dfrac{F}{(1 + \text{rate})^n}$, with the rate that matches $F$

**What we know:** real $F$ = ₦500,000, $n$ = 3, $i_{\text{real}}$ = 0.10, $f$ = 0.06. **What we want:** $PW$ = ?

**Real with real:**

$$PW = \frac{500{,}000}{1.10^3} = \frac{500{,}000}{1.331} = \mathbf{375{,}657}$$

**Nominal with nominal:**

$$\begin{aligned}
\text{Nominal } F &= 500{,}000 \times 1.06^3 = 595{,}508 &&\text{the naira you will count} \\
i_{\text{nominal}} &= 1.10 \times 1.06 - 1 = 0.166 &&\text{Fisher} \\
PW &= \frac{595{,}508}{1.166^3} = \mathbf{375{,}657} &&\text{the same!}
\end{aligned}$$

![Two roads to the same present worth of 375,657 naira: 500,000 real naira divided by 1.10 three times, or 595,508 nominal naira divided by 1.166 three times.](images/ecn451-two-roads-home.svg)

**The mistake.** If you divide the real ₦500,000 by $1.166^3$, you get ₦315,409. You lose ₦60,248 only because you mixed them.

## Common pitfalls
<!-- bite: 39aa56f4-cc5e-4f0c-b440-c61954cfbfc2 -->

1. **Reading index points as percent.** From 120 to 132 is 12 points, but 10%.
2. **Dividing by the new index.** Divide by where you **started**.
3. **Multiplying to find a real value.** When prices rise, the real value is smaller. Divide.
4. **Subtracting when the rates are large.** Use the Fisher equation.
5. **Forgetting the last part of $d$.** It is $i + f + i \times f$, not only $i + f$.
6. **Mixing real and nominal.** Match the money and the rate.

## Limits: one number for a whole country
<!-- bite: 29691045-62c5-4e65-b050-c138c2eabd53 -->

1. **Your basket is not the average basket.** If you spend most of your money on food and food rises fastest, your own inflation is higher than the news says.
2. **Different indices give different answers.** CPI, PPI and the GDP deflator look at different things. Always say which one you used.
3. **Next year's inflation is a guess.** The Fisher equation is exact, but only for the $f$ you give it.
4. **Prices don't rise together.** Diesel can rise by 40% while a phone gets cheaper. For a project, ask about the prices that matter to it.

## Check your understanding
<!-- bite: dd2aef45-8245-4091-ac38-abf356a0d3ad -->

Try each one before you open the answer.

1. <!-- q: mcq id="d1031a03" -->
   Workers win a big pay rise, firms raise prices to cover it, and workers then demand another pay rise. What type of inflation is this?

   - [ ] Demand-pull
   - [ ] Cost-push
   - [x] Built-in (wage-price spiral)
   - [ ] Hyperinflation

   <details><summary>Answer</summary>

   Built-in inflation. Higher wages raise prices, and higher prices raise wages, again and again.

   </details>

2. <!-- q: mcq id="7c2e90d5" -->
   Your savings account pays 12% a year, and inflation is 18%. What is happening to your savings?

   - [ ] You have fewer naira, and they buy less
   - [x] You have more naira, but they buy less
   - [ ] You have more naira, and they buy more
   - [ ] Nothing changes

   <details><summary>Answer</summary>

   You have more naira, but they buy less. Prices rise faster than the bank pays, so the real interest rate is negative.

   </details>

3. <!-- q: mcq id="f4a16b38" -->
   An engineer estimates that a repair in year 4 will cost ₦900,000 in today's prices. Which rate should bring this amount to the present?

   - [x] The real rate
   - [ ] The nominal rate
   - [ ] The inflation rate
   - [ ] The real rate plus twice the inflation rate

   <details><summary>Answer</summary>

   The real rate. "In today's prices" means that the amount is real, so inflation is already taken out of it.

   </details>

4. <!-- q: open id="0864f291" -->
   Why are both the words "sustained" and "general" needed in the definition of inflation? (2 marks)

   <details><summary>Answer</summary>

   1. **Sustained** means the rise continues over time. One jump in prices is not inflation.
   2. **General** means most goods and services rise. If only tomatoes go up after a bad harvest, that is not inflation.

   </details>

5. <!-- q: open id="2d8b57fe" -->
   State the rule for matching cash flows with interest rates under inflation, and say what goes wrong in each case when the rule is broken. (4 marks)

   <details><summary>Answer</summary>

   Discount nominal cash flows with a nominal rate, and real cash flows with a real rate.

   1. Nominal cash flows with a real rate: inflation is never taken out, so the present worth is too high.
   2. Real cash flows with a nominal rate: inflation is taken out twice, so the present worth is too low.

   The Fisher equation changes one rate into the other.

   </details>

## Check your understanding: worked problems
<!-- bite: 518353a6-ac12-454c-beb5-47e82854b0b3 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="ab5e584f" answer="10" accept="10%|0.1|0.10" -->
   A country's consumer price index was 250 last year and is 275 this year. What is the inflation rate, in percent?

   <details><summary>Answer</summary>

   $f = \dfrac{\text{index now} - \text{index before}}{\text{index before}} \times 100$

   - (275 − 250) ÷ 250 × 100
   - 25 ÷ 250 × 100 = **10%**

   </details>

2. <!-- q: exact id="ee1fb51e" answer="80000" accept="80,000|₦80,000" -->
   A worker's nominal wage is ₦100,000 a month. The price index is 1.25, so prices are 25% above the base year. What is the real wage, in base-year naira?

   <details><summary>Answer</summary>

   $\text{Real value} = \dfrac{\text{nominal value}}{\text{price index}}$

   - 100,000 ÷ 1.25 = **₦80,000**

   </details>

3. <!-- q: exact id="58e3ac07" answer="1728000" accept="1,728,000|₦1,728,000" -->
   A generator costs ₦1,000,000 today, and its price rises by 20% a year. What will it cost in 3 years, in naira?

   <details><summary>Answer</summary>

   $\text{Nominal value} = \text{real value} \times (1 + f)^t$

   - 1,000,000 × 1.2³
   - 1,000,000 × 1.728 = **₦1,728,000**

   </details>

4. <!-- q: exact id="35ed42b8" answer="0.0550459" sigfigs="3" accept="5.50%|5.5%|5.50|5.5" -->
   A bank pays a nominal rate of 15%, and inflation is 9%. Use the Fisher equation to find the real interest rate, as a decimal.

   <details><summary>Answer</summary>

   $i_{\text{real}} = \dfrac{1 + i_{\text{nominal}}}{1 + f} - 1$

   - 1.15 ÷ 1.09 − 1
   - 1.0550 − 1 = **0.0550**, which is 5.50%

   </details>

5. <!-- q: exact id="0ea93ea3" answer="0.134" sigfigs="3" accept="13.4%|13.4" -->
   A firm wants a real return of 8%, and inflation is expected to be 5%. What nominal rate should it use, as a decimal?

   <details><summary>Answer</summary>

   $1 + i_{\text{nominal}} = (1 + i_{\text{real}})(1 + f)$

   - 1.08 × 1.05 = 1.134
   - 1.134 − 1 = **0.134**, which is 13.4%

   </details>

6. <!-- q: exact id="a90d4c62" answer="562208" sigfigs="4" tolerance="100" accept="562,208|₦562,208" -->
   A contract will pay you exactly ₦750,000 in 2 years. The real rate is 10%, and inflation is 5%. What is the present worth of the payment, in naira?

   <details><summary>Answer</summary>

   The ₦750,000 is the amount you will count, so it is nominal. Find the nominal rate first.

   $1 + i_{\text{nominal}} = (1 + i_{\text{real}})(1 + f)$

   - 1.10 × 1.05 = 1.155

   $PW = \dfrac{F}{(1 + i_{\text{nominal}})^n}$

   - 750,000 ÷ 1.155²
   - 750,000 ÷ 1.334025 = **₦562,208**

   </details>

## Before moving on
<!-- bite: f0f96b5d-c8a2-41fc-803f-47e1704210a7 -->

You can measure inflation, move between real and nominal, and use the Fisher equation both ways. If you can explain how you got more naira and less rice, move on.

**Next:** [[engineering-economics/10-inflation-2|Inflation 2]]. Your pay goes up by 20%, and prices go up by 20%, so nothing changed. Then why does the government now take more tax from you?

## Related
<!-- bite: 73bd5509-1231-4901-af17-04787236a147 -->

- [[engineering-economics/08-nominal-and-effective-interest|Nominal and Effective Interest]]: the other meaning of *nominal rate*.
- [[engineering-economics/18-depreciation-4|Depreciation 4]]: what inflation does to the tax saving from depreciation.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 844048a6-f638-4d8e-9435-0f2259dde900 -->

**Level:** Beginner.

**Covers:** what inflation is, its causes, price indices, nominal and real values, the Fisher equation, the combined rate, and matching cash flows with rates, with six worked examples: a price index, a pay rise, the next oven, savings measured in rice, a nominal MARR, and one payment by two ways.

**Source:** the author's own GEG 501 note, section 5 (lecture 3 and the FE review slides). The causes, the price of the next oven and the rule for matching cash flows were filled out from standard engineering economics. The amounts are made-up numbers.
