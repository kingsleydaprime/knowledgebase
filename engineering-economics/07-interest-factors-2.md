---
id: 8a521a85-fcab-4fb7-87bc-fc4d88628a73
---

# Interest Factors 2: Gradient Series and Using the Factors

**The older a machine gets, the more it asks for each year.**

## Before you start
<!-- bite: 55417c12-3285-4ed0-bb12-f599357e9c8b -->

You should have read [[engineering-economics/06-interest-factors-1|Interest Factors 1]], because we use $P/A$ again.

By the end of this lesson you can:

1. tell an arithmetic gradient from a geometric gradient;
2. turn rising yearly costs into one equal yearly amount, or one amount today;
3. get factors from a table or a spreadsheet.

## What a gradient series is
<!-- bite: e792fa27-ea64-4ddb-9421-469fee777b3d -->

You service your generator every year. Year 1 costs ₦50,000. Year 2 costs ₦60,000. Then ₦70,000, ₦80,000 and ₦90,000. The payments are not equal, so $P/A$ can't do it alone.

But they are not scattered either. There is a pattern: ₦10,000 more, every year. When money follows a pattern like this, we call it a gradient series.

> **A gradient series is a series of cash flows that changes by a constant amount or a constant percentage every period.**

**Gradient** means slope. If you draw the payments, the tops make a slope, like a hill.

There are two kinds, and the difference is in how it climbs:

- **Arithmetic gradient**: it changes by the same *amount*, such as ₦10,000 more each year.
- **Geometric gradient**: it changes by the same *percentage*, such as 10% more each year.

## Think of it like this
<!-- bite: d13abca6-9069-42cd-908c-23fcf90514f6 -->

Two brothers get a pay rise every year. The first one gets ₦10,000 more each time. The second one gets 10% more each time.

The first brother climbs a staircase where every step has the same height. The second one climbs a staircase where each step is a little higher than the last, because 10% of a bigger salary is a bigger rise.

The first is an arithmetic gradient. The second is a geometric gradient.

**Where the picture stops working.** A staircase only takes you up if you climb it. A gradient can also go *down*, like a cost that falls every year. The method doesn't change.

## Terms used in gradient series
<!-- bite: 08fb15d6-aaaa-4b87-bb95-0664f6a9b66b -->

1. **Base amount**: This is the payment in year 1. In an arithmetic gradient, it is the part that stays the same every year.
2. **Gradient ($G$)**: This is the constant amount added each year, in naira. It starts in year 2.
3. **Growth rate ($g$)**: This is the constant percentage added each year, in a geometric gradient.
4. **First payment ($A_1$)**: This is the payment at the end of year 1, in a geometric gradient.
5. **Equal yearly amount ($A$)**: This is one flat payment every year that has the same value as the changing ones.

## Arithmetic gradient: two parts
<!-- bite: 2fc53d85-02e6-40e9-bf3d-447cd7f610c9 -->

Look inside the generator bills. Every year has the same ₦50,000. What rises is only what sits on top of it:

| Year | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Base | 50,000 | 50,000 | 50,000 | 50,000 | 50,000 |
| Gradient part | 0 | 10,000 | 20,000 | 30,000 | 40,000 |
| Bill | 50,000 | 60,000 | 70,000 | 80,000 | 90,000 |

![Generator bills for five years. The blue base is 50,000 naira every year. The orange gradient part is 0, 10,000, 20,000, 30,000 and 40,000 naira.](images/ecn451-gradient-parts.svg)

See year 1? The gradient part is **zero**. By year 5 it has been added only 4 times. So:

$$\text{Bill in year } n = \text{base} + (n - 1) \times G$$

## Worked example 1: finding G
<!-- bite: 03e626e8-9a54-4c88-b189-ae325aa3c353 -->

**The question.** A pump's repairs cost ₦34,000 in year 1 and ₦52,000 in year 4, rising by the same amount each year. What is $G$? What will year 6 cost?

**The formula.** Bill in year $n$ = base + $(n - 1) \times G$

**What we know:** base = ₦34,000, bill in year 4 = ₦52,000. **What we want:** $G$ = ?, bill in year 6 = ?

$$\begin{aligned}
52{,}000 &= 34{,}000 + (4 - 1) \times G &&\text{put the values in} \\
52{,}000 &= 34{,}000 + 3G &&\text{subtract inside the bracket} \\
18{,}000 &= 3G &&\text{take 34,000 from both sides} \\
\mathbf{6{,}000} &= G &&\text{divide both sides by 3}
\end{aligned}$$

$$\begin{aligned}
\text{Year 6} &= 34{,}000 + (6 - 1) \times 6{,}000 &&\text{put the values in} \\
\text{Year 6} &= 34{,}000 + 30{,}000 &&5 \times 6{,}000 \\
\text{Year 6} &= \mathbf{64{,}000} &&\text{add}
\end{aligned}$$

![Repair costs of the pump: 34,000, 40,000, 46,000, 52,000, 58,000 and 64,000 naira, rising by 6,000 each year.](images/ecn451-gradient-find.svg)

## The two gradient factors
<!-- bite: 45ae5e93-fecf-4207-8c6d-a5b1429b710d -->

The base is an equal payment, so $P/A$ handles it. The part that rises gets two new factors:

| You want | You have | Factor | Formula |
| --- | --- | --- | --- |
| Equal yearly amount $A$ | $G$ | $(A/G, i, n)$ | $\dfrac{1}{i} - \dfrac{n}{(1+i)^n - 1}$ |
| Amount today $P$ | $G$ | $(P/G, i, n)$ | $\dfrac{(1+i)^n - 1 - in}{i^2(1+i)^n}$ |

These two carry **only** the gradient part. So always add the base back:

$$\text{Equal yearly amount} = \text{base} + G \times (A/G, i, n)$$

$$\text{Amount today} = \text{base} \times (P/A, i, n) + G \times (P/G, i, n)$$

The formulas look frightening, but in most problems you read the factor from a table.

## Worked example 2: one flat payment, using A/G
<!-- bite: 5fd176f1-b4ae-484c-b67b-612091fe18ea -->

**The question.** The generator bills start at ₦50,000 and rise by ₦10,000 a year for 5 years. The rate is 10%. What equal yearly amount has the same value?

**The formula.** Equal yearly amount = base + $G \times (A/G, i, n)$

**What we know:** base = ₦50,000, $G$ = ₦10,000, $i$ = 0.10, $n$ = 5. **What we want:** equal yearly amount = ?

$$\begin{aligned}
(A/G, 10\%, 5) &= \frac{1}{0.10} - \frac{5}{1.1^5 - 1} &&\text{put the values in} \\
(A/G, 10\%, 5) &= \frac{1}{0.10} - \frac{5}{0.61051} &&1.1^5 = 1.61051 \\
(A/G, 10\%, 5) &= 10 - 8.1899 &&\text{divide each one} \\
(A/G, 10\%, 5) &= 1.8101 &&\text{subtract}
\end{aligned}$$

$$\begin{aligned}
\text{Equal yearly amount} &= 50{,}000 + 10{,}000 \times 1.8101 &&\text{put the values in} \\
\text{Equal yearly amount} &= 50{,}000 + 18{,}101 &&\text{multiply} \\
\text{Equal yearly amount} &= \mathbf{68{,}101} &&\text{add}
\end{aligned}$$

**What it means:** paying ₦68,101 every year is the same as paying the rising bills.

![The five generator bills with a dashed line across them at 68,101 naira, the equal yearly amount.](images/ecn451-gradient-flat.svg)

Why not ₦70,000, the simple average? Because the big bills come late, and late money is worth less.

## Worked example 3: one amount today, using P/G
<!-- bite: 68d7338f-4b1f-4810-8a8e-c9a2a1eb3529 -->

**The question.** Same generator bills: base ₦50,000, rising by ₦10,000 a year for 5 years, at 10%. How much must you keep today to pay all of them?

**The formula.** Amount today = base × $(P/A, i, n)$ + $G \times (P/G, i, n)$

**What we know:** base = ₦50,000, $G$ = ₦10,000. From the 10% table, at $n$ = 5: $P/A$ = 3.7908 and $P/G$ = 6.8618. **What we want:** amount today = ?

$$\begin{aligned}
\text{Amount today} &= 50{,}000 \times 3.7908 + 10{,}000 \times 6.8618 &&\text{put the values in} \\
\text{Amount today} &= 189{,}540 + 68{,}618 &&\text{multiply each one} \\
\text{Amount today} &= \mathbf{258{,}158} &&\text{add}
\end{aligned}$$

**What it means:** ₦258,158 in the bank today will pay all five bills, and finish.

![The five generator bills. Brought back to today they are worth 45,455, 49,587, 52,592, 54,641 and 55,883 naira.](images/ecn451-gradient-today.svg)

**Check it.** The flat payment from worked example 2 should give the same answer: 68,101 × 3.7908 = ₦258,157. It matches, apart from ₦1 of rounding.

## Worked example 4: when the cost goes down
<!-- bite: 11667bf8-021e-44ab-b0e0-5d2b766ca6be -->

**The question.** A new factory line wastes ₦90,000 of material in year 1. As workers learn, the waste falls by ₦10,000 each year, for 5 years. The rate is 10%. What equal yearly amount has the same value?

It is falling, so $G$ is **negative**. Everything else stays the same.

**The formula.** Equal yearly amount = base + $G \times (A/G, i, n)$

**What we know:** base = ₦90,000, $G$ = −₦10,000, $(A/G, 10\%, 5)$ = 1.8101. **What we want:** equal yearly amount = ?

$$\begin{aligned}
\text{Equal yearly amount} &= 90{,}000 + (-10{,}000) \times 1.8101 &&\text{put the values in} \\
\text{Equal yearly amount} &= 90{,}000 - 18{,}101 &&\text{multiply} \\
\text{Equal yearly amount} &= \mathbf{71{,}899} &&\text{subtract}
\end{aligned}$$

![Waste of 90,000, 80,000, 70,000, 60,000 and 50,000 naira, with a dashed line at 71,899 naira, the equal yearly amount.](images/ecn451-gradient-falling.svg)

This time the answer is *above* the average of ₦70,000, because the big amounts come early.

## Geometric gradient
<!-- bite: e79285f1-1afd-43f8-be53-83a87b8a05cb -->

Now the second brother. Fuel, wages and rent often rise by a percentage. If a cost is ₦100,000 and rises by 5% a year, you multiply by 1.05 each time:

- Year 1: ₦100,000
- Year 2: 100,000 × 1.05 = ₦105,000
- Year 3: 105,000 × 1.05 = ₦110,250

The rise was ₦5,000, then ₦5,250. It isn't constant, so there is no $G$, and $P/G$ can't help. There is a separate formula:

$$P = A_1 \times \frac{1 - \left(\dfrac{1 + g}{1 + i}\right)^n}{i - g}$$

$A_1$ is the first payment, $g$ is the growth rate and $i$ is the interest rate.

Does it remind you of [[engineering-economics/05-time-value-of-money-2|lesson 05]]? Arithmetic grows like simple interest, and geometric grows like compound interest.

## Worked example 5: fuel that rises by 5%
<!-- bite: aac07dce-e08a-430f-b220-c6e55dced0c9 -->

**The question.** Fuel for a machine costs ₦100,000 in year 1 and rises by 5% every year, for 3 years. The interest rate is 10%. What is it all worth today?

**The formula.** $P = A_1 \times \dfrac{1 - \left(\frac{1 + g}{1 + i}\right)^n}{i - g}$

**What we know:** $A_1$ = ₦100,000, $g$ = 0.05, $i$ = 0.10, $n$ = 3. **What we want:** $P$ = ?

$$\begin{aligned}
P &= 100{,}000 \times \frac{1 - (1.05 \div 1.10)^3}{0.10 - 0.05} &&\text{put the values in} \\
P &= 100{,}000 \times \frac{1 - 0.954545^3}{0.05} &&\text{divide; subtract the bottom} \\
P &= 100{,}000 \times \frac{1 - 0.86974}{0.05} &&\text{work out the power} \\
P &= 100{,}000 \times \frac{0.13026}{0.05} &&\text{subtract} \\
P &= 100{,}000 \times 2.6052 &&\text{divide} \\
P &= \mathbf{260{,}520} &&\text{multiply}
\end{aligned}$$

**Check it** by moving each payment: 90,909 + 86,777 + 82,832 = ₦260,518. It matches!

![Fuel bills of 100,000, 105,000 and 110,250 naira. Brought back to today they are worth 90,909, 86,777 and 82,832 naira.](images/ecn451-geometric-today.svg)

## When the growth and the interest are equal
<!-- bite: bbef81e3-a74f-4bd6-bd1f-c63dee098671 -->

What if fuel rises by 10% and the interest rate is also 10%? Then $i - g$ = 0, and you can't divide by zero. Is the question spoiled?

No, it becomes easier! The cost grows by 1.10 each year, and coming back to today divides by 1.10. They cancel. So every payment is worth the same today:

$$P = \frac{n \times A_1}{1 + i} \qquad \text{when } g = i$$

For ₦110,000 in year 1, rising by 10% for 4 years, at 10%:

$$P = \frac{4 \times 110{,}000}{1.10} = \frac{440{,}000}{1.10} = \mathbf{₦400{,}000}$$

## Getting factors from a table or a spreadsheet
<!-- bite: a646946d-f46d-4f60-b00b-50a26b3919f2 -->

You don't have to work out every factor by hand.

**From a table:** find the page for your interest rate, go down to your $n$, then read across to the factor you need.

**From a spreadsheet**, such as Excel or Google Sheets:

- Equal payments: `=PV(10%, 5, -50000)` gives ₦189,539. The minus sign tells it that you pay the money out.
- Any payments at all: type the five bills in cells B1 to B5. Then `=NPV(10%, B1:B5)` gives ₦258,157.

**NPV** brings each payment back to today and adds them. It believes that the first one comes at the end of year 1, just like our factors.

You can also join factors. To know what the generator bills come to at the end of year 5, go to today first, then forward: 258,158 × 1.61051 = about ₦415,766.

## Common pitfalls
<!-- bite: f0631b68-03ae-40e6-b55f-3e08964a1790 -->

1. **Starting $G$ in year 1.** It is 0 in year 1, $G$ in year 2 and $2G$ in year 3.
2. **Forgetting the base.** $A/G$ and $P/G$ carry only the part that rises. Add the base.
3. **Using $P/G$ for a percentage rise.** If the question says "rises by 5%", it is geometric. If it says "rises by ₦5,000", it is arithmetic.
4. **Losing the minus sign.** For a falling cost, $G$ is negative.
5. **Moving the payments to the wrong end of the year.** If a question doesn't say when, use the end of the year.

## Limits: real costs are not so neat
<!-- bite: ed4b2392-e77a-4b01-84f9-4666a740361b -->

1. **Repairs jump.** One year nothing spoils, and the next year the engine dies. A gradient only follows the general direction.
2. **Nothing falls forever.** A cost that falls by ₦10,000 a year would become negative one day. Stop before that.
3. **When there is no pattern,** forget the gradient and move each payment with $P/F$.

## Check your understanding
<!-- bite: b79ab06f-b0de-4848-8be2-ad006944a39f -->

Try each one before you open the answer.

1. <!-- q: mcq id="2bc7af44" -->
   Which of these is a geometric gradient?

   - [ ] ₦20,000, ₦20,000, ₦20,000
   - [ ] ₦20,000, ₦24,000, ₦28,000
   - [x] ₦20,000, ₦24,000, ₦28,800
   - [ ] ₦20,000, ₦35,000, ₦21,000

   <details><summary>Answer</summary>

   ₦20,000, ₦24,000, ₦28,800. It rises by 20% each time: 20,000 × 1.2 = 24,000, and 24,000 × 1.2 = 28,800. The second option rises by the same amount, ₦4,000, so it is arithmetic.

   </details>

2. <!-- q: mcq id="55d176da" -->
   An arithmetic gradient has a base of ₦40,000 and G = ₦8,000. What is the payment in year 3?

   - [ ] ₦48,000
   - [x] ₦56,000
   - [ ] ₦64,000
   - [ ] ₦24,000

   <details><summary>Answer</summary>

   ₦56,000. In year 3, G has been added twice: 40,000 + 2 × 8,000 = 56,000.

   </details>

3. <!-- q: mcq id="399ef902" -->
   A question says "a maintenance fee of ₦100,000 is paid every year for 5 years". It says nothing about when. When should you place each payment?

   - [ ] At the start of each year
   - [x] At the end of each year
   - [ ] In the middle of each year

   <details><summary>Answer</summary>

   At the end of each year. The factors assume it, unless the question says something else.

   </details>

4. <!-- q: open id="672e44e7" -->
   What is the difference between an arithmetic gradient and a geometric gradient? Give one example of each. (4 marks)

   <details><summary>Answer</summary>

   An **arithmetic gradient** changes by a constant *amount* every period. Example: repairs of ₦50,000, ₦60,000, ₦70,000, where G = ₦10,000.

   A **geometric gradient** changes by a constant *percentage* every period. Example: fuel of ₦100,000, ₦105,000, ₦110,250, where g = 5%.

   </details>

## Check your understanding: worked problems
<!-- bite: 20e93224-4aad-4528-bb01-119da8dd111b -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="c11bf5d6" answer="6000" accept="6,000|₦6,000|N6,000" -->
   A machine's service costs ₦28,000 in year 1 and ₦46,000 in year 4. It rises by the same amount each year. What is the gradient G, in naira?

   <details><summary>Answer</summary>

   From year 1 to year 4, G is added 3 times.

   - 46,000 − 28,000 = 18,000
   - 18,000 ÷ 3 = **₦6,000**

   </details>

2. <!-- q: exact id="2ef1eec4" answer="27019.8" sigfigs="4" tolerance="5" -->
   A pump's repairs cost ₦20,000 in year 1 and rise by ₦5,000 every year for 4 years. The rate is 8%, and (A/G, 8%, 4) = 1.4040. What equal yearly amount has the same value, in naira?

   <details><summary>Answer</summary>

   Equal yearly amount = base + G × (A/G)

   - 20,000 + 5,000 × 1.4040
   - 20,000 + 7,020
   - **₦27,020**

   </details>

3. <!-- q: exact id="5d439b36" answer="106214.24" sigfigs="4" tolerance="10" -->
   A cost is ₦30,000 in year 1 and rises by ₦2,000 every year for 4 years. The rate is 9%. From the table, (P/A, 9%, 4) = 3.2397 and (P/G, 9%, 4) = 4.5113. What is it worth today, in naira?

   <details><summary>Answer</summary>

   Amount today = base × (P/A) + G × (P/G)

   - 30,000 × 3.2397 = 97,191
   - 2,000 × 4.5113 = 9,022.60
   - 97,191 + 9,022.60 = **about ₦106,214**

   </details>

4. <!-- q: exact id="667c6f71" answer="155042.82" sigfigs="3" tolerance="20" -->
   Labour costs ₦60,000 in year 1 and rises by 8% every year for 3 years. The interest rate is 12%. What is it all worth today, in naira?

   <details><summary>Answer</summary>

   It rises by a percentage, so it is geometric: $P = A_1 \times \dfrac{1 - \left(\frac{1 + g}{1 + i}\right)^n}{i - g}$

   - (1.08 ÷ 1.12)³ = 0.964286³ = 0.89664
   - 1 − 0.89664 = 0.10336
   - 0.10336 ÷ (0.12 − 0.08) = 2.584
   - 60,000 × 2.584 = **about ₦155,040**

   </details>

5. <!-- q: exact id="72bb7367" answer="250000" accept="250,000|₦250,000|N250,000" -->
   Rent is ₦56,000 at the end of year 1 and rises by 12% every year for 5 years. The interest rate is also 12%. What is it all worth today, in naira?

   <details><summary>Answer</summary>

   The growth and the interest are equal, so $P = \dfrac{n \times A_1}{1 + i}$.

   - 5 × 56,000 = 280,000
   - 280,000 ÷ 1.12 = **₦250,000**

   </details>

## Before moving on
<!-- bite: 7f003454-c878-4b8a-b151-ee626967452a -->

You can split rising costs into a base and a gradient, turn them into one amount, and handle a percentage rise. If you can explain why the gradient is zero in year 1, move on.

**Next:** [[engineering-economics/08-nominal-and-effective-interest|Nominal and Effective Interest]]. So far interest came once a year. But your bank adds it every month! That lesson shows why "12% a year" can really mean more than 12%.

## Related
<!-- bite: 4b9a0257-ee1c-40d2-bab7-1ba2fc19e4d2 -->

- [[engineering-economics/15-depreciation-1|Depreciation 1]]: how a machine loses its value as it gets older.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 7c5fabe9-1814-4ec2-95af-935e4881648b -->

**Level:** Beginner.

**Covers:** arithmetic and geometric gradient series, the $A/G$ and $P/G$ factors, falling gradients, the case where growth equals interest, and factors from tables and spreadsheets, with five worked examples: a pump, generator bills twice, factory waste and a fuel bill.

**Source:** the author's own GEG 501 note, sections 4 and 14.5. The geometric gradient was added for the ECN 451 outline. The amounts are made-up numbers.
