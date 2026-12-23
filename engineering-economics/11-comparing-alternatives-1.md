---
id: 0647795f-4a46-429e-908e-a61e1b469747
---

# Comparing Alternatives 1: Ground Rules, MARR and Present Worth

**The machine with the lower price can cost you more in the end.**

## Before you start
<!-- bite: 6718b370-7e31-4382-b239-df11bbb0bc04 -->

You should have read [[engineering-economics/06-interest-factors-1|Interest Factors 1]], because we use $P/A$ and $P/F$ all through.

By the end of this lesson you can:

1. tell the three types of alternatives apart;
2. set up a fair comparison, and explain the MARR;
3. use present worth to accept a project, reject it, or choose the best of several.

## What comparing alternatives is
<!-- bite: 2edc102d-0ccb-4876-9607-6939de0ce110 -->

A baker needs an oven. One oven is cheap, but it eats gas and dies in three years. Another costs more, but it lasts six years and uses less gas. Which one should she buy?

She can't just look at the price tags. She must look at *all* the money: what she pays today, what she pays every year, and what comes in. That money moves in different years, so she must first bring it all to the same day.

> **Comparing alternatives means measuring the cash flows of each option at the same point in time and at the same interest rate, so that the best one can be chosen.**

An **alternative** is just one of the options in front of you. A **cash flow** is money coming in or going out.

There are several ways to do the measuring. This lesson teaches the first one: turn everything into today's money.

## Think of it like this
<!-- bite: 837e1498-0e35-4082-a5a9-c0d594e9a693 -->

Two tailors want to sew your school uniform. Tailor A charges ₦10,000, but the uniform tears every term and each repair is ₦3,000. Tailor B charges ₦15,000 and it never tears.

If you look at the first price only, A wins. If you add the repairs for three terms, A costs ₦19,000, and B wins. You compare the *whole* bill.

**Where the picture stops working.** Here we simply added the repairs. When the bills are years apart, you can't do that, because a naira next year is worth less than a naira today. You must bring each one back to today first.

## Terms used in comparing alternatives
<!-- bite: cde529e0-e24a-4012-ba16-a61a46256ee3 -->

1. **First cost ($C_0$)**: This is the money you pay at the start, at year 0.
2. **Net benefit ($A$)**: This is the money that comes in each year, minus the money that goes out that year.
3. **Salvage value ($S$)**: This is what you get when you sell the thing at the end of its life.
4. **Planning horizon**: This is also called the study period. It is the number of years you compare the options over.
5. **MARR**: This is the minimum attractive rate of return. It is the lowest rate you will accept on your money.
6. **Present worth (PW)**: This is also called net present worth (NPW) or net present value (NPV). It is what a whole project is worth today.

## Types of alternatives
<!-- bite: 07ad9495-e764-4cd8-a202-af12b772eb23 -->

Does choosing one option stop you from choosing the other? There are three answers.

1. **Independent alternatives**: You can buy a car and also buy a house. Judge each one on its own.
2. **Mutually exclusive alternatives**: Choosing one means you can't have the other, such as solar panels *or* a generator. Pick the best one.
3. **Contingent alternatives**: One depends on another. A solar battery is useless without solar panels. Judge them together.

![Independent: a car and a house, you can have both. Mutually exclusive: solar panels or a generator, only one. Contingent: the battery needs the solar panels first.](images/ecn451-alternative-types.svg)

## Ground rules before any comparison
<!-- bite: 35f9b05b-6a52-4157-bc90-5d8419378eb7 -->

If two people race, they must run the same distance. It is the same with projects. Four rules keep the race fair:

1. **Compare options that can replace each other.** These are the mutually exclusive ones.
2. **Use the same number of years for each.** This is the planning horizon.
3. **Use the same interest rate for each.** This rate is the MARR.
4. **Count only the money that is still to come.** Money you have already spent is a **sunk cost**. It is gone whichever option you choose, so leave it out.

Suppose the baker paid ₦50,000 last month for advice on ovens. Should that go into the sums? No. She has lost it whether she buys an oven or not.

Rule 2 is the one people forget. We will come back to it.

## MARR (minimum attractive rate of return)
<!-- bite: 1448a86c-8c42-4eda-a9f5-d5692b56817d -->

Your money can already earn 12% a year in a safe place. A friend brings a business that will earn you 9%. Will you take it?

No! You already have something better. For you, 12% is the pass mark.

> **The minimum attractive rate of return (MARR) is the lowest rate of return that a person or an organisation will accept on an investment.**

The **rate of return** is what the money earns in a year, as a percentage. The MARR has other names too: the **hurdle rate**, the **cut-off rate** and the **required rate of return**.

![Three projects against a MARR of 12 percent. The solar panels earn 18 percent and the delivery van earns 14 percent, so they pass. The cold room earns 9 percent, so it fails.](images/ecn451-marr-hurdle.svg)

## What decides the MARR?
<!-- bite: cf19797c-5ccc-43db-869b-1316246ae590 -->

Two companies can have different pass marks. Four things decide it:

1. **Cost of capital**: This is what you pay for the money you use. If the bank charges you 20%, a project that earns 15% makes you poorer.
2. **Expected inflation**: Prices are rising, so your money must earn more just to buy the same things.
3. **Risk of the project**: The more likely it is to go wrong, the more you should ask for.
4. **Opportunity cost**: This is what your next best option would have earned. It was the 12% in the safe place.

Governments usually accept a lower MARR than private companies, because a road doesn't have to make a profit.

One company can also use different rates. Replacing an old bulb with one that uses less power is almost sure to save money, so a low rate will do. Inventing a new product may fail, so it needs a higher one.

## The present worth (PW) method
<!-- bite: a4be292c-b8d5-47a6-a3a9-e9c36ccf7463 -->

Now we have the rules and the rate. Back to the baker. She pays for the oven today, it earns her money every year, and she sells it at the end. Bring all of that back to today. Then take the money out away from the money in.

> **Present worth is the total value today of all the cash flows of a project, money in minus money out, at a given interest rate.**

There are three kinds of money, so the formula has three parts:

$$PW = -C_0 + A\,(P/A, i, n) + S\,(P/F, i, n)$$

1. $-C_0$: the first cost. It goes out, so it is minus.
2. $A\,(P/A, i, n)$: the equal yearly money, today.
3. $S\,(P/F, i, n)$: the salvage value, today.

This is also called **discounted cash flow analysis**, because bringing money back to today is discounting.

## The PW decision rules
<!-- bite: 990e6dc4-84c3-4aa4-9570-dd2dbf7f819d -->

You found the present worth. What does it tell you?

Say your MARR is 12%, and you put in ₦100,000 for one year. To pass, it must give back at least 100,000 × 1.12 = ₦112,000. Look at three projects:

| It gives back | Worth today (÷ 1.12) | PW | It earned |
| --- | --- | --- | --- |
| ₦106,000 | ₦94,643 | −₦5,357 | less than 12% |
| ₦112,000 | ₦100,000 | ₦0 | exactly 12% |
| ₦118,000 | ₦105,357 | +₦5,357 | more than 12% |

So zero is the pass mark:

1. **PW is more than 0:** accept. It earns more than the MARR.
2. **PW is less than 0:** reject. It earns less than the MARR.
3. **PW is exactly 0:** it earns exactly the MARR. You can take it or leave it.

Look at the first row again. It gave back ₦6,000 more than you put in, but the PW is negative. A negative PW doesn't always mean you lost money. It means your money could do better elsewhere.

## Worked example 1: should she buy the oven?
<!-- bite: 13067d47-7be9-49f5-ab5b-e0d929c16ffe -->

**The question.** The oven costs ₦2,500,000. It gives a net benefit of ₦700,000 a year for 5 years, and has a salvage value of ₦300,000. The MARR is 12%. Should she buy it?

![The oven: 2,500,000 naira down at 0, 700,000 up at the end of each of years 1 to 5, and 300,000 up at the end of year 5 when it is sold.](images/ecn451-oven-flow.svg)

**The formula.** $PW = -C_0 + A\,(P/A, i, n) + S\,(P/F, i, n)$

**What we know:** $C_0$ = ₦2,500,000, $A$ = ₦700,000, $S$ = ₦300,000, $i$ = 0.12, $n$ = 5. **What we want:** $PW$ = ?

**The factors.** $(P/A, 12\%, 5)$ = 3.6048 and $(P/F, 12\%, 5)$ = 0.5674.

$$\begin{aligned}
PW &= -2{,}500{,}000 + 700{,}000 \times 3.6048 + 300{,}000 \times 0.5674 &&\text{put the values in} \\
PW &= -2{,}500{,}000 + 2{,}523{,}360 + 300{,}000 \times 0.5674 &&\text{multiply the first pair} \\
PW &= -2{,}500{,}000 + 2{,}523{,}360 + 170{,}220 &&\text{multiply the second pair} \\
PW &= -2{,}500{,}000 + 2{,}693{,}580 &&\text{add the money in} \\
PW &= \mathbf{193{,}580} &&\text{subtract}
\end{aligned}$$

The PW is **₦193,580**. It is more than 0, so **she should buy the oven**.

![The oven costs 2,500,000 naira. What it brings is worth 2,693,580 today: 2,523,360 from the yearly money and 170,220 from selling it.](images/ecn451-oven-worth.svg)

If you keep all the decimals on your calculator, you get ₦193,571. The small difference comes from rounding the factors.

## When the yearly money is not equal
<!-- bite: 87731e83-c354-4618-80fa-0460a918d86e -->

$P/A$ only works when the same amount comes every year. A new shop doesn't behave like that. It starts slowly, does well, then slows down again.

Then there is no shortcut. Bring back each year by itself, and add them up. Call the money of year 1 $CF_1$, the money of year 2 $CF_2$, and so on:

$$PW = -C_0 + \frac{CF_1}{1 + i} + \frac{CF_2}{(1 + i)^2} + \dots + \frac{CF_n}{(1 + i)^n}$$

$CF$ means cash flow. Year 1 is divided once, year 2 is divided twice, and so on.

Textbooks write the same thing in a shorter way:

$$PW = \sum_{t=0}^{n} \frac{CF_t}{(1 + i)^t}$$

Don't let that big E-looking thing scare you. $\Sigma$ just means "add them all up", from year 0 to year $n$. Here $CF_0$ is the first cost, with its minus sign.

## Worked example 2: a shop with uneven money
<!-- bite: 302c7149-9540-42e8-b4d7-b74367ae2f05 -->

**The question.** The baker wants a second shop. It costs ₦1,500,000 to open. It will bring in ₦400,000, ₦600,000, ₦900,000 and ₦300,000 at the ends of years 1 to 4. The MARR is 10%. Should she open it?

**The formula.** $PW = -C_0 + \dfrac{CF_1}{1 + i} + \dfrac{CF_2}{(1 + i)^2} + \dfrac{CF_3}{(1 + i)^3} + \dfrac{CF_4}{(1 + i)^4}$

**What we know:** $C_0$ = ₦1,500,000, $i$ = 0.10, and the four yearly amounts. **What we want:** $PW$ = ?

A table keeps it neat:

| Year | Money in | Divide by | Worth today |
| --- | --- | --- | --- |
| 1 | ₦400,000 | 1.1 | ₦363,636 |
| 2 | ₦600,000 | 1.1² = 1.21 | ₦495,868 |
| 3 | ₦900,000 | 1.1³ = 1.331 | ₦676,183 |
| 4 | ₦300,000 | 1.1⁴ = 1.4641 | ₦204,904 |
| | | **Total** | **₦1,740,591** |

$$\begin{aligned}
PW &= -1{,}500{,}000 + 1{,}740{,}591 &&\text{put the values in} \\
PW &= \mathbf{240{,}591} &&\text{subtract}
\end{aligned}$$

The PW is **₦240,591**, more than 0, so **open the shop**.

![The second shop earns 400,000, 600,000, 900,000 and 300,000 naira. Brought back to today they are worth 363,636, 495,868, 676,183 and 204,904 naira.](images/ecn451-shop-today.svg)

## Choosing between several alternatives
<!-- bite: 99085ab9-cb41-4777-97ca-200486377e2a -->

So far we had one project, and the answer was yes or no. What if you have two, and can take only one?

1. **If you know the money each one brings in:** pick the **highest PW**. If even the highest is below 0, take none of them.
2. **If you know only the costs:** pick the **lowest cost** in today's money.

The second case happens when the job must be done anyway. A school needs water, so it must buy a pump. The pump brings in no money, so there are only costs.

Some books keep the minus sign on costs. Then a pump that costs ₦225,000 has a PW of −₦225,000, and one that costs ₦262,000 has −₦262,000. You pick the **least negative** one, −₦225,000. It is the same choice, the cheaper pump.

## Worked example 3: machine A or machine B?
<!-- bite: af7aa656-95a7-4368-a1bd-fb1d478a3eca -->

**The question.** A factory needs one machine. Machine A costs ₦3,000,000 and gives ₦1,200,000 a year. Machine B costs ₦4,200,000 and gives ₦1,700,000 a year. Both last 4 years, with no salvage value. The MARR is 10%. Which one is better?

Check the rules first: the same 4 years, the same 10%. Good.

**The formula.** $PW = -C_0 + A\,(P/A, i, n)$. There is no salvage value, so that part is gone.

**What we know:** $i$ = 0.10, $n$ = 4, and $(P/A, 10\%, 4)$ = 3.1699. **What we want:** $PW$ of A and of B = ?

**Machine A:**

$$\begin{aligned}
PW &= -3{,}000{,}000 + 1{,}200{,}000 \times 3.1699 &&\text{put the values in} \\
PW &= -3{,}000{,}000 + 3{,}803{,}880 &&\text{multiply} \\
PW &= \mathbf{803{,}880} &&\text{subtract}
\end{aligned}$$

**Machine B:**

$$\begin{aligned}
PW &= -4{,}200{,}000 + 1{,}700{,}000 \times 3.1699 &&\text{put the values in} \\
PW &= -4{,}200{,}000 + 5{,}388{,}830 &&\text{multiply} \\
PW &= \mathbf{1{,}188{,}830} &&\text{subtract}
\end{aligned}$$

Both are more than 0, so both are good. But you can take only one, and B is higher. **Choose machine B**, even though its price is higher.

![Machine A brings 3,803,880 naira, which is its cost of 3,000,000 and 803,880 more. Machine B brings 5,388,830, which is its cost of 4,200,000 and 1,188,830 more.](images/ecn451-machines-worth.svg)

## When they don't last the same number of years
<!-- bite: e2e3ee47-46f2-4320-8084-08f6bf5ef706 -->

Remember rule 2, the same number of years? Now we need it.

Pump X lasts 3 years and pump Y lasts 6 years. If you compare them just like that, X looks cheaper. But of course it does! You are paying for 3 years of water against 6 years of water.

So let them end together. Buy pump X again at the end of year 3, and it also covers 6 years:

![Pump X lasts 3 years, so it is bought twice to cover 6 years. Pump Y lasts 6 years and is bought once. Both now end at year 6.](images/ecn451-same-end.svg)

How do you find the number of years? Use the **LCM** (lowest common multiple) of the two lives, the one from primary school. The LCM of 3 and 6 is 6. For lives of 2 and 3 years, it is also 6: buy the first one three times and the second one twice.

This assumes the second pump X will cost the same as the first, and work the same way. That is called the **repeatability assumption**.

## Worked example 4: a 3-year pump or a 6-year pump?
<!-- bite: a519f96b-628a-446d-b13a-ac6a01c240df -->

**The question.** A school must buy a pump. Pump X costs ₦100,000, lasts 3 years and costs ₦20,000 a year to run. Pump Y costs ₦160,000, lasts 6 years and costs ₦15,000 a year to run. Neither has a salvage value. The MARR is 10%. Which one is cheaper?

The LCM of 3 and 6 is 6, so compare over **6 years**. Pump X is bought twice: today, and at the end of year 3. We have only costs, so we find the present worth of the costs, and the lower one wins.

**What we know:** $(P/F, 10\%, 3)$ = 0.7513 and $(P/A, 10\%, 6)$ = 4.3553. **What we want:** $PW$ of the costs of X and of Y = ?

**Pump X.** The formula: $PW = \text{price} + \text{price} \times (P/F, i, 3) + \text{running cost} \times (P/A, i, 6)$

$$\begin{aligned}
PW &= 100{,}000 + 100{,}000 \times 0.7513 + 20{,}000 \times 4.3553 &&\text{put the values in} \\
PW &= 100{,}000 + 75{,}130 + 20{,}000 \times 4.3553 &&\text{multiply: the second pump} \\
PW &= 100{,}000 + 75{,}130 + 87{,}106 &&\text{multiply: the running cost} \\
PW &= \mathbf{262{,}236} &&\text{add}
\end{aligned}$$

**Pump Y.** The formula: $PW = \text{price} + \text{running cost} \times (P/A, i, 6)$

$$\begin{aligned}
PW &= 160{,}000 + 15{,}000 \times 4.3553 &&\text{put the values in} \\
PW &= 160{,}000 + 65{,}330 &&\text{multiply, to the nearest naira} \\
PW &= \mathbf{225{,}330} &&\text{add}
\end{aligned}$$

**Choose pump Y.** It saves ₦36,906 in today's money.

![The cost of six years of pumping in today's money. Pump X: 100,000 for the first, 75,130 for the second and 87,106 to run, 262,236 in all. Pump Y: 160,000 and 65,330 to run, 225,330 in all.](images/ecn451-pumps-six-years.svg)

If you had used only 3 years for X, you would get ₦149,738, and you would buy the wrong pump!

## Worked example 5: what must the truck earn?
<!-- bite: b5f36138-723a-4f74-8650-bc1e5fcd39b0 -->

**The question.** A dump truck costs ₦50,000,000 and lasts 10 years. It earns ₦9,000,000 a year and costs ₦2,000,000 a year to run. Its salvage value is ₦10,000,000. The MARR is 9%. Should you buy it? If not, how much must it earn each year?

This time, keep the benefits and the costs apart.

**The formula.** $NPW = PW \text{ of benefits} - PW \text{ of costs}$

**What we know:** $(P/A, 9\%, 10)$ = 6.4177 and $(P/F, 9\%, 10)$ = 0.4224. **What we want:** $NPW$ = ?

**Benefits:** 9,000,000 × 6.4177 = ₦57,759,300

**Costs.** The salvage value comes back to you, so take it away from the costs:

$$\begin{aligned}
\text{Costs} &= 50{,}000{,}000 + 2{,}000{,}000 \times 6.4177 - 10{,}000{,}000 \times 0.4224 &&\text{put the values in} \\
\text{Costs} &= 50{,}000{,}000 + 12{,}835{,}400 - 10{,}000{,}000 \times 0.4224 &&\text{multiply: the running cost} \\
\text{Costs} &= 50{,}000{,}000 + 12{,}835{,}400 - 4{,}224{,}000 &&\text{multiply: the salvage value} \\
\text{Costs} &= 62{,}835{,}400 - 4{,}224{,}000 &&\text{add} \\
\text{Costs} &= 58{,}611{,}400 &&\text{subtract}
\end{aligned}$$

$$NPW = 57{,}759{,}300 - 58{,}611{,}400 = \mathbf{-852{,}100}$$

It is less than 0, so **don't buy it**.

![The dump truck at 9 percent. Its income is worth 57,759,300 naira today and its costs are worth 58,611,400.](images/ecn451-truck.svg)

**So how much must it earn?** It just passes when the NPW is 0, so the benefits must equal the costs. Call the yearly income $A$:

$$\begin{aligned}
A \times 6.4177 &= 58{,}611{,}400 &&\text{benefits = costs} \\
A &= \frac{58{,}611{,}400}{6.4177} &&\text{divide both sides by } 6.4177 \\
A &= \mathbf{9{,}132{,}773} &&\text{work it out}
\end{aligned}$$

It must earn at least **₦9,132,773 a year**. This is called the **minimum yearly benefit**.

## Common pitfalls
<!-- bite: 24c1372a-be88-4ebf-ae7b-ac45d4da0bdf -->

1. **Comparing 3 years with 6 years.** Make them end together first.
2. **Using $F/P$ for the salvage value.** It comes at the end and you want it today, so it is $S\,(P/F, i, n)$.
3. **Using $P/A$ when the yearly amounts differ.** Bring back each year by itself.
4. **Counting money already spent.** It is a sunk cost, so leave it out.
5. **Giving each option its own interest rate.** Use one MARR for all of them.
6. **Rejecting every option because the PWs are negative.** If you counted only costs, they will always be negative. Pick the least negative one.

## The limit of present worth
<!-- bite: 14d9bdb4-07f6-4244-95f8-e73780e5f9ce -->

1. **The answer depends on the MARR.** At 10%, the second shop has a PW of ₦240,591. At 20%, it is −₦84,491. The shop didn't change, but the answer did!
2. **It is only as good as the estimates.** Nobody knows for sure what the shop will earn in year 4.
3. **It gives an amount, not a percentage.** A PW of ₦193,580 doesn't tell you what rate the oven earns, only that it is more than 12%.
4. **Different lives can be tiring.** For lives of 7 and 9 years, the LCM is 63 years. Who wants to buy the same pump nine times on paper?

## Check your understanding
<!-- bite: fcc98eef-ad46-44c6-8660-917363fadad1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="642a4ffa" -->
   A firm can install either a solar system or a diesel generator to power its site, but not both. What type of alternatives are these?

   - [ ] Independent
   - [x] Mutually exclusive
   - [ ] Contingent

   <details><summary>Answer</summary>

   Mutually exclusive. Choosing one means you can't have the other.

   </details>

2. <!-- q: mcq id="a4a0a761" -->
   Which of these does the MARR **not** depend on?

   - [ ] The cost of capital
   - [ ] The project's risk
   - [ ] Expected inflation
   - [x] Money already spent on a feasibility study

   <details><summary>Answer</summary>

   Money already spent. It is a sunk cost, so it affects nothing. The MARR depends on the cost of capital, expected inflation, the risk and the opportunity cost.

   </details>

3. <!-- q: mcq id="2e6e28dd" -->
   Two pumps do the same job for 4 years, and only their costs are known. At 10%, the PW of pump X is −₦1,475,480 and the PW of pump Y is −₦1,553,589. Which one should you choose?

   - [x] Pump X
   - [ ] Pump Y
   - [ ] Neither, because both are negative

   <details><summary>Answer</summary>

   Pump X, the least negative. With only costs, every PW is negative. The job must still be done, so pick the cheaper way to do it.

   </details>

4. <!-- q: mcq id="494d687d" -->
   Fan A lasts 4 years and fan B lasts 6 years. You want to compare them by present worth. Over how many years should you compare them?

   - [ ] 4 years
   - [ ] 6 years
   - [ ] 10 years
   - [x] 12 years

   <details><summary>Answer</summary>

   12 years, the LCM of 4 and 6. Fan A is bought three times and fan B is bought twice, so they end together.

   </details>

5. <!-- q: open id="a19dc9b4" -->
   Write a short note on the minimum attractive rate of return (MARR). (5 marks)

   <details><summary>Answer</summary>

   The MARR is the lowest rate of return that a person or an organisation will accept on an investment. It is also called the hurdle rate, the cut-off rate or the required rate of return.

   It depends on four things:

   1. the cost of capital, which is what you pay for the money you use;
   2. expected inflation;
   3. the risk of the project: more risk, higher MARR;
   4. the opportunity cost, which is what the next best option would earn.

   Organisations use different MARRs. Governments usually accept a lower one than private companies.

   Every project is judged against it. When you use the MARR as the interest rate, accept a project if its present worth is more than 0.

   </details>

## Check your understanding: worked problems
<!-- bite: ca6d0d23-4be0-4004-bdec-220030b41366 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="17a202d5" answer="50970" sigfigs="4" tolerance="20" accept="50,970|₦50,970" -->
   A machine costs ₦900,000 and gives a net benefit of ₦300,000 a year for 4 years, with no salvage value. The MARR is 10%, and (P/A, 10%, 4) = 3.1699. What is its present worth, in naira?

   <details><summary>Answer</summary>

   $PW = -C_0 + A\,(P/A, i, n)$

   - −900,000 + 300,000 × 3.1699
   - −900,000 + 950,970 = **₦50,970**

   It is more than 0, so accept.

   </details>

2. <!-- q: exact id="719109da" answer="276351.09" sigfigs="4" tolerance="60" -->
   A machine costs ₦2,000,000, gives a net benefit of ₦600,000 a year for 5 years, and has a salvage value of ₦200,000. The MARR is 12%, (P/A, 12%, 5) = 3.6048 and (P/F, 12%, 5) = 0.5674. What is its present worth, in naira?

   <details><summary>Answer</summary>

   $PW = -C_0 + A\,(P/A, i, n) + S\,(P/F, i, n)$

   - −2,000,000 + 600,000 × 3.6048 + 200,000 × 0.5674
   - −2,000,000 + 2,162,880 + 113,480
   - −2,000,000 + 2,276,360 = **₦276,360**

   It is more than 0, so accept.

   </details>

3. <!-- q: exact id="5147d0c5" answer="100000" sigfigs="4" tolerance="20" accept="100,000|₦100,000" -->
   A shop costs ₦800,000 to open. It brings in ₦330,000 at the end of year 1, ₦363,000 at the end of year 2 and ₦399,300 at the end of year 3. The MARR is 10%. What is its present worth, in naira?

   <details><summary>Answer</summary>

   The amounts differ, so bring back each year by itself.

   - Year 1: 330,000 ÷ 1.1 = 300,000
   - Year 2: 363,000 ÷ 1.21 = 300,000
   - Year 3: 399,300 ÷ 1.331 = 300,000
   - PW = −800,000 + 900,000 = **₦100,000**

   </details>

4. <!-- q: mcq id="9bf1bbd3" -->
   Two mutually exclusive projects last the same number of years. At the MARR, project P has a present worth of ₦420,000 and project Q has ₦395,000. Which one should you choose?

   - [x] Project P
   - [ ] Project Q
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   Project P. The years and the rate are the same, so the highest PW wins. You can't take both, because they are mutually exclusive.

   </details>

5. <!-- q: exact id="149b96a1" answer="171468" sigfigs="4" tolerance="20" -->
   A project costs ₦650,000, runs for 5 years and has no salvage value. The MARR is 10%, and (P/A, 10%, 5) = 3.7908. What is the smallest equal yearly benefit that makes it worth doing, in naira?

   <details><summary>Answer</summary>

   It just passes when the PW is 0, so the benefits equal the cost.

   - A × 3.7908 = 650,000
   - A = 650,000 ÷ 3.7908 = **₦171,468**

   </details>

6. <!-- q: exact id="7ee6dad1" answer="91322.31" sigfigs="4" tolerance="20" -->
   A fan costs ₦50,000 and lasts 2 years, with no running cost and no salvage value. You want to compare it with a fan that lasts 4 years, so you will buy it twice. The MARR is 10%. What is the present worth of its cost over the 4 years, in naira?

   <details><summary>Answer</summary>

   You buy it today, and again at the end of year 2.

   - 50,000 + 50,000 ÷ 1.1²
   - 50,000 + 50,000 ÷ 1.21
   - 50,000 + 41,322 = **₦91,322**

   </details>

## Before moving on
<!-- bite: b90f7f4f-5854-42f5-b572-df7a76f12f65 -->

You can set up a fair comparison, explain the MARR, and use present worth to accept, reject or choose. If you can explain why pump X looked cheaper but wasn't, move on.

**Next:** [[engineering-economics/12-comparing-alternatives-2|Comparing Alternatives 2]]. Nobody wants to buy a pump nine times on paper. What if we ask what each pump costs *per year* instead?

## Related
<!-- bite: 33b1fa41-94b7-4aae-8f9d-4247c7421783 -->

- [[engineering-economics/02-cost-concepts-1|Cost Concepts 1]]: sunk cost, opportunity cost and the other kinds of cost.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 01ad0ce9-170e-4f82-b216-eaa050d2bf6e -->

**Level:** Beginner.

**Covers:** the three types of alternatives, the four ground rules, the MARR, and present worth for equal, uneven and cost-only cash flows and for different lives, with five worked examples: an oven, a shop, two machines, two pumps and a dump truck.

**Source:** the author's own GEG 501 note, section 6. Uneven cash flows and different lives were added from standard engineering economics. The amounts are made-up numbers.
