---
id: be90db6b-61ab-4e57-9b4b-40cdeb44862f
---

# Comparing Alternatives 4: Benefit-Cost Ratio, Payback and Choosing a Method

**A road can be worth building even if nobody pays to use it.**

## Before you start
<!-- bite: f299e406-2a56-4065-a131-2037fb7a80b8 -->

You should have read [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]] for present worth, and [[engineering-economics/13-comparing-alternatives-3|Comparing Alternatives 3]] for the idea of looking at the extra money. One example uses "forever" money from [[engineering-economics/08-nominal-and-effective-interest|Nominal and Effective Interest]].

By the end of this lesson you can:

1. find a benefit-cost ratio, and use it to accept a project or choose between two;
2. find how long a project takes to pay back its cost;
3. find a return on investment and a payout time;
4. choose the right method for a question.

## What the benefit-cost ratio is
<!-- bite: af1870e4-ee76-4abb-a587-53df859cfce1 -->

A government spends ₦600 million on a road. There is no gate and no ticket, so no money comes back. By the rules of a shop, the road is a complete loss!

But look at the people. Drivers burn less fuel. Tomatoes reach the market before they rot. A sick child gets to the hospital in time. These are the **benefits**, and they go to the people, not to the government.

So the government asks a different question: for every ₦1 we spend, how much good do the people get?

> **The benefit-cost ratio (BCR) is the present worth of the benefits of a project divided by the present worth of its costs.**

A **ratio** compares two numbers by dividing one by the other. A BCR of 1.5 means that every ₦1 spent gives ₦1.50 of benefit.

## Think of it like this
<!-- bite: 2b38f46c-b098-470b-a70e-ed8a10983bdd -->

Ten families on a street put money together and dig a borehole. Nobody sells the water. Was it a waste of money?

No! Before the borehole, each family bought water every day. Now they don't. Add up what all ten families save, and compare it with what the borehole cost. If they save more than they spent, it was worth it, even though the borehole never earned one naira.

**Where the picture stops working.** It is easy to count the money saved on water. It is harder to put a price on an hour saved in traffic, or on an accident that didn't happen. Somebody has to estimate those.

## Terms used in benefit-cost and payback
<!-- bite: 9aefbcc6-2168-444f-84b1-b9bc4532f6c5 -->

1. **Benefit-cost ratio (BCR)**: This is also written B/C. It is the benefits divided by the costs, all brought to today.
2. **Disbenefit**: This is a bad effect of the project on the people, such as noise or lost farmland.
3. **Incremental BCR**: This is the extra benefit divided by the extra cost, when you move to the bigger project.
4. **Payback period**: This is how long a project takes to give back its first cost.
5. **Return on investment (ROI)**: This is also called the accounting rate of return (ARR). It is the yearly profit as a percentage of the money invested.
6. **Payout time**: This is a payback that also counts the start-up cost.

## Benefit, disbenefit or cost?
<!-- bite: 19639d52-668e-4a9f-9ce8-63c233006590 -->

Before you divide anything, put every amount in the right place. Ask **who** it touches:

![Three boxes. Benefits are good things for the people, such as saved fuel and time, and go on top. Disbenefits are bad things for the people, such as noise and lost farms, and are taken away from the top. Costs are what the government pays, to build and to maintain, and go below.](images/ecn451-who-it-touches.svg)

1. **Good for the people:** a benefit. It goes on top.
2. **Bad for the people:** a disbenefit. Take it away from the benefits.
3. **Paid by the government:** a cost. It goes below.

The farmer who loses land to the road is one of the people. So the loss comes off the benefits. It is not added to the costs.

## The BCR formula and its rules
<!-- bite: 23128a56-dd95-4bbd-8482-94d5a4899d30 -->

$$BCR = \frac{PV(B)}{PV(C)}$$

1. $PV(B)$ is the present value of the benefits, after the disbenefits are taken away.
2. $PV(C)$ is the present value of the costs: building it, and looking after it.

**Present value** is another name for present worth. Now 1 is the pass mark:

1. **BCR is more than 1:** accept. The people get more than was spent.
2. **BCR is less than 1:** reject.
3. **BCR is exactly 1:** the benefits only just cover the costs.

This is the present worth test wearing other clothes. If the benefits are bigger than the costs, then $PV(B) - PV(C)$ is above 0, and $PV(B) \div PV(C)$ is above 1. So the two never disagree about accepting one project.

## Worked example 1: is the road worth building?
<!-- bite: e2b86d16-d6ea-4fff-80f8-a772daf8d199 -->

**The question.** A road costs ₦600 million to build and ₦20 million a year to maintain. It saves drivers ₦110 million a year, but farmers lose crops worth ₦10 million a year. It lasts 20 years, and the rate is 10%. Should it be built?

**The formula.** $BCR = \dfrac{PV(B)}{PV(C)}$

**What we know:** the first cost is ₦600 million, and $(P/A, 10\%, 20)$ = 8.5136. **What we want:** $BCR$ = ?

**The benefits,** in millions of naira. Each year the people gain 110 and lose 10:

$$\begin{aligned}
PV(B) &= (110 - 10) \times 8.5136 &&\text{put the values in} \\
PV(B) &= 100 \times 8.5136 &&\text{subtract} \\
PV(B) &= 851.36 &&\text{multiply}
\end{aligned}$$

**The costs,** in millions of naira:

$$\begin{aligned}
PV(C) &= 600 + 20 \times 8.5136 &&\text{put the values in} \\
PV(C) &= 600 + 170.272 &&\text{multiply} \\
PV(C) &= 770.272 &&\text{add}
\end{aligned}$$

**The ratio:**

$$\begin{aligned}
BCR &= \frac{851.36}{770.272} &&\text{put the values in} \\
BCR &= \mathbf{1.11} &&\text{divide}
\end{aligned}$$

It is more than 1, so **build the road**. Every ₦1 spent gives the people about ₦1.11.

![The road. Benefits after the lost crops: 851,360,000 naira. Costs: 600,000,000 to build and 170,272,000 to maintain, 770,272,000 together.](images/ecn451-road-bcr.svg)

## The modified benefit-cost ratio
<!-- bite: 6acfb213-b7c9-4c68-8f2e-99296aedaa58 -->

Some books put the yearly upkeep in another place. They take it away from the benefits, and leave only the first cost below. This is the **modified** BCR, and the first one is called the **conventional** (usual) BCR:

$$\text{Modified } BCR = \frac{PV(B) - PV(\text{upkeep})}{\text{first cost}}$$

For the road, in millions of naira:

$$\begin{aligned}
\text{Modified } BCR &= \frac{851.36 - 170.272}{600} &&\text{put the values in} \\
\text{Modified } BCR &= \frac{681.088}{600} &&\text{subtract} \\
\text{Modified } BCR &= \mathbf{1.14} &&\text{divide}
\end{aligned}$$

It was 1.11 before and it is 1.14 now. The numbers differ, but both are above 1, and that always happens: the two never disagree about accept or reject. If a question doesn't say which one, use the conventional BCR.

## Worked example 2: a bridge that lasts forever
<!-- bite: 3c1ae84b-96de-494b-8dd1-c0209dd53e8e -->

**The question.** A bridge costs ₦400 million to build and ₦12 million a year to look after. It gives benefits of ₦49 million a year. It will be kept forever, and the rate is 10%. Should it be built?

**The formula.** $BCR = \dfrac{PV(B)}{PV(C)}$, and money that comes every year forever is worth $\dfrac{A}{i}$ today.

**What we know:** the first cost is ₦400 million, and $i$ = 0.10. **What we want:** $BCR$ = ?

In millions of naira:

$$\begin{aligned}
PV(B) &= \frac{49}{0.10} = 490 &&\text{the benefits, forever} \\
PV(\text{upkeep}) &= \frac{12}{0.10} = 120 &&\text{the upkeep, forever} \\
PV(C) &= 400 + 120 = 520 &&\text{add the first cost} \\
BCR &= \frac{490}{520} &&\text{put the values in} \\
BCR &= \mathbf{0.94} &&\text{divide}
\end{aligned}$$

It is less than 1, so **don't build it**. Every ₦1 spent gives back only 94 kobo of benefit.

![The bridge. Benefits: 490,000,000 naira. Costs: 400,000,000 to build and 120,000,000 to look after, 520,000,000 together.](images/ecn451-bridge-forever.svg)

Notice what the upkeep did. Without it, the bridge would pass: 490 ÷ 400 = 1.23.

## Don't just pick the highest BCR
<!-- bite: b9f2c248-328d-4f77-8564-497383f197fb -->

You can sell a ₦50 sachet of water for ₦100, or a ₦5,000 bag of rice for ₦7,000. The water gives you ₦2 for every ₦1, and the rice only ₦1.40. But the water leaves you with ₦50, and the rice with ₦2,000!

A ratio hides the size, just as the IRR did in [[engineering-economics/13-comparing-alternatives-3|lesson 13]]. The cure is the same. When you can take only one project:

1. Start with the cheaper one. Check that its BCR is more than 1.
2. Find the extra benefit and the extra cost of the bigger one.
3. Divide:

$$\text{Incremental } BCR = \frac{\text{extra benefit}}{\text{extra cost}}$$

4. If it is more than 1, take the bigger project. If it is less than 1, stay with the cheaper one.

## Worked example 3: road A or road B?
<!-- bite: b24192b9-c785-4eda-8699-5df130a1c056 -->

**The question.** Only one of two roads can be built. Road A has benefits of ₦15 billion and costs of ₦10 billion. Road B has benefits of ₦20 billion and costs of ₦14 billion. All are present values. Which one should be built?

**The formula.** $BCR = \dfrac{PV(B)}{PV(C)}$ for each road, then $\text{Incremental } BCR = \dfrac{\text{extra benefit}}{\text{extra cost}}$

**What we know:** both benefits and both costs. **What we want:** three ratios = ?

**Road A:** 15 ÷ 10 = **1.50**. **Road B:** 20 ÷ 14 = **1.43**. Both pass, and A has the higher ratio. Don't choose yet!

**The extra money,** in billions of naira:

$$\begin{aligned}
\text{Incremental } BCR &= \frac{20 - 15}{14 - 10} &&\text{put the values in} \\
\text{Incremental } BCR &= \frac{5}{4} &&\text{subtract} \\
\text{Incremental } BCR &= \mathbf{1.25} &&\text{divide}
\end{aligned}$$

Each extra ₦1 gives ₦1.25 of benefit, so **build road B**.

![Moving from road A to road B costs 4,000,000,000 naira more and brings 5,000,000,000 naira more benefit.](images/ecn451-two-roads.svg)

Present worth agrees. Road A leaves 15 − 10 = ₦5 billion, and road B leaves 20 − 14 = ₦6 billion.

## Payback period
<!-- bite: aec11e0e-ed07-4c67-8e02-3ba3fc001422 -->

Lend a friend ₦20,000, and what is your first question? "When will I get my money back?" People ask the same thing about a project.

> **The payback period is the time a project takes to bring in enough money to equal its first cost.**

If the same amount comes in every year, just divide:

$$\text{Payback period} = \frac{\text{first cost}}{\text{yearly cash flow}}$$

A ₦200,000 machine that brings in ₦50,000 a year pays back in 200,000 ÷ 50,000 = **4 years**.

If the amounts are not equal, add them year by year until you reach the first cost. A shorter payback is better, because your money is at risk for less time. There is no fixed pass mark: each company sets its own, such as "3 years or less".

## Discounted payback period
<!-- bite: 42c35ea2-4a25-4a94-9bf7-1cb0264e69a5 -->

The payback we just did is called the **simple** payback. It treats ₦50,000 in year 4 as if it were ₦50,000 today. But we have known since [[engineering-economics/04-time-value-of-money-1|lesson 04]] that it is worth less.

The repair is easy. Bring each amount back to today first, and then count the years.

> **The discounted payback period is the time a project takes for the present worth of the money it brings in to equal its first cost.**

**Discounted** means brought back to today at an interest rate.

Will it be longer or shorter than the simple payback? Longer, always. Discounting makes every amount smaller, so you need more of them to reach the same first cost.

## Worked example 4: when does the machine pay back?
<!-- bite: f3deb04e-6ccf-4d94-81f9-d6ae08ac229e -->

**The question.** A printing machine costs ₦480,000. It brings in ₦150,000, ₦180,000, ₦200,000 and ₦220,000 at the ends of years 1 to 4. The rate is 10%. Find the simple and the discounted payback period.

**The formula.** $\text{Payback} = \text{full years before} + \dfrac{\text{amount still needed}}{\text{money of the next year}}$

**What we know:** the first cost and the four amounts. **What we want:** both paybacks = ?

Take each year's money away from what is still needed:

| Year | Money in | Still needed | Worth today | Still needed |
| --- | --- | --- | --- | --- |
| 0 | | ₦480,000 | | ₦480,000 |
| 1 | ₦150,000 | ₦330,000 | ₦136,364 | ₦343,636 |
| 2 | ₦180,000 | **₦150,000** | ₦148,760 | ₦194,876 |
| 3 | ₦200,000 | paid back | ₦150,263 | **₦44,613** |
| 4 | ₦220,000 | | ₦150,263 | paid back |

**Simple.** After 2 years it still needs ₦150,000, and year 3 brings ₦200,000:

$$\begin{aligned}
\text{Payback} &= 2 + \frac{150{,}000}{200{,}000} &&\text{put the values in} \\
\text{Payback} &= 2 + 0.75 &&\text{divide} \\
\text{Payback} &= \mathbf{2.75 \text{ years}} &&\text{add}
\end{aligned}$$

**Discounted.** After 3 years it still needs ₦44,613, and year 4 brings ₦150,263:

$$\begin{aligned}
\text{Payback} &= 3 + \frac{44{,}613}{150{,}263} &&\text{put the values in} \\
\text{Payback} &= 3 + 0.30 &&\text{divide} \\
\text{Payback} &= \mathbf{3.30 \text{ years}} &&\text{add}
\end{aligned}$$

![The total so far, starting at minus 480,000 naira. Without discounting it reaches 0 at 2.75 years. Discounted at 10 percent it reaches 0 at 3.30 years.](images/ecn451-payback-lines.svg)

We assume the money comes in evenly during the year. That is why we can use part of a year.

## Return on investment and payout time
<!-- bite: 48b349d0-f723-480a-b64c-a6b187310124 -->

Two more quick checks. The first gives a percentage:

> **Return on investment (ROI) is the yearly profit of a project as a percentage of the money invested in it.**

$$ROI = \frac{\text{yearly profit}}{\text{fixed capital}} \times 100$$

**Fixed capital** is the money spent on things that stay, such as buildings and machines.

The second is a payback that remembers the **start-up cost**, which is what you spend to get going, such as training and test runs:

$$\text{Payout time} = \frac{\text{fixed capital} + \text{start-up cost}}{\text{yearly cash flow}}$$

Many exam questions want the ARR after depreciation and tax. [[engineering-economics/18-depreciation-4|Depreciation 4]] does that one, once you have met both.

Both forget that money today is worth more than money later. Use them for a quick look, not for the final decision.

## Worked example 5: a soap factory
<!-- bite: 5c445607-81cf-4fb6-8f84-2f6ec44f424f -->

**The question.** A soap factory needs ₦120 million of fixed capital and ₦20 million to start up. It makes a profit of ₦21 million a year, and has a cash flow of ₦35 million a year. Find its ROI and its payout time.

**The formula.** $ROI = \dfrac{\text{yearly profit}}{\text{fixed capital}} \times 100$ and $\text{Payout time} = \dfrac{\text{fixed capital} + \text{start-up cost}}{\text{yearly cash flow}}$

**What we know:** all four amounts, in millions of naira. **What we want:** $ROI$ and payout time = ?

$$\begin{aligned}
ROI &= \frac{21}{120} \times 100 &&\text{put the values in} \\
ROI &= 0.175 \times 100 &&\text{divide} \\
ROI &= \mathbf{17.5\%} &&\text{multiply}
\end{aligned}$$

$$\begin{aligned}
\text{Payout time} &= \frac{120 + 20}{35} &&\text{put the values in} \\
\text{Payout time} &= \frac{140}{35} &&\text{add} \\
\text{Payout time} &= \mathbf{4 \text{ years}} &&\text{divide}
\end{aligned}$$

![The factory needs 140,000,000 naira: 120,000,000 of fixed capital and 20,000,000 to start up. Four years of 35,000,000 naira give the same amount.](images/ecn451-soap-factory.svg)

Why are the profit and the cash flow different? Profit has some costs taken off that nobody pays in cash that year. The next lesson is about the biggest one.

## Quick guide: which method?
<!-- bite: f2a2b7b4-a50d-4e9d-be94-eadbc3622ee2 -->

| Method | The answer is | Accept if | Best for |
| --- | --- | --- | --- |
| Present worth (NPV) | naira today | more than 0 | projects with the same life |
| Annual worth | naira a year | more than 0 | projects with different lives |
| Future worth | naira at the end | more than 0 | saving towards a date |
| IRR | a percentage | more than the MARR | telling people a rate |
| BCR | a ratio | more than 1 | roads, bridges, water |
| Payback | years | short enough | a quick first look |

**Net present value (NPV)** is present worth. The IRR also has a second name, the **discounted cash flow rate of return (DCFROR)**.

Present worth and IRR fully count *when* the money comes. Simple payback and ROI don't.

## Common pitfalls
<!-- bite: 0d078f05-e0d0-4542-9c93-42e07e7733ae -->

1. **Dividing yearly amounts by a first cost.** Bring everything to today first, then divide.
2. **Adding a disbenefit to the costs.** Take it away from the benefits.
3. **Reading 1.5 as ₦1.5 million.** It is a ratio: ₦1.50 of benefit for each ₦1 spent.
4. **Picking the highest BCR.** When only one can be built, check the extra benefit and the extra cost.
5. **Calling the simple payback "the payback" when a rate is given.** Check which one the question wants.
6. **Using profit for payout time.** ROI uses profit. Payout time uses cash flow.

## Limits: what these methods don't see
<!-- bite: 20a4c6fe-9745-4d6f-a1d0-db30b6269970 -->

**Payback is blind after the payback date.** Two machines each cost ₦200,000 and bring in ₦100,000 a year. Both pay back in 2 years. But look at what happens next:

![Machine P brings in 100,000 naira a year for 2 years and stops. Machine Q brings in 100,000 a year for 5 years. Both cost 200,000 and pay back in 2 years.](images/ecn451-payback-blind.svg)

1. Payback says they are equal. They are not!
2. **BCR trusts the estimates.** If someone guesses the benefits too high, a bad road gets a good ratio.
3. **BCR doesn't say who gains.** The drivers can win while the farmers lose.

## Check your understanding
<!-- bite: 7a1ce664-e26a-4892-b7a6-732810f3a913 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e60b93d7" -->
   A new airport will bring noise to the families living near it. Where does the noise go in the benefit-cost ratio?

   - [ ] It is added to the costs
   - [x] It is taken away from the benefits
   - [ ] It is left out, because nobody pays for it
   - [ ] It is added to the benefits

   <details><summary>Answer</summary>

   It is a disbenefit, a bad effect on the people. So take its value away from the benefits. Costs are only what the owner of the project pays.

   </details>

2. <!-- q: mcq id="ef1f6726" -->
   A project costs ₦200,000 and brings in ₦50,000 at the end of each year. Its simple payback is 4 years. At 10%, the money it has brought in is still ₦10,461 short of the cost after year 5, and ₦17,763 above it after year 6, all in present worth. What is its discounted payback?

   - [ ] 4 years
   - [ ] Between 4 and 5 years
   - [x] Between 5 and 6 years
   - [ ] More than 6 years

   <details><summary>Answer</summary>

   Between 5 and 6 years. It is short after year 5 and above after year 6, so it reaches the cost during year 6.

   </details>

3. <!-- q: mcq id="4bb41c97" -->
   A project has a simple payback of 3 years. The MARR is 12%. What can you say about its discounted payback period?

   - [ ] It is shorter than 3 years
   - [x] It is longer than 3 years
   - [ ] It is exactly 3 years
   - [ ] You can't say anything about it

   <details><summary>Answer</summary>

   It is longer than 3 years. Discounting makes every amount smaller, so it takes more of them to reach the first cost.

   </details>

4. <!-- q: mcq id="5308a1b8" -->
   Which two criteria fully recognise the timing of cash flows?

   - [ ] Payback period and accounting rate of return
   - [x] Net present value and internal rate of return
   - [ ] Return on investment and payback period
   - [ ] Accounting rate of return and net present value

   <details><summary>Answer</summary>

   Net present value and internal rate of return. The simple payback and the accounting rate of return (ROI) treat money today and money later as the same.

   </details>

5. <!-- q: open id="47c2ae18" -->
   Define the payback period, and explain two of its limitations. (5 marks)

   <details><summary>Answer</summary>

   The payback period is the time a project takes to bring in enough money to equal its first cost.

   1. The simple payback ignores the time value of money. It treats ₦1 in year 3 as equal to ₦1 today. The discounted payback repairs this.
   2. It ignores everything after the payback date. Two projects can both pay back in 2 years, while one stops there and the other earns for 5 years.

   So it tells you how fast the money comes back, but not how much the project is worth. Use it as a quick check, and decide with present worth, IRR or BCR.

   </details>

## Check your understanding: worked problems
<!-- bite: f5a2a5fc-6b29-4e19-8bc0-f4ef15495522 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="a2ac4af7" answer="0.75" accept="3/4" -->
   A water supply scheme has a present value of benefits of ₦9 billion and a present value of costs of ₦12 billion. What is its benefit-cost ratio?

   <details><summary>Answer</summary>

   $BCR = \dfrac{PV(B)}{PV(C)}$

   - 9 ÷ 12 = **0.75**

   It is less than 1, so reject it. Each ₦1 spent gives only 75 kobo of benefit.

   </details>

2. <!-- q: exact id="1c25c0c1" answer="1.375" sigfigs="3" accept="1.38" -->
   A drainage scheme has a present value of benefits of ₦22 billion and a present value of costs of ₦16 billion. What is its benefit-cost ratio?

   <details><summary>Answer</summary>

   $BCR = \dfrac{PV(B)}{PV(C)}$

   - 22 ÷ 16 = **1.375**

   It is more than 1, so accept it.

   </details>

3. <!-- q: exact id="5fd3081b" answer="1.326" sigfigs="3" tolerance="0.01" accept="1.33|1.3" -->
   A footbridge costs ₦30 million to build and ₦1 million a year to maintain. It gives benefits of ₦6 million a year for 20 years. The rate is 10%, and (P/A, 10%, 20) = 8.5136. What is its conventional benefit-cost ratio?

   <details><summary>Answer</summary>

   $BCR = \dfrac{PV(B)}{PV(C)}$, in millions of naira:

   - PV(B) = 6 × 8.5136 = 51.0816
   - PV(C) = 30 + 1 × 8.5136 = 38.5136
   - 51.0816 ÷ 38.5136 = **1.33**

   It is more than 1, so accept it.

   </details>

4. <!-- q: exact id="9a71c4e5" answer="1.5" accept="1.50" -->
   A market has a present value of benefits of ₦90 million. The present value of its yearly upkeep is ₦30 million, and its first cost is ₦40 million. What is its modified benefit-cost ratio?

   <details><summary>Answer</summary>

   $\text{Modified } BCR = \dfrac{PV(B) - PV(\text{upkeep})}{\text{first cost}}$

   - (90 − 30) ÷ 40
   - 60 ÷ 40 = **1.5**

   </details>

5. <!-- q: exact id="6e38e15a" answer="1.5" accept="1.50" -->
   Only one of two bridge designs can be built. Design P has PV(B) = ₦30 billion and PV(C) = ₦20 billion. Design Q has PV(B) = ₦39 billion and PV(C) = ₦26 billion. What is the incremental BCR of moving from P to Q?

   <details><summary>Answer</summary>

   $\text{Incremental } BCR = \dfrac{\text{extra benefit}}{\text{extra cost}}$

   - (39 − 30) ÷ (26 − 20)
   - 9 ÷ 6 = **1.5**

   It is more than 1, so build Q.

   </details>

6. <!-- q: exact id="1b13256f" answer="5" accept="5 years" -->
   A machine costs ₦300,000 and brings in ₦60,000 a year. What is its simple payback period, in years?

   <details><summary>Answer</summary>

   $\text{Payback period} = \dfrac{\text{first cost}}{\text{yearly cash flow}}$

   - 300,000 ÷ 60,000 = **5 years**

   </details>

7. <!-- q: exact id="c83e05b2" answer="1.92" sigfigs="3" tolerance="0.01" accept="1.92 years|1.9" -->
   A popcorn machine costs ₦100,000 and brings in ₦60,000 at the end of each of 2 years. At 10%, these are worth ₦54,545 and ₦49,587 today. What is its discounted payback period, in years?

   <details><summary>Answer</summary>

   $\text{Payback} = \text{full years before} + \dfrac{\text{amount still needed}}{\text{money of the next year}}$

   - After year 1 it still needs 100,000 − 54,545 = ₦45,455
   - 1 + 45,455 ÷ 49,587
   - 1 + 0.92 = **1.92 years**

   </details>

8. <!-- q: exact id="78f8cef7" answer="15" accept="15%" -->
   A plant needs ₦80 million of fixed capital and makes a yearly profit of ₦12 million. What is its return on investment, in percent?

   <details><summary>Answer</summary>

   $ROI = \dfrac{\text{yearly profit}}{\text{fixed capital}} \times 100$

   - 12 ÷ 80 × 100 = **15%**

   </details>

## Before moving on
<!-- bite: 6c8f1e8e-d0ca-4723-90d5-e77bc50581ed -->

You can judge a road by its benefit-cost ratio, find how long a machine takes to pay back, and choose a method for a question. If you can explain why road B beats road A, move on.

**Next:** [[engineering-economics/15-depreciation-1|Depreciation 1]]. The baker's oven is worth less every year, but nobody sends her a bill for it. So where does that loss go in her books?

## Related
<!-- bite: 52dd4a4a-2d2c-442f-a3eb-fe295e3f0180 -->

- [[engineering-economics/36-capital-budgeting-2|Capital Budgeting 2]]: the profitability index, which is the same idea as the BCR for a business.
- [[engineering-economics/35-capital-budgeting-1|Capital Budgeting 1]]: why the benefits of big public projects are hard to measure.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: b17001e6-8a40-4f94-bc10-96e3e4608eff -->

**Level:** Beginner.

**Covers:** benefit-cost ratio (conventional, modified and incremental), disbenefits, simple and discounted payback, return on investment, payout time, and choosing a method, with five worked examples: a road, a bridge kept forever, two roads, a printing machine and a soap factory.

**Source:** the author's own GEG 501 note, sections 6 and 14.5. Disbenefits, the modified BCR and the incremental BCR were added from standard engineering economics. The amounts are made-up numbers.
