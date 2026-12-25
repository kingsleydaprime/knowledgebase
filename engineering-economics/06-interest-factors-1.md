---
id: 4c0031d1-263f-44d4-bc8d-96bfb086fb3f
---

# Interest Factors 1: The Six Factors

**One multiplication can move thirty yearly payments to today.**

## Before you start
<!-- bite: f3ef2267-e8fc-48fc-9142-5c6b1065e6ef -->

You should have read [[engineering-economics/05-time-value-of-money-2|Time Value of Money 2]], because we use $F = P(1 + i)^n$ all through.

By the end of this lesson you can:

1. read a factor such as $(P/A, 10\%, 5)$;
2. choose the right one of the six factors for a problem;
3. work out loan payments and savings, and say what the answer means.

## What interest factors are
<!-- bite: 2cf8129b-f44c-456d-a886-ad7821785b66 -->

In [[engineering-economics/05-time-value-of-money-2|lesson 05]], a customer paid ₦1,000 a year for 5 years. We divided five times and added five answers, just to get ₦3,791. If it were 30 years, you would divide 30 times. Who has that strength?

But look at ₦3,791 again. It is 1,000 × 3.791. If the customer paid ₦2,000 a year, it would be 2,000 × 3.791. So keep the 3.791, and you never have to do that long work again. That number is an interest factor.

> **An interest factor is a number that converts an amount of money at one time, or a series of equal payments, into its equivalent value at another time, for a given interest rate and number of periods.**

In simple words: you multiply by it, and your money moves through time.

## Think of it like this
<!-- bite: 6bd98f84-cd75-4155-b4d5-be14bd767264 -->

You are changing dollars to naira. You don't ask how the rate was worked out. You ask, "What is the rate today?", then you multiply.

An interest factor is an exchange rate between two *times* instead of two currencies. Naira next year goes in, and naira today comes out.

**Where the picture stops working.** There is one dollar rate for everybody today. But a factor changes when the interest rate or the number of years changes. So you must always say both.

## Terms used in interest factors
<!-- bite: 8d499630-60e8-4b04-bf14-0b7a04fe996a -->

1. **Present value ($P$)**: This is one amount today, at time 0.
2. **Future value ($F$)**: This is one amount at the end of year $n$.
3. **Annuity**: This is a series of equal payments made at the end of equal periods, such as ₦1,000 at the end of every year.
4. **Annual amount ($A$)**: This is one payment of the annuity. The first one comes at the end of year 1, not today.
5. **Capital recovery**: This is getting back money you put in today, with interest, through equal yearly payments. Paying off a loan is the common example.
6. **Amortisation**: This is paying off a loan with equal payments. Each one covers the interest for that year and part of the principal.
7. **Sinking fund**: This is money you save in equal amounts, to reach a target at a later date.

## How to read a factor
<!-- bite: 06fac119-8158-410d-9da7-3f93893add6e -->

A factor is written like this:

$$(P/A,\ 10\%,\ 5)$$

- The first letter is what you **want**: $P$.
- The second letter is what you **have**: $A$.
- Then comes the interest rate, 10%.
- Last is the number of periods, 5.

Read it as "P given A, at 10%, for 5 years". To use it, multiply it by what you have:

$$P = A \times (P/A,\ 10\%,\ 5)$$

The stroke in $P/A$ helps you remember. It looks like $\frac{P}{A} \times A$, and that leaves $P$.

You get the number from a formula, or from the interest tables at the back of a textbook. Tables give 4 decimal places, so your answer can differ from a computer's by a few naira. That is fine.

## Single amounts: F/P and P/F
<!-- bite: a961e671-9917-4e97-b46a-85dd0ef3df57 -->

You already know these two from [[engineering-economics/05-time-value-of-money-2|lesson 05]]. Now they get names:

| You want | You have | Factor | Formula |
| --- | --- | --- | --- |
| $F$ | $P$ | $(F/P, i, n)$ | $(1 + i)^n$ |
| $P$ | $F$ | $(P/F, i, n)$ | $\dfrac{1}{(1 + i)^n}$ |

The first is called the **compound amount factor**. The second is the **present worth factor**.

At 10% for 3 years, $F/P$ = 1.1³ = 1.331. So ₦100,000 becomes 100,000 × 1.331 = ₦133,100.

One undoes the other. That is why $P/F$ is 1 divided by $F/P$.

## Worked example 1: one amount, using P/F
<!-- bite: 7fe3a3c5-50a0-4a73-b8b1-ad1595e73725 -->

**The question.** A company must pay ₦500,000 in 3 years. The rate is 10% a year. How much should it put in the bank today?

It has $F$ and wants $P$, so the factor is $P/F$.

**The formula.** $P = F \times (P/F, i, n)$, where $(P/F, i, n) = \dfrac{1}{(1 + i)^n}$

**What we know:** $F$ = ₦500,000, $i$ = 0.10, $n$ = 3. **What we want:** $P$ = ?

$$\begin{aligned}
(P/F, 10\%, 3) &= \frac{1}{1.1^3} &&\text{put the values in} \\
(P/F, 10\%, 3) &= \frac{1}{1.331} &&1.1 \times 1.1 \times 1.1 \\
(P/F, 10\%, 3) &= 0.7513 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
P &= 500{,}000 \times 0.7513 &&\text{put the values in} \\
P &= \mathbf{375{,}650} &&\text{multiply}
\end{aligned}$$

**What it means:** ₦375,650 saved today at 10% grows to about ₦500,000 in 3 years.

![The company's side: 375,650 naira goes down into the bank at 0, and 500,000 comes up at the end of year 3.](images/ecn451-factor-pf.svg)

## Equal payments: where P/A comes from
<!-- bite: e5af3e35-e315-410a-80ae-eefaac682a0c -->

Now the payments repeat. What is ₦1 at the end of each year for 5 years worth today, at 10%? Move each ₦1 back, then add:

$$\frac{1}{1.1} + \frac{1}{1.1^2} + \frac{1}{1.1^3} + \frac{1}{1.1^4} + \frac{1}{1.1^5}$$

$$0.9091 + 0.8264 + 0.7513 + 0.6830 + 0.6209 = 3.7907$$

That is the 3.791 from before. Somebody clever found a formula that gives the same sum in one go:

$$(P/A, i, n) = \frac{(1 + i)^n - 1}{i(1 + i)^n}$$

Test it. 1.1⁵ = 1.61051, so the top is 0.61051. The bottom is 0.10 × 1.61051 = 0.161051. And 0.61051 ÷ 0.161051 = 3.7908. It matches! The tiny difference comes from rounding.

This is the **present worth factor of an annuity**.

## Worked example 2: what are yearly savings worth? Using P/A
<!-- bite: 0f7b96ca-e8b6-45b3-a7ce-23dd17c89515 -->

**The question.** A better pump will save a farm ₦200,000 at the end of each year for 4 years. The rate is 10%. What are those savings worth today?

The farm has $A$ and wants $P$, so the factor is $P/A$.

**The formula.** $P = A \times (P/A, i, n)$, where $(P/A, i, n) = \dfrac{(1 + i)^n - 1}{i(1 + i)^n}$

**What we know:** $A$ = ₦200,000, $i$ = 0.10, $n$ = 4. **What we want:** $P$ = ?

$$\begin{aligned}
(P/A, 10\%, 4) &= \frac{1.1^4 - 1}{0.10 \times 1.1^4} &&\text{put the values in} \\
(P/A, 10\%, 4) &= \frac{1.4641 - 1}{0.10 \times 1.4641} &&\text{work out the power} \\
(P/A, 10\%, 4) &= \frac{0.4641}{0.14641} &&\text{do the top, then the bottom} \\
(P/A, 10\%, 4) &= 3.1699 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
P &= 200{,}000 \times 3.1699 &&\text{put the values in} \\
P &= \mathbf{633{,}980} &&\text{multiply}
\end{aligned}$$

**What it means:** the farm can pay up to about ₦633,980 for the pump today, and not lose.

![Four savings of 200,000 naira. In today's money at 10 percent they are worth 181,818, 165,289, 150,263 and 136,603 naira.](images/ecn451-factor-pa.svg)

The picture adds up to ₦633,973, because the computer kept every decimal place.

## Worked example 3: paying off a loan, using A/P
<!-- bite: 7427ac29-5ad2-4696-ab90-1688f68fc0f4 -->

**The question.** You borrow ₦331,000 at 10%, and pay it back with 3 equal payments, one at the end of each year. How much is each payment?

You have $P$ and want $A$, so the factor is $A/P$, the **capital recovery factor**. It is $P/A$ turned upside down.

**The formula.** $A = P \times (A/P, i, n)$, where $(A/P, i, n) = \dfrac{i(1 + i)^n}{(1 + i)^n - 1}$

**What we know:** $P$ = ₦331,000, $i$ = 0.10, $n$ = 3. **What we want:** $A$ = ?

$$\begin{aligned}
A &= 331{,}000 \times \frac{0.10 \times 1.1^3}{1.1^3 - 1} &&\text{put the values in} \\
A &= 331{,}000 \times \frac{0.10 \times 1.331}{1.331 - 1} &&\text{work out the power} \\
A &= 331{,}000 \times \frac{0.1331}{0.331} &&\text{do the top, then the bottom} \\
A &= 1{,}000{,}000 \times 0.1331 &&\text{divide 331,000 by 0.331} \\
A &= \mathbf{133{,}100} &&\text{multiply}
\end{aligned}$$

You pay **₦133,100** at the end of each year.

## Seeing the loan go down
<!-- bite: 5666f824-4590-49f4-ba7e-6f3a61e11a98 -->

Does ₦133,100 really finish the loan? Follow the money. Each payment covers the interest first, and what remains reduces the loan:

| Year | You owe | Interest (10%) | Payment | Goes to the loan | Left |
| --- | --- | --- | --- | --- | --- |
| 1 | 331,000 | 33,100 | 133,100 | 100,000 | 231,000 |
| 2 | 231,000 | 23,100 | 133,100 | 110,000 | 121,000 |
| 3 | 121,000 | 12,100 | 133,100 | 121,000 | **0** |

It ends at exactly zero! This table is called an **amortisation schedule**.

![Three equal payments of 133,100 naira. The interest part falls from 33,100 to 23,100 to 12,100, so the part that pays the loan rises from 100,000 to 110,000 to 121,000.](images/ecn451-amortisation.svg)

In [[engineering-economics/04-time-value-of-money-1|lesson 04]] the payments got smaller each year. Here they stay equal, and only the mixture inside them changes.

## Worked example 4: saving every year, using F/A
<!-- bite: 119ab999-bb2a-4243-8279-c70c6486f24a -->

**The question.** You save ₦100,000 at the end of each year for 4 years, at 10%. How much do you have at the end of year 4?

You have $A$ and want $F$, so the factor is $F/A$, the **future worth factor of an annuity**.

**The formula.** $F = A \times (F/A, i, n)$, where $(F/A, i, n) = \dfrac{(1 + i)^n - 1}{i}$

**What we know:** $A$ = ₦100,000, $i$ = 0.10, $n$ = 4. **What we want:** $F$ = ?

$$\begin{aligned}
(F/A, 10\%, 4) &= \frac{1.1^4 - 1}{0.10} &&\text{put the values in} \\
(F/A, 10\%, 4) &= \frac{1.4641 - 1}{0.10} &&\text{work out the power} \\
(F/A, 10\%, 4) &= \frac{0.4641}{0.10} &&\text{subtract} \\
(F/A, 10\%, 4) &= 4.641 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
F &= 100{,}000 \times 4.641 &&\text{put the values in} \\
F &= \mathbf{464{,}100} &&\text{multiply}
\end{aligned}$$

**What it means:** you put in ₦400,000, and interest added ₦64,100.

![Four deposits of 100,000 naira at the end of year 4. The first has grown to 133,100, the second to 121,000, the third to 110,000 and the last is still 100,000.](images/ecn451-factor-fa.svg)

The last deposit earns nothing, because you put it in on the day you count the money.

## Worked example 5: saving for a target, using A/F
<!-- bite: aad21389-333c-464f-8327-0bd03c2c2cbf -->

**The question.** A factory needs ₦1,000,000 in 5 years to replace a machine. The rate is 10%. How much must it save at the end of each year?

It has the target $F$ and wants $A$, so the factor is $A/F$, the **sinking fund factor**. It is $F/A$ turned upside down.

**The formula.** $A = F \times (A/F, i, n)$, where $(A/F, i, n) = \dfrac{i}{(1 + i)^n - 1}$

**What we know:** $F$ = ₦1,000,000, $i$ = 0.10, $n$ = 5. **What we want:** $A$ = ?

$$\begin{aligned}
(A/F, 10\%, 5) &= \frac{0.10}{1.1^5 - 1} &&\text{put the values in} \\
(A/F, 10\%, 5) &= \frac{0.10}{1.61051 - 1} &&\text{work out the power} \\
(A/F, 10\%, 5) &= \frac{0.10}{0.61051} &&\text{subtract} \\
(A/F, 10\%, 5) &= 0.1638 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
A &= 1{,}000{,}000 \times 0.1638 &&\text{put the values in} \\
A &= \mathbf{163{,}800} &&\text{multiply}
\end{aligned}$$

**What it means:** saving ₦163,800 a year gives about ₦1,000,000 at the end of year 5. That is only ₦819,000 from the factory's pocket. Interest brings the rest.

![The factory's side: 163,800 naira goes down at the end of each of years 1 to 5, and 1,000,000 comes up at the end of year 5.](images/ecn451-factor-af.svg)

## The six factors together
<!-- bite: 1eb6aae1-87c1-48da-8adf-dc4f338e37d0 -->

| Factor | Name | Formula | Use it for |
| --- | --- | --- | --- |
| $F/P$ | Compound amount | $(1+i)^n$ | What one amount grows to |
| $P/F$ | Present worth | $\dfrac{1}{(1+i)^n}$ | What one future amount is worth today |
| $P/A$ | Present worth of annuity | $\dfrac{(1+i)^n - 1}{i(1+i)^n}$ | What equal payments are worth today |
| $A/P$ | Capital recovery | $\dfrac{i(1+i)^n}{(1+i)^n - 1}$ | Paying off a loan |
| $F/A$ | Future worth of annuity | $\dfrac{(1+i)^n - 1}{i}$ | What equal savings grow to |
| $A/F$ | Sinking fund | $\dfrac{i}{(1+i)^n - 1}$ | Saving for a target |

You don't have to memorise six. They come in three pairs, and each pair is one factor and its upside-down: $F/P$ and $P/F$, $P/A$ and $A/P$, $F/A$ and $A/F$.

There is also a quick check, because $A/P = A/F + i$. At 10% for 5 years, $A/F$ = 0.1638, so $A/P$ = 0.1638 + 0.10 = 0.2638.

## Which factor do I use?
<!-- bite: 1cb9edd3-5333-4b40-affc-a844db38e94e -->

Ask two questions: "What do I have?" and "What do I want?" Then follow the arrow from one to the other:

![Three boxes: P is one amount today, F is one amount later, A is equal yearly payments. Arrows show the factors: P to F is F/P, F to P is P/F, A to P is P/A, P to A is A/P, A to F is F/A and F to A is A/F.](images/ecn451-factor-map.svg)

You have a loan today ($P$) and want the yearly payment ($A$)? Follow the arrow from P to A. It says $A/P$.

## What if you pay at the start of the year?
<!-- bite: 2e668161-90d9-4a62-816b-b761fd66a8c7 -->

These factors believe every payment comes at the **end** of a year. But rent is paid at the start. What do we do?

Say you save ₦50,000 at the *start* of each year for 4 years, at 10%. Every deposit stays in the bank one year longer than the factor thinks. So use the factor as normal, then give one extra year of interest:

- As if at the end: 50,000 × 4.641 = ₦232,050
- One more year: 232,050 × 1.10 = **₦255,255**

![Deposits of 50,000 naira go down at 0, 1, 2 and 3, and 255,255 naira comes up at the end of year 4.](images/ecn451-start-deposits.svg)

## Common pitfalls
<!-- bite: 64855d30-5378-4f85-8b97-c047c3c84924 -->

1. **Turning the factor round.** The first letter is what you want. If a loan payment comes out bigger than the loan, you used $P/A$ instead of $A/P$.
2. **Using $P/F$ for equal payments.** $P/F$ moves one amount. For the same payment every year, use $P/A$.
3. **Mixing up $A/P$ and $A/F$.** If the money is in your hand *today*, use $A/P$. If the money is a *target* for later, use $A/F$.
4. **Forgetting when the first payment comes.** It is at the end of year 1. For the start of the year, multiply by $(1 + i)$ as well.
5. **Stopping at the number.** Say what it means. In exams, that sentence can carry marks.

## Limits: what the factors assume
<!-- bite: a3e2d92b-7856-4413-ac12-e7ac92608b2b -->

1. **Every payment is equal.** If they rise each year, like repairs on an old machine, these six are not enough.
2. **The rate stays the same** from the first year to the last.
3. **The rate and the payments use the same period.** Yearly payments need a yearly rate. If you pay every month, you need a monthly rate.

## Check your understanding
<!-- bite: 1094ed77-59d2-4015-8a8b-a14e813237db -->

Try each one before you open the answer.

1. <!-- q: mcq id="4cf9ef9d" -->
   A company must replace a building in 15 years. It wants to save an equal amount at the end of each year to pay for it. Which factor gives the yearly amount?

   - [ ] P/A
   - [ ] A/P
   - [x] A/F
   - [ ] F/P

   <details><summary>Answer</summary>

   A/F, the sinking fund factor. It has a future target (F) and wants the yearly amount (A).

   </details>

2. <!-- q: mcq id="6a84ce0d" -->
   You buy a car on loan today and will pay it off in equal yearly payments. Which factor gives the yearly payment?

   - [ ] P/A
   - [x] A/P
   - [ ] A/F
   - [ ] P/F

   <details><summary>Answer</summary>

   A/P, the capital recovery factor. You have an amount today (P) and want the yearly payment (A).

   </details>

3. <!-- q: mcq id="e3a0bd3b" -->
   What does (F/A, 12%, 8) mean?

   - [x] Find F, given A, at 12% for 8 periods
   - [ ] Find A, given F, at 12% for 8 periods
   - [ ] Divide F by A, then take 12% of it, 8 times
   - [ ] Find F, given A, at 8% for 12 periods

   <details><summary>Answer</summary>

   Find F, given A, at 12% for 8 periods. The first letter is what you want, and the second is what you have.

   </details>

4. <!-- q: gap id="e4740875" answers="P/A;F/A;F/P" -->
   Fill in the gaps. A/P is ___ turned upside down. A/F is ___ turned upside down. P/F is ___ turned upside down.

   <details><summary>Answer</summary>

   P/A; F/A; F/P.

   </details>

5. <!-- q: open id="5375426b" -->
   What is the difference between capital recovery and a sinking fund? Give the factor for each, and one use. (6 marks)

   <details><summary>Answer</summary>

   **Capital recovery** gets back an amount spent or lent *today*, with interest, through equal yearly payments. The factor is $A/P = \dfrac{i(1+i)^n}{(1+i)^n - 1}$. Use: paying off a loan.

   **A sinking fund** builds up to an amount needed *in the future*, through equal yearly savings. The factor is $A/F = \dfrac{i}{(1+i)^n - 1}$. Use: saving to replace a machine.

   </details>

## Check your understanding: worked problems
<!-- bite: 96becd15-74f9-4427-85d8-21e61bf8f5cf -->

Take a pen, a paper and a calculator. Answers from tables are accepted.

1. <!-- q: exact id="47e4878d" answer="190655.42" sigfigs="4" tolerance="30" -->
   You must pay ₦300,000 in 4 years. The rate is 12% a year. What is that worth today, in naira?

   <details><summary>Answer</summary>

   You have F and want P, so use $P/F$.

   - $P/F$ = 1 ÷ 1.12⁴ = 1 ÷ 1.5735 = 0.6355
   - P = 300,000 × 0.6355 = **about ₦190,650**

   </details>

2. <!-- q: exact id="6a8df6ba" answer="336443.89" sigfigs="4" tolerance="30" -->
   A machine will save a company ₦75,000 at the end of each year for 6 years. The rate is 9%. What are the savings worth today, in naira?

   <details><summary>Answer</summary>

   You have A and want P, so use $P/A$.

   - 1.09⁶ = 1.6771
   - $P/A$ = (1.6771 − 1) ÷ (0.09 × 1.6771) = 0.6771 ÷ 0.15094 = 4.4859
   - P = 75,000 × 4.4859 = **about ₦336,443**

   </details>

3. <!-- q: exact id="2bc31109" answer="554819.46" sigfigs="4" tolerance="60" -->
   A firm borrows ₦2,000,000 at 12% a year. It will pay it back with 5 equal payments at the end of each year. How much is each payment, in naira?

   <details><summary>Answer</summary>

   You have P and want A, so use $A/P$.

   - 1.12⁵ = 1.7623
   - $A/P$ = (0.12 × 1.7623) ÷ (1.7623 − 1) = 0.21148 ÷ 0.7623 = 0.2774
   - A = 2,000,000 × 0.2774 = **about ₦554,800**

   </details>

4. <!-- q: exact id="75bea45a" answer="366796.45" sigfigs="4" tolerance="30" -->
   You save ₦50,000 at the end of every year for 6 years, at 8% a year. How much do you have at the end of year 6, in naira?

   <details><summary>Answer</summary>

   You have A and want F, so use $F/A$.

   - 1.08⁶ = 1.58687
   - $F/A$ = (1.58687 − 1) ÷ 0.08 = 7.3359
   - F = 50,000 × 7.3359 = **about ₦366,795**

   </details>

5. <!-- q: exact id="73228254" answer="106335.83" sigfigs="4" tolerance="20" -->
   A firm needs ₦800,000 at the end of year 6. The rate is 9% a year. How much must it save at the end of every year, in naira?

   <details><summary>Answer</summary>

   You have F and want A, so use $A/F$.

   - 1.09⁶ = 1.6771
   - $A/F$ = 0.09 ÷ (1.6771 − 1) = 0.09 ÷ 0.6771 = 0.1329
   - A = 800,000 × 0.1329 = **about ₦106,320**

   </details>

6. <!-- q: exact id="f4cae847" answer="0.1638" sigfigs="3" -->
   At 10% for 5 years, the capital recovery factor A/P is 0.2638. What is the sinking fund factor A/F?

   <details><summary>Answer</summary>

   $A/P = A/F + i$, so $A/F = A/P - i$.

   - 0.2638 − 0.10 = **0.1638**

   </details>

## Before moving on
<!-- bite: 92610006-20c4-43bb-8768-8a1c92e0d1a4 -->

You can read a factor, choose the right one, and say what your answer means. If you can draw the map of P, F and A with its six arrows without looking, move on.

**Next:** [[engineering-economics/07-interest-factors-2|Interest Factors 2]]. These factors want the same payment every year. But an old generator needs more repairs each year than the last. That lesson handles payments that keep rising.

## Related
<!-- bite: 20f87f53-8a22-474e-8169-4c85e378fc54 -->

- [[engineering-economics/08-nominal-and-effective-interest|Nominal and Effective Interest]]: for when you pay every month.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: bdf425b6-78d8-4469-b47c-c59d4e91ad9e -->

**Level:** Beginner.

**Covers:** how to read factors, the six factors and their formulas, the three pairs, the amortisation schedule and payments at the start of the year, with five worked examples: a future bill, a pump that saves money, a loan, yearly savings and a sinking fund.

**Source:** the author's own GEG 501 note, section 4. The loan in worked example 3 is made up, so that its schedule ends at exactly zero.
