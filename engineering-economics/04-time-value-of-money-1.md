---
id: 1fb50aa9-611a-41a5-8b8f-295e6e5ba7e9
---

# Time Value of Money 1: Why Money Has Time Value

**When money reaches you matters, not only how much of it there is.**

## Before you start
<!-- bite: 2fe39fdf-cbee-48ed-b208-532232b626e1 -->

You should have read [[engineering-economics/01-introduction-to-engineering-economics|Introduction to Engineering Economics]]. There we added this year's naira to year 3's naira as if they were equal. Now we find out why that isn't fair.

By the end of this lesson you can:

1. say what the time value of money is, and give the four reasons for it;
2. move money one year forward, and one year back;
3. draw a cash flow diagram, for either side of a deal;
4. tell a revenue-dominated diagram from a cost-dominated one.

## What the time value of money is
<!-- bite: 6276757f-3724-4143-987e-bb9317500d4d -->

Your uncle wants to give you ₦100,000. He asks, "Should I give you today, or this time next year?"

You will say today! You don't even need to think about it. But why? It is the same ₦100,000.

It is the same *amount*, but it isn't worth the same. If you collect it today, you can save it and have more than ₦100,000 by next year. If you wait, you only have ₦100,000 by next year.

> **The time value of money is the principle that a sum of money today is worth more than the same sum in the future, because money you have today can earn more money.**

Look at it slowly:

1. **Principle**: a rule that is always there, under everything else we do.
2. **A sum of money**: an amount, such as ₦100,000.
3. **Can earn**: you can save it, lend it or do business with it, and it grows.

## Think of it like this
<!-- bite: 96b563b9-5804-4eef-9ed4-8f7bfdd03f7c -->

You have one yam to plant. If you plant it this year, you harvest this year, and you can plant again next year. If somebody holds that yam and gives it to you next year, you are one harvest behind.

Money you have today is a yam you can plant now. Money promised for next year is still in another person's hand.

**Where the picture stops working.** A yam grows because of soil and rain. Money doesn't grow by itself. If you hide it under your bed, it will still be ₦100,000 next year. It grows only when you put it to work, such as in a bank or a business.

## Four reasons money has time value
<!-- bite: 5d698c69-7c15-43e7-9c67-9cff61519900 -->

Why is today's money better? There are four reasons, and exams ask for all of them:

1. **Interest**: you can save or lend money you have today, and get extra money for it.
2. **Inflation**: prices go up. A bag of rice that costs ₦80,000 today may cost ₦95,000 next year, so the same money buys less.
3. **Opportunity cost**: this is what you give up when you choose one thing over another. While you wait for your money, you give up everything you could have done with it.
4. **Risk**: the future is not certain. Your uncle may forget, or his business may fail. The money in your hand is already yours.

Look at number 1 again. Even if prices never go up, and your uncle never fails you, today's money is still worth more. So inflation is only one of the reasons, not the whole story.

## Terms used in the time value of money
<!-- bite: c5aeff19-cda0-4509-9baf-8e2f40dc8189 -->

1. **Interest**: This is the rent you pay for using another person's money. When you save, the bank is the one using *your* money, so it pays you.
2. **Interest rate ($i$)**: This is the interest for one year, as a part of the money. At 10% a year, every ₦100 brings ₦10. In sums we write 10% as 0.10.
3. **Principal**: This is the money that was borrowed or saved at the start, without the interest.
4. **Present value ($P$)**: This is also known as **present worth**. It is what an amount is worth today.
5. **Future value ($F$)**: This is also known as **future worth**. It is what an amount will be worth at a later time.
6. **Compounding**: This is moving money *forward* in time, from present value to future value.
7. **Discounting**: This is moving money *back* in time, from future value to present value.

## Moving money one year
<!-- bite: 5996a3b1-c5b8-455f-a81c-1fcd0022f77b -->

How much more is today's money worth? Let us find out for one year.

You save ₦100 at 10% a year. The interest is 0.10 × 100 = ₦10. So after one year you have your ₦100 and the ₦10, which is ₦110.

In words: next year's money is today's money plus the interest on it. In symbols:

$$\begin{aligned}
F &= P + \text{interest} \\
F &= P + (i \times P) &&\text{interest is the rate times the principal} \\
F &= P \times (1 + i) &&\text{take out } P \text{, which is in both parts}
\end{aligned}$$

So to go **forward** one year, multiply by $(1 + i)$. To come **back**, do the opposite and divide:

$$F = P \times (1 + i) \qquad\qquad P = \frac{F}{1 + i}$$

## Seeing one year forward and back
<!-- bite: 1a69f209-8795-4c64-a4dd-68595e83ae5a -->

Here are the same ₦100 and ₦110, going both ways:

![Moving money one year at 10 percent. 100 naira today becomes 110 naira in one year when you multiply by 1.10, which is compounding. 110 naira in one year becomes 100 naira today when you divide by 1.10, which is discounting.](images/ecn451-one-year.svg)

Whichever way you go, the rate is the same. Only multiply and divide change places.

## Worked example 1: today or next year?
<!-- bite: a6e550d6-d43e-4485-9150-ded15af2df41 -->

**The question.** Your uncle offers you ₦100,000 today, or ₦106,000 one year from now. Your bank pays 10% a year. Which one should you take?

You can't compare them yet, because they are at different times. So move today's money forward to next year.

**The formula.** $F = P \times (1 + i)$

**What we know:** $P$ = ₦100,000, $i$ = 10% = 0.10. **What we want:** $F$ = ?

$$\begin{aligned}
F &= 100{,}000 \times (1 + 0.10) &&\text{put the values in} \\
F &= 100{,}000 \times 1.10 &&\text{add inside the bracket} \\
F &= \mathbf{110{,}000} &&\text{multiply}
\end{aligned}$$

Now both are at next year: ₦110,000 against ₦106,000. **Take the money today.** You will be ahead by 110,000 − 106,000 = ₦4,000.

![Both offers one year from now. 100,000 naira taken today and saved at 10 percent becomes 110,000. Waiting gives 106,000. Taking it today is ahead by 4,000.](images/ecn451-now-or-later.svg)

What if he offers ₦115,000 for next year? Then waiting pays more than the bank, by ₦5,000. So today's money doesn't win against *any* amount. It wins against the *same* amount.

## Worked example 2: what is a promise worth today?
<!-- bite: 2551721e-041f-4a1b-b68a-323c07d67436 -->

**The question.** You sell a machine. The buyer can pay ₦330,000 one year from now, or ₦290,000 cash today. Your bank pays 10% a year. Which one is better?

This time, bring next year's money back to today.

**The formula.** We start from the one we know, and rearrange it to get $P$ alone:

$$\begin{aligned}
F &= P \times (1 + i) \\
\frac{F}{1 + i} &= P &&\text{divide both sides by } (1 + i)
\end{aligned}$$

**What we know:** $F$ = ₦330,000, $i$ = 0.10. **What we want:** $P$ = ?

$$\begin{aligned}
P &= \frac{F}{1 + i} \\
P &= \frac{330{,}000}{1 + 0.10} &&\text{put the values in} \\
P &= \frac{330{,}000}{1.10} &&\text{add} \\
P &= \mathbf{300{,}000} &&\text{divide}
\end{aligned}$$

The promise is worth ₦300,000 today, and the cash is only ₦290,000. **The promise is better, by ₦10,000**, if you trust the buyer to pay.

![Both offers today. The promise of 330,000 naira in one year is worth 300,000 today at 10 percent. The cash is 290,000. The promise is better by 10,000.](images/ecn451-promise-today.svg)

**Check it.** Save ₦300,000 for a year: 300,000 × 1.10 = ₦330,000. It matches!

## The cash flows in a project
<!-- bite: f5f46a33-13d7-484d-9f05-f7f2c2cc3c00 -->

Those questions had one or two amounts. A real project has money moving every year, and it comes in five kinds:

1. **First cost**: what you pay to buy the thing and install it.
2. **Operation and maintenance (O&M)**: what you pay each year to keep it working, such as fuel, workers and small repairs.
3. **Revenue**: the money you collect each year from sales.
4. **Overhaul**: one big repair in the middle of its life, such as changing the engine.
5. **Salvage value**: the money you get when you sell it at the end.

Which ones bring money in? Only revenue and salvage value. We call money coming in an **inflow**, and money going out an **outflow**.

With so many amounts at so many times, words will confuse you. So we draw them.

## The cash flow diagram
<!-- bite: 6d8eb3e8-1074-4c4b-bd06-7bd82b279db0 -->

> **A cash flow diagram is a drawing of all the money coming in and going out of a project, placed on a time line.**

These are the rules:

1. Draw a line from left to right and mark the years. **0** is today, the start.
2. An arrow **up** is money in. An arrow **down** is money out.
3. Draw to **scale**: twice the money means twice the length.
4. Two amounts in the same year get two arrows, side by side, so that we can still see each one.
5. Say **whose side** you are drawing. The money you pay is money another person receives.

## Seeing the five kinds on one diagram
<!-- bite: ca08b028-300a-4d4a-8b3d-002a359f5a6f -->

Here is a machine with all five kinds, from the owner's side:

![Cash flow diagram of a machine from the owner's side. Down: first cost 600,000 today, O and M 80,000 at the end of years 1, 2 and 3, and an overhaul of 150,000 at the end of year 2. Up: revenue 400,000 at the end of years 1, 2 and 3, and salvage value 120,000 at the end of year 3.](images/ecn451-five-kinds.svg)

Check year 2. The O&M and the overhaul both happen then, so they stand side by side. In year 3, the revenue and the salvage value do the same.

## Start of the year or end of the year?
<!-- bite: 14c2a84c-fd9a-4281-aac1-5074ca71a615 -->

A year is long. Where exactly in the year do we put the arrow? There is an agreed way:

- **At the start of the year:** rent, insurance and lease (paying to use a thing, such as land, without owning it). The landlord collects before you enter!
- **At the end of the year:** O&M, revenue, overhaul and salvage value.

One more thing. The end of year 1 and the start of year 2 are the same moment, just like midnight on 31 December. So they share one mark on the line:

![A time line marked 0, 1, 2 and 3. Year 1 is the space between 0 and 1. The mark at 1 is both the end of year 1 and the start of year 2.](images/ecn451-year-marks.svg)

So the rent for year 1 goes at mark 0, and the rent for year 2 goes at mark 1. If a question tells you a different time, follow the question.

## Worked example 3: a two-year loan
<!-- bite: 9137439d-df92-4a4a-a373-1dc7b4d888d4 -->

**The question.** You borrow ₦200,000 at 10% a year. At the end of each year you pay back half of the principal, plus the interest for that year. How much do you pay each year?

**The formulas.**

- Interest for the year = rate × what you still owe
- Payment = part of the principal + interest for the year

**What we know:** principal = ₦200,000, rate = 0.10, half of the principal = ₦100,000. **What we want:** payment 1 = ?, payment 2 = ?

**Year 1.** You owe the full ₦200,000.

- Interest = 0.10 × 200,000 = ₦20,000
- Payment 1 = 100,000 + 20,000 = **₦120,000**

**Year 2.** You have paid back ₦100,000, so you now owe 200,000 − 100,000 = ₦100,000.

- Interest = 0.10 × 100,000 = ₦10,000
- Payment 2 = 100,000 + 10,000 = **₦110,000**

![The two loan payments. Payment 1 is 100,000 of principal and 20,000 of interest, 120,000. Payment 2 is 100,000 of principal and 10,000 of interest, 110,000.](images/ecn451-loan-payments.svg)

Why did the second payment fall? You pay rent only on the money still with you, and by year 2 half of it has gone back.

## Worked example 4: drawing the loan from both sides
<!-- bite: 7b1b6c45-3700-451e-bdc2-a4c0ab8783ff -->

**The question.** Draw the loan in worked example 3 for the borrower, then for the bank.

**The borrower (you).** The ₦200,000 comes to you today, so it goes up. The two payments leave you, so they go down:

![Cash flow diagram of the loan from the borrower's side: 200,000 naira up at 0, 120,000 down at the end of year 1 and 110,000 down at the end of year 2.](images/ecn451-loan-borrower.svg)

**The bank.** It is the same money at the same times. But the bank gives first and collects later, so every arrow turns over:

![Cash flow diagram of the same loan from the bank's side: 200,000 naira down at 0, 120,000 up at the end of year 1 and 110,000 up at the end of year 2.](images/ecn451-loan-bank.svg)

Both drawings are correct. That is why you must write whose side it is.

When we write cash flows as numbers, money in is **+** and money out is **−**. So yours are +200,000, −120,000 and −110,000.

## Worked example 5: a shop that pays rent
<!-- bite: 4f62d016-c9cf-4ba4-a618-3dc2ede5131b -->

**The question.** You rent a shop for 3 years. The rent is ₦120,000 a year, paid on the first day of each year. The shop brings in ₦250,000 a year. Draw your cash flow diagram.

**Step 1: place the rent.** It is paid at the *start* of years 1, 2 and 3. Those are marks **0, 1 and 2**, pointing down.

**Step 2: place the revenue.** It counts at the *end* of years 1, 2 and 3. Those are marks **1, 2 and 3**, pointing up.

![Cash flow diagram of the shop from the owner's side. Rent of 120,000 naira goes down at 0, 1 and 2. Revenue of 250,000 goes up at 1, 2 and 3.](images/ecn451-shop.svg)

Look at the two ends. At 0 you only pay, and at 3 you only collect.

**Does it matter if we put the rent at the end of the year?** Yes! Paying ₦120,000 one year later lets you save it first. At 10%, that is 0.10 × 120,000 = ₦12,000 of interest. So the wrong drawing makes the shop look cheaper than it is.

## Two kinds of cash flow diagram
<!-- bite: e00b838e-de56-45dc-8a5f-1bb41e4ac3b5 -->

The shop earned money every year. But some things never earn a naira, and you still have to buy them:

> **In a revenue-dominated cash flow diagram, most of the arrows point up, because the project earns money.**

> **In a cost-dominated cash flow diagram, most or all of the arrows point down, and the only money in may be the salvage value.**

![Two cash flow diagrams. The bus: 10 million down at year 0, then 4 million up in each of years 1 to 4. The generator: 10 million down at year 0, 2 million down in each of years 1 to 4, and only 1 million up, the salvage value in year 4](images/ecn451-m2-two-diagrams.svg)

**Alike:** both have a time line, up for in and down for out, and usually a large cost at 0.

**Different:** a bus collects fares every year, so pick the bus worth **the most** in today's money. A hospital's standby generator only eats fuel, so pick the one that costs **the least** in today's money.

## Worked example 6: the barber and the school
<!-- bite: fa8c2ca7-3883-45ae-92ad-55a6ac418e31 -->

**The question.** Two people each spend ₦600,000 today, and both plan for 4 years. A barber buys chairs and clippers and collects ₦250,000 at the end of each year. A school buys water tanks, pays ₦50,000 at the end of each year to clean them, and sells them for ₦100,000 at the end of year 4. Which kind of diagram does each one have?

**Step 1: ask what comes in.** The barber earns every year. The school gets money only once, from the sale.

**Step 2: draw both.**

![Two cash flow diagrams. The barber: 600,000 naira down at 0, then 250,000 up in each of years 1 to 4. The school: 600,000 down at 0, 50,000 down in each of years 1 to 4, and 100,000 up in year 4](images/ecn451-barber-school.svg)

**The answer.** The barber's is **revenue-dominated** and the school's is **cost-dominated**.

Two things can trick you here:

1. The barber's *longest* arrow points down. That doesn't matter, because the first cost is a big arrow in nearly every project.
2. The school has an arrow pointing up. But selling old tanks is not earning. It is only salvage value.

## Common pitfalls
<!-- bite: b25c7a1f-8692-4fbf-90ef-0d2b75b4424d -->

1. **Adding money from different years.** Move the amounts to the same time first, then add or compare.
2. **Multiplying when you should divide.** Going forward, the amount gets bigger. Coming back, it gets smaller. If yours went the wrong way, you used the wrong one.
3. **Charging interest on the old loan.** In year 2, use what is *still owed*, not what was borrowed.
4. **Not saying whose side it is.** The borrower's arrows and the bank's arrows are opposite.
5. **Putting rent at the end of the year.** Rent, lease and insurance go at the start.
6. **Joining two arrows into one.** If revenue and salvage value come in the same year, draw both.
7. **Calling a project cost-dominated because of its first cost.** Look at what happens in the years after it.

## Limits: what we can't do yet
<!-- bite: 161a73c0-f380-4d8a-b446-8b5d532d44b3 -->

1. **The diagram shows amounts and times, not worth.** Two arrows of the same length in different years are not worth the same.
2. **Our formula moves money by one year only.** The generator in [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] needs 3 years, and that comes next.
3. **The answer depends on the rate.** At 10%, ₦330,000 next year is worth ₦300,000 today. At another rate it is worth something else.

## Check your understanding
<!-- bite: 7edd26f9-1334-4744-bba5-64ede3b17a56 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a2ac4af6" -->
   Which of these is NOT one of the four reasons a naira today is worth more than a naira in the future?

   - [ ] Interest
   - [ ] Inflation
   - [ ] Risk
   - [x] Salvage value

   <details><summary>Answer</summary>

   Salvage value. It is the money you get when you sell a thing at the end of its use. The four reasons are interest, inflation, opportunity cost and risk.

   </details>

2. <!-- q: gap id="6e38e159" answers="discounting;compounding" -->
   Fill in the gaps. Moving future money back to its present value is called ___. Moving present money forward to its future value is called ___.

   <details><summary>Answer</summary>

   Discounting goes back in time. Compounding goes forward.

   </details>

3. <!-- q: mcq id="851ec814" -->
   Insurance of ₦80,000 is paid on the first day of every year, for a project that lasts 3 years. Where do its arrows go on the cash flow diagram?

   - [x] At 0, 1 and 2, pointing down
   - [ ] At 1, 2 and 3, pointing down
   - [ ] At 0, 1 and 2, pointing up
   - [ ] All together at 3, pointing down

   <details><summary>Answer</summary>

   At 0, 1 and 2, pointing down. Insurance is paid at the start of the year, and the start of year 1 is mark 0. It is money out, so it points down.

   </details>

4. <!-- q: mcq id="352700f2" -->
   A bank lends a farmer ₦500,000 today. On the *bank's* cash flow diagram, how is this ₦500,000 drawn?

   - [ ] An arrow up at 0
   - [x] An arrow down at 0
   - [ ] An arrow up at 1
   - [ ] An arrow down at 1

   <details><summary>Answer</summary>

   An arrow down at 0. The money leaves the bank today. On the farmer's diagram the same money is an arrow up at 0.

   </details>

5. <!-- q: open id="78f8cef6" -->
   What is the time value of money, and why can't you simply add a project's costs and benefits when they happen in different years? (5 marks)

   <details><summary>Answer</summary>

   The time value of money is the principle that a sum of money today is worth more than the same sum in the future, because money you have today can earn more money.

   So amounts from different years are not worth the same, even when the numbers are equal. The reasons are:

   1. interest: money today can be saved or lent, and it grows;
   2. inflation: prices rise, so the same money buys less later;
   3. opportunity cost: while you wait for money, you give up what you could have done with it;
   4. risk: future money may not come.

   The amounts must first be moved to the same time, by compounding or discounting. Then they can be added or compared.

   </details>

6. <!-- q: mcq id="d602be6f" -->
   A street buys a transformer for ₦5,000,000, pays ₦200,000 a year to service it, and sells it for ₦400,000 after 10 years. What kind of cash flow diagram is this?

   - [ ] Revenue-dominated, because the sale brings money in
   - [x] Cost-dominated, because the only money in is the salvage value
   - [ ] Revenue-dominated, because the street benefits from the light
   - [ ] Neither, because it has arrows both up and down

   <details><summary>Answer</summary>

   Cost-dominated. Money goes out at the start and every year, and the one arrow up is the salvage value.

   </details>

7. <!-- q: open id="4ebf3131" -->
   Compare and contrast revenue-dominated and cost-dominated cash flow diagrams, with an example of each. (4 marks)

   <details><summary>Answer</summary>

   **Alike:** both show money on a time line, up for money in and down for money out, and both usually start with a large cost at year 0.

   **Different:** in a revenue-dominated diagram most arrows point up because the project earns money, so we pick the option with the highest present worth. In a cost-dominated diagram most or all arrows point down, and the only money in may be the salvage value, so we pick the option with the lowest cost.

   **Examples:** a cinema that sells tickets every year is revenue-dominated. A fire engine that a town buys and maintains is cost-dominated.

   </details>

## Check your understanding: worked problems
<!-- bite: d859575b-16d1-4a4d-a535-b3aa36c12b7c -->

Take a pen and paper for these.

1. <!-- q: exact id="b75c75a9" answer="56000" accept="₦56,000|56,000|N56,000" -->
   You save ₦50,000 in a bank that pays 12% a year. How much do you have after one year, in naira?

   <details><summary>Answer</summary>

   $F = P \times (1 + i)$

   - 50,000 × (1 + 0.12)
   - 50,000 × 1.12
   - **₦56,000**

   </details>

2. <!-- q: exact id="788cae0a" answer="200000" accept="₦200,000|200,000|N200,000" -->
   A customer will pay you ₦230,000 one year from now. The interest rate is 15% a year. What is that money worth today, in naira?

   <details><summary>Answer</summary>

   $P = \dfrac{F}{1 + i}$

   - 230,000 ÷ (1 + 0.15)
   - 230,000 ÷ 1.15
   - **₦200,000**

   </details>

3. <!-- q: exact id="1b13256e" answer="-1200" accept="1200|-₦1,200|₦1,200|-1,200|1,200" -->
   You borrow ₦2,000 at 10% a year. At the end of year 1 you pay back half of the principal, plus the interest for that year. What is your cash flow at the end of year 1, in naira? Use a minus sign if the money leaves you.

   <details><summary>Answer</summary>

   - Interest = 0.10 × 2,000 = ₦200
   - Half of the principal = 2,000 ÷ 2 = ₦1,000
   - Payment = 1,000 + 200 = ₦1,200

   The money leaves you, so the cash flow is **−1,200**.

   </details>

4. <!-- q: exact id="5c3de643" answer="-3150" accept="3150|-₦3,150|₦3,150|-3,150|3,150" -->
   You borrow ₦6,000 at 5% a year for 2 years. At the end of each year you pay back half of the principal, plus the interest on what you still owed during that year. What is your cash flow at the end of year 2, in naira? Use a minus sign if the money leaves you.

   <details><summary>Answer</summary>

   - Half of the principal = 6,000 ÷ 2 = ₦3,000
   - Still owed in year 2 = 6,000 − 3,000 = ₦3,000
   - Interest = 0.05 × 3,000 = ₦150
   - Payment = 3,000 + 150 = ₦3,150

   The money leaves you, so the cash flow is **−3,150**.

   </details>

5. <!-- q: sketch id="5308a1b7" -->
   A machine costs ₦50,000 today. It earns ₦20,000 at the end of each of years 1, 2 and 3. At the end of year 3 it is sold for ₦5,000. Draw its cash flow diagram from the owner's side.

   <details><summary>Answer</summary>

   ![Cash flow diagram of the machine from the owner's side: 50,000 naira down at 0, 20,000 up at 1, 2 and 3, and a separate 5,000 up at 3.](images/ecn451-quiz-machine.svg)

   What to check:
   - a line from left to right, marked 0, 1, 2, 3;
   - one arrow down at 0, for the ₦50,000;
   - arrows up at 1, 2 and 3, for the ₦20,000 each year;
   - the ₦5,000 as its own arrow up at 3, not joined to the ₦20,000.

   </details>

## Before moving on
<!-- bite: 1f798ed2-768a-4e8d-903f-83dfc7cf6634 -->

You can say why today's naira is worth more, move money one year forward or back, draw a cash flow diagram, and say which of the two kinds it is. If you can give the four reasons without looking, move on.

**Next:** [[engineering-economics/05-time-value-of-money-2|Time Value of Money 2]]. What if the money stays in the bank for 5 years, not one? In year 2, does the bank pay you interest on last year's interest too? That one question separates simple interest from compound interest.

## Related
<!-- bite: e6856c9c-b9bd-4f67-af4d-bdde3935837b -->

- [[engineering-economics/03-cost-concepts-2|Cost Concepts 2]]: the costs that become the arrows pointing down.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 0e8337bb-ccea-4125-8c9e-1197d96c110c -->

**Level:** Beginner.

**Covers:** the meaning of the time value of money, its four reasons, the terms, moving money by one year, the five kinds of project cash flow, the cash flow diagram and its two kinds (revenue-dominated and cost-dominated), with six worked examples: a gift, a promise to pay, a loan, the same loan from both sides, a rented shop, and a barber beside a school.

**Source:** the author's own GEG 501 note, section 3. The amounts in the worked examples are made-up numbers.
