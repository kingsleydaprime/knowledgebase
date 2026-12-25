---
id: 754d128b-f43d-45fe-940d-575722413e4a
---

# Comparing Alternatives 2: Annual Worth and Future Worth

**A big price today can be turned into a small, equal bill every year.**

## Before you start
<!-- bite: d9eb59a9-27c7-47e5-9d74-49ebaa5dbe58 -->

You should have read [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], because we use its oven, machines and pumps again. The factors $A/P$ and $A/F$ come from [[engineering-economics/06-interest-factors-1|Interest Factors 1]].

By the end of this lesson you can:

1. find what a project is worth per year, or costs per year;
2. compare machines that don't last the same number of years, without the LCM;
3. decide whether to lease or buy;
4. find what a project is worth at the end.

## What annual worth is
<!-- bite: 27bf4d28-db77-4d83-b13f-239b0931175d -->

Ask a worker what they earn, and they say "₦150,000 a month". Nobody says "₦54 million in thirty years". An amount for each month or each year is easier to understand.

We can do the same with a project. In [[engineering-economics/11-comparing-alternatives-1|lesson 11]] we squeezed all its money into one amount today. Now we spread all its money into equal amounts, one for each year.

> **Annual worth (AW), also known as equivalent annual worth (EAW), is the equal yearly amount that has the same value as all the cash flows of a project, at a given interest rate.**

**Annual** means "every year". **Equivalent** means "having the same value".

## Think of it like this
<!-- bite: b480cfd7-4502-48e4-b856-38b87cb519f2 -->

Two data plans. One is ₦6,000 and lasts 3 months. The other is ₦18,000 and lasts 12 months. Which one is cheaper?

You don't compare 6,000 with 18,000. You ask what each one costs *per month*. The first is ₦2,000 a month and the second is ₦1,500 a month. The second wins.

Notice that you never asked how many times to buy the first plan. The cost per month took care of that.

**Where the picture stops working.** For data, we just divided. For a machine that lasts years, dividing is not enough, because money today is worth more than money later. We need a factor that includes the interest.

## Terms used in annual and future worth
<!-- bite: 14c4e58e-5b92-4933-98f6-13a4f9d94916 -->

1. **Annual worth (AW)**: This is what a project is worth per year. It counts the money in and the money out.
2. **Equivalent annual cost (EAC)**: This is also called equivalent uniform annual cost (EUAC). It is what a project costs per year, when you count only the costs.
3. **Capital recovery (CR)**: This is the yearly cost of owning something, before you spend anything on running it.
4. **Future worth (FW)**: This is also called net future worth. It is what a whole project is worth at the end of its life.
5. **Lease**: This is paying to use something that belongs to someone else.

## The annual worth formula
<!-- bite: 631b6a0e-b0a8-4a60-8684-b04b0e6b9a4b -->

The baker's oven costs ₦2,500,000 and lasts 5 years. At 12%, $A/P$ spreads that into 5 equal bills:

![A price of 2,500,000 naira today has the same value as 693,500 naira at the end of each of 5 years.](images/ecn451-spread-price.svg)

Do the same to every part of the project, and add them:

$$AW = -C_0\,(A/P, i, n) + A + S\,(A/F, i, n)$$

1. $-C_0\,(A/P, i, n)$: the first cost, spread over the years.
2. $A$: the yearly money. Leave it alone.
3. $S\,(A/F, i, n)$: the salvage value, spread. It comes last, so use $A/F$.

## The AW decision rules
<!-- bite: b43ab090-6f66-409e-a816-3eadd266af96 -->

Zero is the pass mark again, as it was for present worth:

1. **AW is more than 0:** accept. It earns more than the MARR.
2. **AW is less than 0:** reject. It earns less than the MARR.
3. **AW is exactly 0:** it earns exactly the MARR.
4. **Several options, only one can be taken:** pick the highest AW.
5. **Only costs are known:** find the EAC of each one, and pick the lowest.

Will AW ever say yes when PW says no? Never, because AW is only the present worth, spread over the years:

$$AW = PW \times (A/P, i, n)$$

$A/P$ is a positive number, so multiplying by it can't change a plus into a minus.

## Worked example 1: the oven, year by year
<!-- bite: b942b4e4-45a5-445a-86ab-2c020e26895e -->

**The question.** An oven costs ₦2,500,000. It gives a net benefit of ₦700,000 a year for 5 years, and has a salvage value of ₦300,000. The MARR is 12%. What is its annual worth?

**The formula.** $AW = -C_0\,(A/P, i, n) + A + S\,(A/F, i, n)$

**What we know:** $C_0$ = ₦2,500,000, $A$ = ₦700,000, $S$ = ₦300,000, $i$ = 0.12, $n$ = 5. **What we want:** $AW$ = ?

**The factors.** $(A/P, 12\%, 5)$ = 0.2774 and $(A/F, 12\%, 5)$ = 0.1574.

$$\begin{aligned}
AW &= -2{,}500{,}000 \times 0.2774 + 700{,}000 + 300{,}000 \times 0.1574 &&\text{put the values in} \\
AW &= -693{,}500 + 700{,}000 + 300{,}000 \times 0.1574 &&\text{multiply the first pair} \\
AW &= -693{,}500 + 700{,}000 + 47{,}220 &&\text{multiply the second pair} \\
AW &= -693{,}500 + 747{,}220 &&\text{add the money in} \\
AW &= \mathbf{53{,}720} &&\text{subtract}
\end{aligned}$$

The AW is **₦53,720 a year**. It is more than 0, so **buy the oven**. Present worth said the same in [[engineering-economics/11-comparing-alternatives-1|lesson 11]].

![Each year the oven brings 747,220 naira: 700,000 earned and 47,220 from selling it. Each year it costs 693,500.](images/ecn451-oven-yearly.svg)

This doesn't mean the oven earns only ₦53,720. It means that after paying for itself and giving her 12%, it still leaves ₦53,720 every year.

## Capital recovery: the cost of owning
<!-- bite: d97b4c6b-8478-432a-9df8-149505d2543d -->

Even an oven that bakes nothing costs money every year, because the baker paid for it. Spread the price, then take away the spread salvage value:

$$CR = C_0\,(A/P, i, n) - S\,(A/F, i, n)$$

> **Capital recovery is the equal yearly amount needed to get back the first cost of an asset, with interest, after allowing for its salvage value.**

An **asset** is something valuable you own. For the oven, $CR$ = 693,500 − 47,220 = **₦646,280 a year**. It brings ₦700,000 a year, so ₦53,720 is left: the annual worth!

![The price of the oven is 693,500 naira a year. Selling it gives back 47,220 a year, so owning it costs 646,280 a year.](images/ecn451-capital-recovery.svg)

## Worked example 2: machine A or machine B, from the PW
<!-- bite: 274aa9ca-e25b-4651-8022-3a74603b3b0d -->

**The question.** Two machines both last 4 years, and the MARR is 10%. The present worth of machine A is ₦803,880 and of machine B is ₦1,188,830. What is the annual worth of each, and which one is better?

We have the present worths already, so just spread each one.

**The formula.** $AW = PW \times (A/P, i, n)$

**What we know:** the two $PW$s, and $(A/P, 10\%, 4)$ = 0.3155. **What we want:** $AW$ of A and of B = ?

**Machine A:**

$$\begin{aligned}
AW &= 803{,}880 \times 0.3155 &&\text{put the values in} \\
AW &= \mathbf{253{,}624} &&\text{multiply, to the nearest naira}
\end{aligned}$$

**Machine B:**

$$\begin{aligned}
AW &= 1{,}188{,}830 \times 0.3155 &&\text{put the values in} \\
AW &= \mathbf{375{,}076} &&\text{multiply, to the nearest naira}
\end{aligned}$$

**Choose machine B**, with ₦375,076 a year. Present worth chose B too.

![Annual worth: machine A 253,624 naira a year, machine B 375,076 naira a year.](images/ecn451-machines-yearly.svg)

## Worked example 3: the two pumps, without the LCM
<!-- bite: 72379da3-d59e-4d42-82ba-0c0b395a3e69 -->

**The question.** Pump X costs ₦100,000, lasts 3 years and costs ₦20,000 a year to run. Pump Y costs ₦160,000, lasts 6 years and costs ₦15,000 a year to run. Neither has a salvage value. The MARR is 10%. Which one is cheaper?

Only the costs are known, so find the EAC. **Each pump uses its own life**: 3 years for X, 6 years for Y.

**The formula.** $EAC = C_0\,(A/P, i, n) + \text{running cost}$

**What we know:** $(A/P, 10\%, 3)$ = 0.4021 and $(A/P, 10\%, 6)$ = 0.2296. **What we want:** $EAC$ of X and of Y = ?

**Pump X:**

$$\begin{aligned}
EAC &= 100{,}000 \times 0.4021 + 20{,}000 &&\text{put the values in} \\
EAC &= 40{,}210 + 20{,}000 &&\text{multiply} \\
EAC &= \mathbf{60{,}210} &&\text{add}
\end{aligned}$$

**Pump Y:**

$$\begin{aligned}
EAC &= 160{,}000 \times 0.2296 + 15{,}000 &&\text{put the values in} \\
EAC &= 36{,}736 + 15{,}000 &&\text{multiply} \\
EAC &= \mathbf{51{,}736} &&\text{add}
\end{aligned}$$

**Choose pump Y.** It is cheaper by ₦8,474 every year.

![The cost of one year. Pump X: 40,210 for the pump and 20,000 to run, 60,210. Pump Y: 36,736 for the pump and 15,000 to run, 51,736.](images/ecn451-pumps-yearly.svg)

If there were a salvage value, you would take $S\,(A/F, i, n)$ away from the cost.

## Why you don't need the LCM
<!-- bite: e50e1265-d8f4-4e99-bedf-a1679d01df9f -->

In [[engineering-economics/11-comparing-alternatives-1|lesson 11]] we bought pump X twice, to reach 6 years. Here we used only 3 years. Why is that allowed?

Because the second pump is the same as the first, each year still costs ₦60,210:

![Pump X costs 60,210 naira in each of 6 years. The first pump covers years 1 to 3 and the second covers years 4 to 6.](images/ecn451-same-every-year.svg)

So one life is enough. For lives of 7 and 9 years, present worth needs 63 years. Annual worth needs 7 for one and 9 for the other.

It still uses the **repeatability assumption** from [[engineering-economics/11-comparing-alternatives-1|lesson 11]]: when pump X dies, you buy the same pump at the same price.

## Lease or buy?
<!-- bite: 480db0d7-146e-45e4-a9ac-a083a53a78b3 -->

You need a van. You can lease one and pay for each kilometre you drive. Or you can buy one, and pay the big price once.

If you drive very little, leasing is cheaper. If you drive a lot, buying is cheaper. Somewhere in between, they cost the same. That point is the **break-even point**.

To find it:

1. Call the kilometres you drive in a year $x$.
2. Write the yearly cost of leasing, using $x$.
3. Write the yearly cost of buying, using $x$. This is its EAC.
4. Make the two equal, and find $x$.

## Worked example 4: lease a van or buy it?
<!-- bite: 6c0f66c0-1319-4b87-8c4b-77b8e70c009d -->

**The question.** Leasing a van costs ₦150 per km. Buying one costs ₦5,000,000. It lasts 3 years, and then you sell it for ₦1,200,000. It costs ₦40 per km to run, and ₦500,000 a year for insurance. The rate is 10%. How many km a year make the two equal?

**The formula.** $EAC = C_0\,(A/P, i, n) - S\,(A/F, i, n) + \text{yearly costs}$

**What we know:** $(A/P, 10\%, 3)$ = 0.4021 and $(A/F, 10\%, 3)$ = 0.3021. **What we want:** $x$ = ?

**Leasing** costs $150x$ a year.

**Buying:**

$$\begin{aligned}
EAC &= 5{,}000{,}000 \times 0.4021 - 1{,}200{,}000 \times 0.3021 + 500{,}000 + 40x &&\text{put the values in} \\
EAC &= 2{,}010{,}500 - 1{,}200{,}000 \times 0.3021 + 500{,}000 + 40x &&\text{multiply: the price} \\
EAC &= 2{,}010{,}500 - 362{,}520 + 500{,}000 + 40x &&\text{multiply: the salvage value} \\
EAC &= 1{,}647{,}980 + 500{,}000 + 40x &&\text{subtract} \\
EAC &= 2{,}147{,}980 + 40x &&\text{add}
\end{aligned}$$

**Make them equal:**

$$\begin{aligned}
150x &= 2{,}147{,}980 + 40x &&\text{leasing = buying} \\
150x - 40x &= 2{,}147{,}980 &&\text{take } 40x \text{ from both sides} \\
110x &= 2{,}147{,}980 &&\text{subtract} \\
x &= \frac{2{,}147{,}980}{110} &&\text{divide both sides by } 110 \\
x &= \mathbf{19{,}527} &&\text{work it out, to the nearest km}
\end{aligned}$$

They are equal at **19,527 km a year**. If you will drive more, buy. If you will drive less, lease.

![Yearly cost against kilometres driven in a year. Leasing starts at 0 and rises fast. Buying starts at 2,147,980 naira and rises slowly. The lines cross at 19,527 kilometres.](images/ecn451-lease-or-buy.svg)

## Future worth (FW)
<!-- bite: df5b559c-adab-47ac-8634-ebbb751bdd21 -->

Present worth brings all the money to the start. Annual worth spreads it over the years. There is one more place to put it: the end.

> **Future worth is the total value of all the cash flows of a project at the end of its life, money in minus money out, at a given interest rate.**

If you have the present worth, just carry it forward:

$$FW = PW \times (F/P, i, n)$$

The rules are the same. More than 0, accept. For several options that last the same number of years, pick the highest.

When is it useful? When you care about the end. If you are saving to build a house in 10 years, you want to know how much you will have *then*.

## Worked example 5: machine B at the end
<!-- bite: 99a2f154-6c67-436f-b186-a4558d21a3b3 -->

**The question.** Machine B has a present worth of ₦1,188,830. It lasts 4 years, and the MARR is 10%. What is its future worth?

**The formula.** $FW = PW \times (F/P, i, n)$

**What we know:** $PW$ = ₦1,188,830, and $(F/P, 10\%, 4)$ = 1.4641. **What we want:** $FW$ = ?

$$\begin{aligned}
FW &= 1{,}188{,}830 \times 1.4641 &&\text{put the values in} \\
FW &= \mathbf{1{,}740{,}566} &&\text{multiply, to the nearest naira}
\end{aligned}$$

At the end of year 4, it is worth **₦1,740,566**.

![The 1,188,830 naira of machine B grows at 10 percent to 1,740,566 naira at the end of year 4.](images/ecn451-future-worth.svg)

## Three answers, one decision
<!-- bite: 43204783-7ba0-40a8-980b-4dee905aaf34 -->

Look at both machines, all three ways:

| | Machine A | Machine B | Winner |
| --- | --- | --- | --- |
| Present worth | ₦803,880 | ₦1,188,830 | B |
| Annual worth | ₦253,624 a year | ₦375,076 a year | B |
| Future worth | ₦1,176,961 | ₦1,740,566 | B |

B wins every time. It must! They are the same money, seen from the start, from each year and from the end. So if two of your methods disagree, check your working. Somebody pressed the wrong key.

## Common pitfalls
<!-- bite: ed5d3097-f128-4a3f-8dd8-31b253b05b12 -->

1. **Using $A/P$ for the salvage value.** It comes at the end, so use $S\,(A/F, i, n)$.
2. **Just dividing the price by the years.** 2,500,000 ÷ 5 = ₦500,000 forgets the interest. The right answer is ₦693,500.
3. **Using the LCM with annual worth.** Each option uses its own life.
4. **Picking the highest EAC.** It is a cost, so pick the lowest.
5. **Comparing future worths of different lives.** One ends in year 3 and the other in year 6. Use annual worth.

## Limits: what annual worth assumes
<!-- bite: 08c52d31-daa0-4275-9985-4c193948ce83 -->

1. **You will really buy the same thing again.** If you need water for only 3 years, don't pay for a 6-year pump because its yearly cost is lower.
2. **The price won't change.** The second pump may cost more, because of inflation. Or a better one may come out.
3. **Every year looks the same.** An AW of ₦53,720 is a spread-out amount. The real money can be low one year and high the next.
4. **The MARR still matters.** Change the rate, and every answer here changes.

## Check your understanding
<!-- bite: bb79d846-9caa-4a44-9840-811327f7cbab -->

Try each one before you open the answer.

1. <!-- q: mcq id="e94ccd4a" -->
   Machine P lasts 4 years and machine Q lasts 7 years. Both do the same job. Which method compares them with the least work?

   - [ ] Present worth, each over its own life
   - [x] Annual worth, each over its own life
   - [ ] Future worth, each over its own life
   - [ ] Adding up what each one costs

   <details><summary>Answer</summary>

   Annual worth. It gives a cost per year, so each machine can use its own life. Present worth would need 28 years, the LCM of 4 and 7.

   </details>

2. <!-- q: mcq id="5d3d46aa" -->
   A project has an annual worth of +₦40,000 at a MARR of 12%. What does this mean?

   - [ ] It earns exactly 12%
   - [x] It earns more than 12%, with ₦40,000 a year left over
   - [ ] It earns less than 12%
   - [ ] It pays back ₦40,000 in total

   <details><summary>Answer</summary>

   It pays for itself, gives you your 12%, and still leaves ₦40,000 every year. So accept it.

   </details>

3. <!-- q: mcq id="12ec1dc6" -->
   At 10%, project S has a present worth of ₦500,000 and project T has ₦650,000. Both last 4 years. Which one has the higher future worth?

   - [ ] Project S
   - [x] Project T
   - [ ] You can't tell without the cash flows

   <details><summary>Answer</summary>

   Project T. Both are multiplied by the same factor, $(F/P, 10\%, 4)$, so the bigger one stays bigger.

   </details>

4. <!-- q: open id="4674314e" -->
   Define equivalent annual cost. Explain why it can compare two machines with different lives, and state the assumption it makes. (4 marks)

   <details><summary>Answer</summary>

   Equivalent annual cost is the equal yearly amount that has the same value as all the costs of owning and running something, at a given interest rate.

   It gives a cost per year. A year is the same length for both machines, so the comparison is fair even when one lasts longer.

   It assumes repeatability: when a machine reaches the end of its life, it is replaced by the same one, at the same cost.

   </details>

## Check your understanding: worked problems
<!-- bite: 9d7c134f-532b-41e8-b5e0-3f8e867229d3 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="dc31ea90" answer="8265.6" sigfigs="4" tolerance="5" -->
   A project has a present worth of ₦36,000 and lasts 6 years. The MARR is 10%, and (A/P, 10%, 6) = 0.2296. What is its annual worth, in naira?

   <details><summary>Answer</summary>

   $AW = PW \times (A/P, i, n)$

   - 36,000 × 0.2296 = **₦8,265.60 a year**

   </details>

2. <!-- q: exact id="9f1ab858" answer="76662.48" sigfigs="4" tolerance="60" -->
   A machine costs ₦2,000,000, gives a net benefit of ₦600,000 a year for 5 years, and has a salvage value of ₦200,000. The MARR is 12%, (A/P, 12%, 5) = 0.2774 and (A/F, 12%, 5) = 0.1574. What is its annual worth, in naira?

   <details><summary>Answer</summary>

   $AW = -C_0\,(A/P, i, n) + A + S\,(A/F, i, n)$

   - −2,000,000 × 0.2774 + 600,000 + 200,000 × 0.1574
   - −554,800 + 600,000 + 31,480
   - −554,800 + 631,480 = **₦76,680 a year**

   It is more than 0, so accept.

   </details>

3. <!-- q: exact id="85457e0b" answer="272376.64" sigfigs="4" tolerance="60" -->
   A generator costs ₦1,000,000, lasts 4 years and has a salvage value of ₦200,000. The rate is 10%, (A/P, 10%, 4) = 0.3155 and (A/F, 10%, 4) = 0.2155. What is its capital recovery, in naira a year?

   <details><summary>Answer</summary>

   $CR = C_0\,(A/P, i, n) - S\,(A/F, i, n)$

   - 1,000,000 × 0.3155 − 200,000 × 0.2155
   - 315,500 − 43,100 = **₦272,400 a year**

   </details>

4. <!-- q: exact id="0a57885b" answer="8022" accept="8,022|₦8,022" -->
   Two fans do the same job. Fan P costs ₦24,000, lasts 4 years and costs ₦3,000 a year to run. Fan Q costs ₦30,000, lasts 8 years and costs ₦2,400 a year to run. The rate is 10%, (A/P, 10%, 4) = 0.3155 and (A/P, 10%, 8) = 0.1874. What is the equivalent annual cost of the cheaper one, in naira?

   <details><summary>Answer</summary>

   $EAC = C_0\,(A/P, i, n) + \text{running cost}$

   - Fan P: 24,000 × 0.3155 + 3,000 = 7,572 + 3,000 = ₦10,572
   - Fan Q: 30,000 × 0.1874 + 2,400 = 5,622 + 2,400 = **₦8,022**

   Fan Q is cheaper per year.

   </details>

5. <!-- q: exact id="76d0612a" answer="20000" accept="20,000" -->
   Leasing a truck costs ₦250 per km. Buying one costs 3,400,000 + 80x naira a year, where x is the km driven in a year. How many km a year make the two equal?

   <details><summary>Answer</summary>

   - 250x = 3,400,000 + 80x
   - 250x − 80x = 3,400,000
   - 170x = 3,400,000
   - x = 3,400,000 ÷ 170 = **20,000 km a year**

   Drive more than that, and buying is cheaper.

   </details>

6. <!-- q: exact id="f48b0ebf" answer="366025" sigfigs="4" tolerance="30" -->
   A project has a present worth of ₦250,000 and lasts 4 years. The MARR is 10%, and (F/P, 10%, 4) = 1.4641. What is its future worth, in naira?

   <details><summary>Answer</summary>

   $FW = PW \times (F/P, i, n)$

   - 250,000 × 1.4641 = **₦366,025**

   </details>

## Before moving on
<!-- bite: d60d6448-299f-440d-afc6-42ad6669063b -->

You can find annual worth, capital recovery and future worth, compare different lives, and choose between leasing and buying. If you can explain why pump X needs only 3 years here, move on.

**Next:** [[engineering-economics/13-comparing-alternatives-3|Comparing Alternatives 3]]. We know the oven earns more than 12%. But how much more? Is it 13% or 30%?

## Related
<!-- bite: bb3660b6-6666-4113-bc19-322bfb905a76 -->

- [[engineering-economics/27-break-even-analysis-2|Break-Even Analysis 2]]: more on the point where two options cost the same.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 04d3b441-d431-4424-8eb9-afbfb824c169 -->

**Level:** Beginner.

**Covers:** annual worth, equivalent annual cost, capital recovery, different lives, lease or buy, and future worth, with five worked examples: an oven, two machines, two pumps, a van and machine B at the end.

**Source:** the author's own GEG 501 note, section 6. Capital recovery and the pumps were added from standard engineering economics. The amounts are made-up numbers.
