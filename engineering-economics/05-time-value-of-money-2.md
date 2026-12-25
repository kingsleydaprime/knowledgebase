---
id: 34f83494-722a-499e-a7a8-cb3d2da11eb7
---

# Time Value of Money 2: Simple Interest, Compound Interest and Equivalence

**Money grows slowly when only the first amount earns interest, and quickly when the interest earns interest too.**

## Before you start
<!-- bite: 08720254-6840-4346-ba49-eb5e24ff81e7 -->

You should have read [[engineering-economics/04-time-value-of-money-1|Time Value of Money 1]]. There we moved money by one year. Now we move it by as many years as we like.

By the end of this lesson you can:

1. work out simple interest and compound interest, and say how they differ;
2. move money forward or back by many years;
3. compare two payment plans fairly, even when the money comes at different times.

## What simple and compound interest are
<!-- bite: b2aa73c1-986b-4ea2-a14f-eeac153d9b63 -->

You put ₦100,000 in a bank at 10% a year. After one year, you have earned ₦10,000. In year 2, what should the bank pay you interest on? The ₦100,000 you brought, or the ₦110,000 that is now there?

If the answer is ₦100,000, it is simple interest.

> **Simple interest is interest calculated on the principal only.**

If the answer is ₦110,000, it is compound interest.

> **Compound interest is interest calculated on the principal and on the interest already earned.**

The **principal** is the money you started with. So the only difference is this: does the interest join the principal, or does it stand aside?

## Think of it like this
<!-- bite: 375541e1-f576-411d-a03f-60e968fff268 -->

You buy one hen, and each year a hen gives you one chick that grows up.

If you sell every chick, you always have one hen. You get one chick each year, and it never changes. That is simple interest.

If you keep the chicks, they become hens and have their own chicks. One becomes two, two become four, four become eight. That is compound interest.

**Where the picture stops working.** Hens fall sick, and you must feed them. Interest follows the formula exactly, as long as the rate stays the same and nobody takes money out.

## Terms used in simple and compound interest
<!-- bite: 33f91507-682c-4c7e-8cae-cf8e6237f257 -->

1. **Principal ($P$)**: This is the money at the start. When we move money through time, it is also the present value.
2. **Interest ($I$)**: This is the extra money earned or paid, in naira.
3. **Interest rate ($i$)**: This is the interest for one period, as a part of the money. We write 8% as 0.08.
4. **Period**: This is the time between one interest payment and the next. It is one year in this lesson.
5. **Number of periods ($n$)**: This is how many times interest is added.
6. **Future value ($F$)**: This is what the money becomes after $n$ periods.

## Simple interest
<!-- bite: 04ab67d3-1214-4ccf-a0c2-862b499065ef -->

At 10%, ₦100,000 earns ₦10,000 each year. So in 3 years it earns ₦10,000 three times. In words: the interest is the principal, times the rate, times the number of years.

$$I = P \times i \times n$$

And what you have at the end is what you started with, plus the interest:

$$F = P + I$$

Do people use it? Sometimes, for short loans between friends or small lenders. Engineers rarely do, because banks and businesses don't leave interest standing aside. They put it to work.

## Worked example 1: simple interest on a loan
<!-- bite: cf88791c-87ef-4a7b-baa8-c850e67bcaa4 -->

**The question.** You lend your cousin ₦200,000 for 4 years at 5% simple interest a year. How much interest do you earn, and how much do you collect at the end?

**The formulas.** $I = P \times i \times n$ and $F = P + I$

**What we know:** $P$ = ₦200,000, $i$ = 5% = 0.05, $n$ = 4. **What we want:** $I$ = ?, $F$ = ?

$$\begin{aligned}
I &= 200{,}000 \times 0.05 \times 4 &&\text{put the values in} \\
I &= 10{,}000 \times 4 &&\text{multiply by the rate} \\
I &= \mathbf{40{,}000} &&\text{multiply by the years}
\end{aligned}$$

$$\begin{aligned}
F &= 200{,}000 + 40{,}000 &&\text{put the values in} \\
F &= \mathbf{240{,}000} &&\text{add}
\end{aligned}$$

You earn **₦40,000** and collect **₦240,000**.

![Simple interest on 200,000 naira at 5 percent. The interest grows by the same 10,000 each year: 210,000, 220,000, 230,000 and 240,000.](images/ecn451-simple-years.svg)

The orange part grows by the same ₦10,000 every year. That is how you know it is simple.

## Compound interest, one year at a time
<!-- bite: 4f55204d-0849-412e-bb37-de38854072e9 -->

Now let the interest join the principal. Put ₦100,000 in the bank at 10%, and don't touch it:

| Year | Start of the year | Interest (10%) | End of the year |
| --- | --- | --- | --- |
| 1 | ₦100,000 | ₦10,000 | ₦110,000 |
| 2 | ₦110,000 | ₦11,000 | ₦121,000 |
| 3 | ₦121,000 | ₦12,100 | ₦133,100 |

Look at the interest column. It is growing! Each year, the bank pays on a bigger amount.

![Compound interest on 100,000 naira at 10 percent. After year 1: 110,000. Year 2: 121,000, of which 1,000 is interest on interest. Year 3: 133,100, of which 3,100 is interest on interest.](images/ecn451-compound-years.svg)

The red part is the interest on interest. Simple interest never has it.

## The compound interest formula
<!-- bite: 55aab284-f6bd-4bfa-a1dc-d0b9634d87dd -->

Must we make a table every time? No. In [[engineering-economics/04-time-value-of-money-1|lesson 04]], moving forward one year meant multiplying by $(1 + i)$. So for 3 years, do it 3 times:

$$F = P \times (1 + i) \times (1 + i) \times (1 + i)$$

Multiplying a number by itself again and again has a short form. We write a small number on top to say how many times it appears: $1.1^3$ means $1.1 \times 1.1 \times 1.1$. That small number is called a **power** or **index**.

So for $n$ years:

$$F = P(1 + i)^n$$

To come back to today, divide by the same thing:

$$P = \frac{F}{(1 + i)^n}$$

Test it on our table: 1.1 × 1.1 × 1.1 = 1.331, and 100,000 × 1.331 = ₦133,100. It matches!

On a calculator, use the $x^y$ key: type 1.1, press $x^y$, type 3, press =.

## Worked example 2: going forward three years
<!-- bite: 5bd1f34f-876e-46e3-905d-9d816aa4a8c4 -->

**The question.** A company saves ₦500,000 today for a new machine. The bank pays 8% a year, compounded each year. How much will be there after 3 years?

"Compounded each year" means the interest joins the principal once a year.

**The formula.** $F = P(1 + i)^n$

**What we know:** $P$ = ₦500,000, $i$ = 0.08, $n$ = 3. **What we want:** $F$ = ?

$$\begin{aligned}
F &= 500{,}000 \times (1 + 0.08)^3 &&\text{put the values in} \\
F &= 500{,}000 \times 1.08^3 &&\text{add inside the bracket} \\
F &= 500{,}000 \times 1.259712 &&1.08 \times 1.08 \times 1.08 \\
F &= \mathbf{629{,}856} &&\text{multiply}
\end{aligned}$$

The company will have **₦629,856**.

![Going forward at 8 percent: 500,000 naira today, 540,000 after 1 year, 583,200 after 2 years and 629,856 after 3 years, multiplying by 1.08 each time.](images/ecn451-forward-three.svg)

## Worked example 3: coming back three years
<!-- bite: d7890034-5d49-4d1b-8439-55182764fab0 -->

**The question.** You need ₦432,000 in 3 years to pay school fees. A co-operative pays 20% a year, compounded each year. How much must you put in today?

**The formula.** Start from the one we know, and get $P$ alone:

$$\begin{aligned}
F &= P(1 + i)^n \\
\frac{F}{(1 + i)^n} &= P &&\text{divide both sides by } (1 + i)^n
\end{aligned}$$

**What we know:** $F$ = ₦432,000, $i$ = 0.20, $n$ = 3. **What we want:** $P$ = ?

$$\begin{aligned}
P &= \frac{432{,}000}{(1 + 0.20)^3} &&\text{put the values in} \\
P &= \frac{432{,}000}{1.20^3} &&\text{add inside the bracket} \\
P &= \frac{432{,}000}{1.728} &&1.2 \times 1.2 \times 1.2 \\
P &= \mathbf{250{,}000} &&\text{divide}
\end{aligned}$$

Put in **₦250,000** today.

![Coming back at 20 percent: 432,000 naira in 3 years is 360,000 at year 2, 300,000 at year 1 and 250,000 today, dividing by 1.20 each time.](images/ecn451-back-three.svg)

## Simple and compound side by side
<!-- bite: 825a6223-4449-4c37-b7e5-07c3677d287d -->

Does the difference matter? Take ₦100,000 at 10% again, and leave it for longer:

| After | Simple | Compound | Difference |
| --- | --- | --- | --- |
| 1 year | ₦110,000 | ₦110,000 | ₦0 |
| 5 years | ₦150,000 | ₦161,051 | ₦11,051 |
| 20 years | ₦300,000 | ₦672,750 | ₦372,750 |

After one year they are equal, because there is no old interest yet. After 20 years, compound has more than double!

This is sweet when you save. When you *owe*, it is the same thing working against you.

## Seeing the difference grow
<!-- bite: 12f00705-1bc7-4d13-82c3-8454de782009 -->

![100,000 naira at 10 percent for 20 years. Simple interest is a straight line that reaches 300,000. Compound interest is a curve that reaches 672,750.](images/ecn451-simple-or-compound.svg)

Simple interest is a straight line, because it adds the same amount every year. Compound interest bends upwards, because it adds more every year.

## Economic equivalence
<!-- bite: e6e4cda3-8441-4942-a386-f8f288823241 -->

We know that ₦100,000 today becomes ₦121,000 in 2 years at 10%. So if 10% is your rate, which one do you prefer? Neither! You can turn one into the other.

> **Economic equivalence means that cash flows at different times have the same value when they are moved to the same point in time at the same interest rate.**

![At 10 percent, 100,000 naira today, 110,000 in one year and 121,000 in two years are equivalent.](images/ecn451-equivalent.svg)

The rate matters. At 5%, ₦100,000 becomes only 100,000 × 1.05 × 1.05 = ₦110,250 in 2 years. So at 5%, it is *not* equivalent to ₦121,000.

## How to compare two plans
<!-- bite: b8471416-8980-44f9-8e6f-1293ee4d8ff6 -->

Equivalence gives us a fair way to compare plans that pay at different times. Follow three steps:

1. Choose one point in time. Today is the usual one.
2. Move every amount there, with the same rate.
3. Add them up for each plan, then compare.

## Worked example 4: a little each year, or once today?
<!-- bite: 5b0da66e-e928-40b7-a685-b2ee58203e4b -->

**The question.** A customer owes you money and gives you two plans. Plan 1: ₦1,000 at the end of each year for 5 years. Plan 2: ₦4,000 today. Your rate is 10%. Which plan is better for you?

Plan 1 gives ₦5,000 in total, so it looks better. But that money comes late.

**The formula.** Present value of each payment = payment ÷ $(1 + i)^n$

**What we know:** payment = ₦1,000, $i$ = 0.10, $n$ = 1 to 5. **What we want:** plan 1 today = ?

| Payment at the end of | Divide by | Worth today |
| --- | --- | --- |
| Year 1 | 1.1 | ₦909.09 |
| Year 2 | 1.1² = 1.21 | ₦826.45 |
| Year 3 | 1.1³ = 1.331 | ₦751.31 |
| Year 4 | 1.1⁴ = 1.4641 | ₦683.01 |
| Year 5 | 1.1⁵ = 1.61051 | ₦620.92 |

Add the last column: ₦3,790.78, so plan 1 is worth about **₦3,791** today.

Plan 2 is worth ₦4,000 today. **Plan 2 is better**, by about ₦209.

![Each 1,000 naira payment is worth less today the later it comes: 909, 826, 751, 683 and 621 naira.](images/ecn451-five-payments.svg)

## Worked example 5: the generator, done fairly
<!-- bite: 9c4c0312-1af8-4b7c-834a-69c06394b54a -->

**The question.** In [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] we compared two power options as if all the naira were equal. Do it again fairly, at 10%:

| | Option A | Option B |
| --- | --- | --- |
| Paid today | ₦480,000 | ₦450,000 |
| Running cost, end of years 1, 2 and 3 | ₦240,000 | ₦150,000 |
| Salvage value, end of year 3 | ₦120,000 | ₦60,000 |

**The formula.** Cost today = paid today + (each running cost ÷ $1.1^n$) − (salvage value ÷ $1.1^3$)

**What we know:** the table, 1.1, 1.1² = 1.21 and 1.1³ = 1.331. **What we want:** the cost of A and of B, today.

| To the nearest naira | Option A | Option B |
| --- | --- | --- |
| Paid today | 480,000 | 450,000 |
| Year 1 running ÷ 1.1 | + 218,182 | + 136,364 |
| Year 2 running ÷ 1.21 | + 198,347 | + 123,967 |
| Year 3 running ÷ 1.331 | + 180,316 | + 112,697 |
| Salvage ÷ 1.331 | − 90,158 | − 45,079 |
| **Cost today** | **₦986,687** | **₦777,949** |

**B is still cheaper**, by 986,687 − 777,949 = ₦208,738.

![Cost of the generator options in today's money at 10 percent. Option A is 986,687 naira and option B is 777,949.](images/ecn451-generator-fair.svg)

In [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] the gap was ₦240,000. The winner is the same, but the true gap is smaller, because part of B's saving comes in later years.

## Common pitfalls
<!-- bite: 931b35c3-39c2-4f81-b1c6-35190f8a036a -->

1. **Using simple interest when the question says "compounded".** Compounded means $F = P(1 + i)^n$.
2. **Writing 8% as 8.** It is 0.08. With 8, your money would become nine times bigger every year!
3. **Multiplying by $n$ when it is a power.** $1.1^3$ is 1.1 × 1.1 × 1.1 = 1.331. It is not 1.1 × 3 = 3.3.
4. **Comparing totals.** ₦5,000 spread over 5 years lost to ₦4,000 today. Move the money first.
5. **Using a different rate for each plan.** Equivalence needs one rate and one point in time.
6. **Counting the years wrongly.** A payment at the end of year 5 comes back 5 years.

## Limits: what these formulas assume
<!-- bite: 3623999c-ca86-4162-a92f-e614d302ae6b -->

1. **The rate stays the same.** Real rates go up and down. If the rate changes, multiply by each year's own $(1 + i)$.
2. **Nobody adds or takes out money.** If they do, move each amount separately, as we did with the five payments.
3. **Worth more does not mean safer.** The formula doesn't know if the customer will really pay you.

## Check your understanding
<!-- bite: 01573908-b3a3-41a0-8c3e-12fc7ccd9a89 -->

Try each one before you open the answer.

1. <!-- q: mcq id="189f5091" -->
   A lender charges 10% a year on the original loan only, however long you keep the money. What kind of interest is this?

   - [x] Simple interest
   - [ ] Compound interest
   - [ ] Economic equivalence
   - [ ] Discounting

   <details><summary>Answer</summary>

   Simple interest. It is calculated on the principal only.

   </details>

2. <!-- q: gap id="6f4d29ad" answers="principal;interest" -->
   Fill in the gaps. Compound interest is calculated on the ___ and on the ___ already earned.

   <details><summary>Answer</summary>

   Principal; interest.

   </details>

3. <!-- q: mcq id="1a69586b" -->
   At 20% a year, which amount in 2 years is equivalent to ₦10,000 today?

   - [ ] ₦10,000
   - [ ] ₦14,000
   - [x] ₦14,400
   - [ ] ₦24,000

   <details><summary>Answer</summary>

   ₦14,400, because 10,000 × 1.2 × 1.2 = 14,400. If you chose ₦14,000, you used simple interest.

   </details>

4. <!-- q: mcq id="f1aacb5a" -->
   Plan A pays ₦2,000 at the end of each year for 3 years. At 10%, those payments are worth ₦4,973.70 today. Plan B pays ₦5,000 today. Which plan is worth more to the person receiving it?

   - [ ] Plan A, because it pays ₦6,000 in total
   - [x] Plan B, because ₦5,000 today is more than ₦4,973.70 today
   - [ ] They are equivalent, because both are about ₦5,000

   <details><summary>Answer</summary>

   Plan B. Compare values at one point in time, not totals.

   </details>

5. <!-- q: open id="73445924" -->
   What is the difference between simple and compound interest, and why do engineers use compound interest? (5 marks)

   <details><summary>Answer</summary>

   Simple interest is calculated on the principal only, so the interest is the same every year: $I = P \times i \times n$.

   Compound interest is calculated on the principal and on the interest already earned, so the interest grows every year: $F = P(1 + i)^n$.

   Engineers use compound interest because it is how money really behaves. People and banks don't leave earned interest idle; they put it to work again. Loans, mortgages, leases and savings all follow it.

   </details>

## Check your understanding: worked problems
<!-- bite: 9192ef9f-4c1a-48c5-87b0-922b6a98d596 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="8ca86501" answer="27000" accept="27,000|₦27,000|N27,000" -->
   ₦150,000 is saved at 6% simple interest a year for 3 years. How much interest does it earn, in naira?

   <details><summary>Answer</summary>

   $I = P \times i \times n$

   - 150,000 × 0.06 × 3
   - 9,000 × 3
   - **₦27,000**

   </details>

2. <!-- q: exact id="1a457f0e" answer="280985.6" sigfigs="5" tolerance="1" -->
   ₦200,000 is saved at 12% a year, compounded each year, for 3 years. What does it become, in naira?

   <details><summary>Answer</summary>

   $F = P(1 + i)^n$

   - 200,000 × 1.12³
   - 200,000 × 1.404928
   - **₦280,985.60**

   </details>

3. <!-- q: exact id="cc6cb019" answer="661157.02" sigfigs="5" tolerance="1" -->
   You will receive ₦800,000 in 2 years. The rate is 10% a year, compounded each year. What is that money worth today, in naira?

   <details><summary>Answer</summary>

   $P = \dfrac{F}{(1 + i)^n}$

   - 800,000 ÷ 1.1²
   - 800,000 ÷ 1.21
   - **₦661,157.02**

   </details>

4. <!-- q: exact id="39f5a41d" answer="500" accept="₦500|N500" -->
   ₦50,000 is saved at 10% a year for 2 years. How much more does compound interest earn than simple interest, in naira?

   <details><summary>Answer</summary>

   - Simple: 50,000 × 0.10 × 2 = ₦10,000
   - Compound: 50,000 × 1.1² = 50,000 × 1.21 = ₦60,500, so the interest is 60,500 − 50,000 = ₦10,500
   - Difference: 10,500 − 10,000 = **₦500**

   </details>

5. <!-- q: exact id="f893441a" answer="7260" accept="7,260|₦7,260|N7,260" -->
   ₦60,000 is saved at 10% a year, compounded each year. How much interest does it earn in year 3 alone, in naira?

   <details><summary>Answer</summary>

   - Money at the start of year 3: 60,000 × 1.1² = 60,000 × 1.21 = ₦72,600
   - Interest in year 3: 0.10 × 72,600 = **₦7,260**

   </details>

## Before moving on
<!-- bite: c79b880c-c431-44f5-a007-712775311b81 -->

You can work out simple and compound interest, move money any number of years, and compare two plans fairly. If you can write $F = P(1 + i)^n$ and turn it round to find $P$, move on.

**Next:** [[engineering-economics/06-interest-factors-1|Interest Factors 1]]. In worked example 4 we divided five times to move five equal payments. What if there were 30? That lesson does it in one step.

## Related
<!-- bite: 99f97407-80da-4457-9455-42ea5a478080 -->

- [[engineering-economics/08-nominal-and-effective-interest|Nominal and Effective Interest]]: what happens when interest is added every month.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: dbb564ae-eb77-4e53-b94a-af9f02ba9f28 -->

**Level:** Beginner.

**Covers:** simple interest, compound interest and economic equivalence, with five worked examples: a loan to a cousin, saving for a machine, school fees, two payment plans, and the generator from [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] in today's money.

**Source:** the author's own GEG 501 note, section 3. The amounts in worked examples 1, 2, 3 and 5 are made-up numbers.
