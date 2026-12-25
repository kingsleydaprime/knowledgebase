---
id: be7b5f8b-407a-448d-be09-8bac63c6d89d
---

# Comparing Alternatives 3: Internal and External Rate of Return

**Every project has a percentage hidden inside it, and you can dig it out.**

## Before you start
<!-- bite: 10dcce36-6e37-41de-ae2b-abe6d3c9bc76 -->

You should have read [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], because we use its present worth, its oven and its second shop again. The factor $F/A$ comes from [[engineering-economics/06-interest-factors-1|Interest Factors 1]].

By the end of this lesson you can:

1. find the percentage a project earns, by trying rates;
2. get closer to the answer with a straight line;
3. choose between two projects of different sizes without being fooled by the percentage;
4. find the external rate of return, and say how it differs from the internal one.

## What the rate of return is
<!-- bite: 4b5c5649-3a46-4e7d-8e48-0b63d33eadae -->

The baker's oven earns more than 12%. We know that, because its present worth at 12% is more than 0. But if a friend asks her, "So what does the oven earn?", she can't answer "more than 12%" forever. Is it 13% or 30%?

What she needs is one number: the percentage the oven earns in a year. That is its **rate of return**. There are two ways to work it out, and each has a name:

1. The **internal** rate of return uses only the project's own money. Internal means "inside".
2. The **external** rate of return also asks what you do with the money after the project pays you. External means "outside".

We start with the internal one, because it is the one people use most.

## Think of it like this
<!-- bite: 8411d459-be37-4352-b91d-9bdcb78a158e -->

A bus travels 130 km from Lagos to Ibadan in 2 hours. Nobody told you its speed. But the speed is hidden in those two numbers, and you can dig it out: 130 ÷ 2 = 65 km an hour.

In [[engineering-economics/11-comparing-alternatives-1|lesson 11]] and [[engineering-economics/12-comparing-alternatives-2|lesson 12]] somebody gave us the rate, and we found the worth. Now we turn it round. We have the money, and we look for the rate hidden inside it.

**Where the picture stops working.** The speed came from one division. For a project that pays you over many years, no single division gives the rate. We have to try a rate, look at the answer, and try again.

## Terms used in rates of return
<!-- bite: 10f74ee1-f643-4760-8b80-2b50e438d5b5 -->

1. **MARR**: This is the minimum attractive rate of return, from [[engineering-economics/11-comparing-alternatives-1|lesson 11]]. It is the lowest rate you will accept.
2. **Internal rate of return (IRR)**: This is the rate that makes the present worth of a project equal to 0.
3. **Interpolation**: This is estimating a value that lies between two values you know.
4. **Incremental IRR**: This is the IRR of the *extra* money you spend when you choose the bigger project.
5. **Reinvest**: This is putting the money a project pays you into something else, so that it earns again.
6. **External rate of return (ERR)**: This is the rate a project earns when its money is reinvested at a rate you choose.

## Why PW = 0 gives the project's own rate
<!-- bite: 4af074c9-f817-45f8-834d-4314679705f7 -->

Find the present worth of the oven again and again, each time with a higher rate. It keeps falling, because a higher rate makes later money worth less today:

![Present worth of the oven against the interest rate. It is 1,300,000 naira at 0 percent, 193,571 at 12 percent, 0 at about 14.9 percent, and below 0 after that.](images/ecn451-oven-rate-curve.svg)

At 12% something is left over, so the oven earns more than 12%. Where the line crosses 0, nothing is left over and nothing is missing. That rate is exactly what the oven earns.

> **The internal rate of return (IRR) is the interest rate that makes the present worth of all the cash flows of a project equal to zero.**

**Cash flows** are the money going out and coming in.

## The IRR decision rule
<!-- bite: aea6782a-69b9-4d72-a74c-3c3d290b21da -->

Compare the IRR with the lowest rate you will accept:

1. **IRR is more than the MARR:** accept.
2. **IRR is less than the MARR:** reject.
3. **IRR is exactly the MARR:** it only just passes.

Look at the picture of the oven again. Everywhere to the left of the crossing point, the present worth is above 0. So if the MARR is to the left of the IRR, the present worth at the MARR is above 0 too.

That is why IRR and present worth give the same yes or no for one ordinary project: money out first, then money in.

## Worked example 1: a year of palm oil
<!-- bite: 356e3935-7903-4b63-a2ca-08aa9f142e81 -->

**The question.** A trader buys palm oil for ₦200,000 when it is cheap. A year later they sell all of it for ₦250,000. What is the IRR?

**The formula.** For one year, $PW = -C_0 + \dfrac{CF_1}{1 + i}$, and at the IRR, $PW = 0$.

**What we know:** $C_0$ = ₦200,000 and $CF_1$ = ₦250,000. **What we want:** $i$ = ?

$$\begin{aligned}
-C_0 + \frac{CF_1}{1 + i} &= 0 &&\text{make } PW \text{ zero} \\
\frac{CF_1}{1 + i} &= C_0 &&\text{add } C_0 \text{ to both sides} \\
CF_1 &= C_0\,(1 + i) &&\text{multiply both sides by } (1 + i) \\
1 + i &= \frac{CF_1}{C_0} &&\text{divide both sides by } C_0 \\
1 + i &= \frac{250{,}000}{200{,}000} &&\text{put the values in} \\
1 + i &= 1.25 &&\text{divide} \\
i &= \mathbf{0.25} &&\text{take away 1}
\end{aligned}$$

The IRR is **25%**. The trader got the ₦200,000 back, plus ₦50,000, which is 25% of it.

![The trader paid 200,000 naira and got back 250,000: the 200,000 and another 50,000, which is 25 percent of what was paid.](images/ecn451-palm-oil.svg)

## What the percentage is earned on
<!-- bite: cd725dcb-9f6b-4c92-91b0-f0fbb67d1b1d -->

A pepper grinder costs ₦220,000. It gives you ₦144,000 at the end of each of 2 years. Its IRR is 20%. But 20% of what?

Follow the money that is still inside the grinder:

![Money still inside the grinder: 220,000 naira at the start, 264,000 after a year of 20 percent, 120,000 after the first 144,000 is paid out, 144,000 after another year, and 0 after the second 144,000.](images/ecn451-grinder.svg)

1. **Year 1:** ₦220,000 earns ₦44,000. You take out ₦144,000, so ₦120,000 is left.
2. **Year 2:** ₦120,000 earns ₦24,000. You take out ₦144,000, and nothing is left.

So the IRR is earned on **the money still inside the project**, not on the full ₦220,000 every year.

## How to find the IRR: try, then draw a line
<!-- bite: 21f0f5b4-c52e-4319-a143-8352666e0f0d -->

With many years, we can't solve for $i$ in a few steps. So we try rates:

1. Pick a rate and find the PW.
2. **PW is more than 0?** Your rate is too low. Go higher.
3. **PW is less than 0?** Your rate is too high. Go lower.
4. Stop when you have two rates close together, one with a PW above 0 and one below 0. The IRR is between them.

Now join the two points with a straight line, and see where the line crosses 0:

$$IRR \approx i_1 + (i_2 - i_1) \times \frac{PW_1}{PW_1 - PW_2}$$

$i_1$ is the lower rate and $PW_1$ is its present worth. $i_2$ is the higher rate and $PW_2$ is its present worth. The sign $\approx$ means "is about".

> **Linear interpolation is estimating a value between two known points by joining them with a straight line.**

**Linear** means "in a straight line".

## Worked example 2: what the oven really earns
<!-- bite: 3ceb44f1-e6d0-4efd-92d8-d17a5a190cf1 -->

**The question.** An oven costs ₦2,500,000. It gives a net benefit of ₦700,000 a year for 5 years, and has a salvage value of ₦300,000. The MARR is 12%. What is its IRR?

**The formula.** $PW = -C_0 + A\,(P/A, i, n) + S\,(P/F, i, n)$, and we want $PW$ = 0.

**What we know:** $C_0$ = ₦2,500,000, $A$ = ₦700,000, $S$ = ₦300,000, $n$ = 5. **What we want:** $IRR$ = ?

At 12% the PW was ₦193,580. That is above 0, so go higher.

**Try 14%.** $(P/A, 14\%, 5)$ = 3.4331 and $(P/F, 14\%, 5)$ = 0.5194.

$$\begin{aligned}
PW &= -2{,}500{,}000 + 700{,}000 \times 3.4331 + 300{,}000 \times 0.5194 &&\text{put the values in} \\
PW &= -2{,}500{,}000 + 2{,}403{,}170 + 155{,}820 &&\text{multiply} \\
PW &= +58{,}990 &&\text{above 0, so go higher}
\end{aligned}$$

**Try 15%.** $(P/A, 15\%, 5)$ = 3.3522 and $(P/F, 15\%, 5)$ = 0.4972.

$$\begin{aligned}
PW &= -2{,}500{,}000 + 700{,}000 \times 3.3522 + 300{,}000 \times 0.4972 &&\text{put the values in} \\
PW &= -2{,}500{,}000 + 2{,}346{,}540 + 149{,}160 &&\text{multiply} \\
PW &= -4{,}300 &&\text{below 0, so stop}
\end{aligned}$$

**Draw the line.** $i_1$ = 14, $PW_1$ = 58,990, $i_2$ = 15, $PW_2$ = −4,300.

$$\begin{aligned}
IRR &\approx i_1 + (i_2 - i_1) \times \frac{PW_1}{PW_1 - PW_2} &&\text{the formula} \\
IRR &\approx 14 + (15 - 14) \times \frac{58{,}990}{58{,}990 - (-4{,}300)} &&\text{put the values in} \\
IRR &\approx 14 + 1 \times \frac{58{,}990}{63{,}290} &&\text{minus a minus is plus} \\
IRR &\approx 14 + 0.93 &&\text{divide} \\
IRR &\approx \mathbf{14.93\%} &&\text{add}
\end{aligned}$$

The oven earns about **14.93% a year**. That is more than 12%, so **buy it**. And now she can answer her friend.

![A straight line joins plus 58,990 naira at 14 percent and minus 4,300 naira at 15 percent. It crosses 0 at 14.93 percent.](images/ecn451-oven-line.svg)

## Worked example 3: the second shop, with uneven money
<!-- bite: 2e187219-a349-4273-9ce6-c4e81f5be249 -->

**The question.** A second shop costs ₦1,500,000 to open. It brings in ₦400,000, ₦600,000, ₦900,000 and ₦300,000 at the ends of years 1 to 4. The MARR is 10%. What is its IRR?

**The formula.** $PW = -C_0 + \dfrac{CF_1}{1 + i} + \dfrac{CF_2}{(1 + i)^2} + \dfrac{CF_3}{(1 + i)^3} + \dfrac{CF_4}{(1 + i)^4}$, and we want $PW$ = 0.

**What we know:** $C_0$ = ₦1,500,000 and the four yearly amounts. **What we want:** $IRR$ = ?

After a few tries, these two rates are the ones we need. Bring each year back to today, once at 17% and once at 18%:

| Year | Money in | Worth today at 17% | Worth today at 18% |
| --- | --- | --- | --- |
| 1 | ₦400,000 | ₦341,880 | ₦338,983 |
| 2 | ₦600,000 | ₦438,308 | ₦430,911 |
| 3 | ₦900,000 | ₦561,934 | ₦547,768 |
| 4 | ₦300,000 | ₦160,095 | ₦154,737 |
| | **Total** | **₦1,502,217** | **₦1,472,399** |
| | **Minus ₦1,500,000** | **+₦2,217** | **−₦27,601** |

One is above 0 and the other is below 0, so draw the line:

$$\begin{aligned}
IRR &\approx i_1 + (i_2 - i_1) \times \frac{PW_1}{PW_1 - PW_2} &&\text{the formula} \\
IRR &\approx 17 + (18 - 17) \times \frac{2{,}217}{2{,}217 - (-27{,}601)} &&\text{put the values in} \\
IRR &\approx 17 + 1 \times \frac{2{,}217}{29{,}818} &&\text{minus a minus is plus} \\
IRR &\approx 17 + 0.07 &&\text{divide} \\
IRR &\approx \mathbf{17.07\%} &&\text{add}
\end{aligned}$$

The shop earns about **17.07% a year**. That is more than 10%, so **open it**.

**Keep the two rates close.** If you jump from 10% to 20%, the straight line gives 17.40%. The real line is a curve, and a long straight line cuts across it:

![Present worth of the second shop from 10 to 20 percent. The curve crosses 0 at 17.07 percent. The straight line from 10 to 20 percent crosses at 17.40 percent.](images/ecn451-shop-line.svg)

## IRR can pick the wrong project
<!-- bite: d987aa28-1f12-46d1-8a50-d52fbe76cb99 -->

Would you rather earn 50% on ₦100, or 20% on ₦1,000,000? The first is a better percentage, but it's only ₦50. The second is ₦200,000!

A percentage hides the size. So when you can take only one project, **don't just pick the highest IRR**. Look at the extra money instead:

1. Start with the cheaper project. Check that its IRR passes the MARR.
2. Subtract its cash flows from those of the bigger project. What is left is the extra money.
3. Find the IRR of the extra money.
4. If it is more than the MARR, take the bigger project. If it is less, stay with the cheaper one.

> **The incremental rate of return is the IRR of the difference between the cash flows of two alternatives.**

An **increment** is an extra amount added on. This method always chooses the same project as present worth.

## Worked example 4: the small stall or the big stall
<!-- bite: af38d8b5-e4df-4b45-80e6-180bc8ab8cfe -->

**The question.** For a one-year fair, you can rent a small stall for ₦100,000 and get back ₦130,000 at the end of the year. Or you can rent a big one for ₦200,000 and get back ₦250,000. You can take only one, and the MARR is 10%. Which one?

**The formula.** For one year, $1 + i = \dfrac{CF_1}{C_0}$, from worked example 1.

**What we know:** both costs and both amounts. **What we want:** the IRR of each stall, and of the extra money = ?

**Small stall:** $1 + i$ = 130,000 ÷ 100,000 = 1.30, so its IRR is **30%**.

**Big stall:** $1 + i$ = 250,000 ÷ 200,000 = 1.25, so its IRR is **25%**.

The small stall has the higher percentage. Don't choose yet!

**The extra money:**

$$\begin{aligned}
\text{extra cost} &= 200{,}000 - 100{,}000 = 100{,}000 &&\text{big minus small} \\
\text{extra money back} &= 250{,}000 - 130{,}000 = 120{,}000 &&\text{big minus small} \\
1 + i &= \frac{120{,}000}{100{,}000} &&\text{put the values in} \\
1 + i &= 1.20 &&\text{divide} \\
i &= \mathbf{0.20} &&\text{take away 1}
\end{aligned}$$

The extra ₦100,000 earns 20%, which is more than 10%. So **take the big stall**.

Present worth agrees. The small stall gives 130,000 ÷ 1.1 − 100,000 = ₦18,182, and the big one gives 250,000 ÷ 1.1 − 200,000 = ₦27,273.

![Present worth at 10 percent: the small stall with an IRR of 30 percent is worth 18,182 naira, and the big stall with an IRR of 25 percent is worth 27,273 naira.](images/ecn451-stalls.svg)

## When IRR gives two answers
<!-- bite: 500914f2-3f85-4fd0-9987-732e3776b7cd -->

A quarry costs ₦10,000,000 to open. It brings in ₦23,000,000 after 1 year. After 2 years you pay ₦13,200,000 to fill the hole. What is its IRR?

![Present worth of the quarry against the interest rate. It is 0 at 10 percent, just above 0 between them, and 0 again at 20 percent.](images/ecn451-quarry.svg)

The present worth is 0 at 10%, and 0 again at 20%. Which one is right? You can't say.

Count the changes of direction. Out, in, out: that is **two** changes of sign, so there can be two IRRs. The oven's money changes only once, so it has one IRR.

When this happens, use present worth, or the external rate of return, which gives only one answer.

## What the external rate of return is
<!-- bite: 8a389d0e-a239-4a47-a8e9-3338ece0a5b1 -->

The oven pays the baker ₦700,000 at the end of year 1. What does she do with it? It can't sit under her pillow. She puts it somewhere, and it earns again.

But the oven earns 14.93%. Can she find another place that pays 14.93%? Perhaps she can only get 12%. The IRR never asks. The external rate of return does.

> **The external rate of return (ERR) is the interest rate at which the money put into a project would grow to equal the money it pays out, when that money is reinvested at a given outside rate until the end of the project.**

**Reinvested** means put to work again. The **outside rate** is what your money can earn somewhere else. It is also called the **external reinvestment rate**, and most people use the MARR for it.

## The ERR formula
<!-- bite: e7b8a00f-2f98-4614-b404-6cc5bd556b30 -->

1. Carry every amount the project pays you to the end, at the outside rate. Add them up and call the total $F$.
2. Ask: what rate makes the first cost $C_0$ grow to $F$ in $n$ years?

$$\begin{aligned}
C_0\,(1 + ERR)^n &= F &&\text{the cost grows to } F \\
(1 + ERR)^n &= \frac{F}{C_0} &&\text{divide both sides by } C_0 \\
1 + ERR &= \sqrt[n]{\frac{F}{C_0}} &&\text{take the } n\text{th root}
\end{aligned}$$

The **$n$th root** undoes a power. The 5th root of 32 is 2, because 2 × 2 × 2 × 2 × 2 = 32. On a calculator, use the $\sqrt[x]{\ }$ key.

If you pay more costs later, bring them back to today at the outside rate and add them to $C_0$.

The rule is the same: **accept if the ERR is more than the MARR**. No trying of rates this time!

## Worked example 5: the oven, with the money reinvested
<!-- bite: d9869904-e900-4a1f-82c8-085fa014060f -->

**The question.** The oven costs ₦2,500,000, gives ₦700,000 a year for 5 years, and is sold for ₦300,000 at the end. The baker can reinvest her money at 12%, which is also her MARR. What is the ERR?

**The formula.** $F = A\,(F/A, i, n) + S$, then $1 + ERR = \sqrt[n]{\dfrac{F}{C_0}}$

**What we know:** $C_0$ = ₦2,500,000, $A$ = ₦700,000, $S$ = ₦300,000, $n$ = 5, and $(F/A, 12\%, 5)$ = 6.3528. **What we want:** $ERR$ = ?

**Carry the money to the end.** The ₦300,000 is at the end already, so leave it alone.

$$\begin{aligned}
F &= 700{,}000 \times 6.3528 + 300{,}000 &&\text{put the values in} \\
F &= 4{,}446{,}960 + 300{,}000 &&\text{multiply} \\
F &= 4{,}746{,}960 &&\text{add}
\end{aligned}$$

![The oven's money at the end of year 5. Each 700,000 naira has grown at 12 percent, the earliest one the most, to 1,101,464. Selling the oven adds 300,000.](images/ecn451-oven-reinvested.svg)

**Find the rate.**

$$\begin{aligned}
1 + ERR &= \sqrt[5]{\frac{4{,}746{,}960}{2{,}500{,}000}} &&\text{put the values in} \\
1 + ERR &= \sqrt[5]{1.898784} &&\text{divide} \\
1 + ERR &= 1.1368 &&\text{take the 5th root} \\
ERR &= 0.1368 &&\text{take away 1} \\
ERR &= \mathbf{13.68\%} &&\text{as a percentage}
\end{aligned}$$

The ERR is **13.68%**, more than 12%, so **buy the oven**.

![A line of rates: the MARR and outside rate at 12 percent, the ERR at 13.68 percent and the IRR at 14.93 percent.](images/ecn451-three-rates.svg)

The ERR sits between 12% and 14.93%. That makes sense: part of the money earns the oven's rate, and part earns the outside rate.

## Common pitfalls
<!-- bite: 5b3360fb-59c1-4be5-8753-6ee5228e2025 -->

1. **Going the wrong way.** If the PW is above 0, your rate is too low, so go higher.
2. **Losing the minus sign.** $PW_2$ is below 0, so $PW_1 - PW_2$ becomes an addition: 58,990 + 4,300.
3. **Using two rates far apart.** Keep them 1 or 2 points apart.
4. **Picking the highest IRR.** When you can take only one, find the IRR of the extra money.
5. **Reinvesting the salvage value.** It comes at the end, so it has no time left to grow.
6. **Mixing up the two outside numbers.** The outside rate is what you put in. The ERR is what you get out.

## Limits: what a percentage can't tell you
<!-- bite: 78c511f2-0515-4e3b-8d2e-bce635dcc680 -->

1. **It hides the size.** 14.93% doesn't tell you how many naira. Present worth does.
2. **It is an estimate.** The straight line gives 14.93% for the oven. Always write "about".
3. **It is not how fast all your money grows.** The baker's whole ₦2,500,000 grows at 14.93% for 5 years only if she can reinvest at 14.93% too.
4. **The ERR depends on the outside rate.** Change that rate, and the ERR changes. The IRR doesn't.

## Check your understanding
<!-- bite: 7eda51d8-2d73-40ac-90fd-3435433f3a92 -->

Try each one before you open the answer.

1. <!-- q: gap id="8dfcb9a6" answers="zero|0;MARR|minimum attractive rate of return" -->
   Fill in the gaps. The internal rate of return is the interest rate that makes the present worth of a project equal to ___. A project is accepted if its IRR is at least the ___.

   <details><summary>Answer</summary>

   Zero, and the MARR. At the IRR nothing is left over and nothing is missing.

   </details>

2. <!-- q: mcq id="7f42ac41" -->
   A project costs ₦800 and returns ₦400 at the end of each of 3 years. At 20%, the returns are worth ₦843 today. At 25%, they are worth ₦781. What can you say about the IRR?

   - [ ] It is below 20%
   - [x] It is between 20% and 25%
   - [ ] It is above 25%
   - [ ] It is exactly 25%

   <details><summary>Answer</summary>

   Between 20% and 25%. At 20% the PW is 843 − 800 = +₦43, and at 25% it is 781 − 800 = −₦19. So it crosses 0 somewhere in between.

   </details>

3. <!-- q: mcq id="c6fb5e2e" -->
   A project has an IRR of 8%, and the MARR is 12%. What is the correct decision on this single project?

   - [x] Reject it, because it earns less than the lowest rate you accept
   - [ ] Accept it, because 8% is more than 0
   - [ ] Accept it, because the MARR only matters when you compare projects

   <details><summary>Answer</summary>

   Reject it. 8% is less than 12%, so its present worth at 12% is below 0.

   </details>

4. <!-- q: mcq id="f4d3543e" -->
   The MARR is 12%. Project X costs ₦1,000 and has an IRR of 28%. Project Y costs ₦3,000 and has an IRR of 22%. The extra ₦2,000 in Y has an incremental IRR of 19%. You can take only one. Which one?

   - [ ] X, because its IRR is higher
   - [x] Y, because the extra money earns more than the MARR
   - [ ] Neither

   <details><summary>Answer</summary>

   Y. Both pass, and the extra ₦2,000 earns 19%, which is more than 12%. Picking X because of its 28% would forget the size.

   </details>

5. <!-- q: mcq id="a37e51c4" -->
   A mine costs ₦5,000,000 today, brings in ₦12,000,000 after 1 year, and needs ₦7,150,000 after 2 years to clean the land. Its PW is 0 at 10% and also at 30%. Why are there two IRRs?

   - [ ] The project is too short
   - [ ] One of the two rates must be a mistake
   - [x] The money changes direction twice: out, in, out
   - [ ] The first cost is bigger than the money that comes in

   <details><summary>Answer</summary>

   The money goes out, comes in, and goes out again. Two changes of sign can give two IRRs. Use present worth or the ERR for this mine.

   </details>

6. <!-- q: open id="010fb6df" -->
   Briefly explain why IRR and PW may sometimes give conflicting rankings for projects when only one can be taken. (3 marks)

   <details><summary>Answer</summary>

   IRR is a percentage, so it hides the size of the project. A small project can have a high IRR and still add less money than a bigger project with a lower IRR.

   Present worth counts the naira added at the MARR, so it can put the bigger project first. The timing matters too: ranking by IRR treats the money paid back early as if it could be reinvested at the IRR, while PW uses the MARR.

   To settle it, find the IRR of the extra money and compare it with the MARR. That always agrees with PW.

   </details>

7. <!-- q: open id="b82d06f9" -->
   Define the external rate of return. State one way it differs from the internal rate of return, and one advantage it has. (4 marks)

   <details><summary>Answer</summary>

   The external rate of return is the interest rate at which the money put into a project would grow to equal the money it pays out, when that money is reinvested at a given outside rate until the end of the project.

   **Difference:** the IRR uses only the project's own cash flows. The ERR also uses an outside rate, usually the MARR, for the money that is reinvested.

   **Advantage (any one):** it gives only one answer, even when the cash flows change sign more than once; or you can find it without trying rates.

   </details>

## Check your understanding: worked problems
<!-- bite: 7231ae50-0bf4-4338-94e8-20072cec9d2b -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="0ef98aa2" answer="20" sigfigs="2" accept="20%|0.2" -->
   A project costs ₦900 and returns ₦1,080 after one year. What is its internal rate of return, in percent?

   <details><summary>Answer</summary>

   $1 + i = \dfrac{CF_1}{C_0}$

   - 1 + i = 1,080 ÷ 900 = 1.20
   - i = 0.20 = **20%**

   </details>

2. <!-- q: exact id="2544a369" answer="9.5" sigfigs="2" tolerance="0.05" accept="9.5%" -->
   A project's present worth is +₦60 at 8% and −₦20 at 10%. Estimate its IRR by linear interpolation, in percent.

   <details><summary>Answer</summary>

   $IRR \approx i_1 + (i_2 - i_1) \times \dfrac{PW_1}{PW_1 - PW_2}$

   - 8 + (10 − 8) × 60 ÷ (60 + 20)
   - 8 + 2 × 0.75 = **9.5%**

   </details>

3. <!-- q: exact id="c6199c0e" answer="13.08" sigfigs="3" tolerance="0.05" accept="13.08%|13.1%" -->
   A project's present worth is +₦28.06 at 12% and −₦24.01 at 14%. Estimate its IRR by linear interpolation, in percent.

   <details><summary>Answer</summary>

   $IRR \approx i_1 + (i_2 - i_1) \times \dfrac{PW_1}{PW_1 - PW_2}$

   - 12 + (14 − 12) × 28.06 ÷ (28.06 + 24.01)
   - 12 + 2 × 0.539 = **13.08%**

   </details>

4. <!-- q: exact id="c94f7a12" answer="9.70" sigfigs="3" tolerance="0.05" accept="9.7|9.7%|9.70%|9.71%" -->
   A sewing machine costs ₦1,000,000 and gives a net benefit of ₦400,000 a year for 3 years. It has no salvage value. (P/A, 9%, 3) = 2.5313 and (P/A, 10%, 3) = 2.4869. Estimate its IRR by linear interpolation, in percent.

   <details><summary>Answer</summary>

   $PW = -C_0 + A\,(P/A, i, n)$

   - At 9%: −1,000,000 + 400,000 × 2.5313 = +₦12,520
   - At 10%: −1,000,000 + 400,000 × 2.4869 = −₦5,240

   $IRR \approx i_1 + (i_2 - i_1) \times \dfrac{PW_1}{PW_1 - PW_2}$

   - 9 + (10 − 9) × 12,520 ÷ (12,520 + 5,240)
   - 9 + 0.70 = **9.70%**

   </details>

5. <!-- q: exact id="dc6aa5f8" answer="30" sigfigs="2" accept="30%|0.3" -->
   Moving from project A to project B costs an extra ₦1,500 and returns an extra ₦1,950 after one year. What is the incremental IRR, in percent?

   <details><summary>Answer</summary>

   $1 + i = \dfrac{\text{extra money back}}{\text{extra cost}}$

   - 1 + i = 1,950 ÷ 1,500 = 1.30
   - i = 0.30 = **30%**

   Compare it with the MARR, not with the IRR of A or of B.

   </details>

6. <!-- q: exact id="d10b8e63" answer="12.25" sigfigs="3" tolerance="0.05" accept="12.25%|12.2|12.2%|12.3|12.3%" -->
   A printer costs ₦500,000 and gives ₦300,000 at the end of each of 2 years. The money it pays can be reinvested at 10%. What is its external rate of return, in percent?

   <details><summary>Answer</summary>

   Carry the money to the end of year 2:

   - The first ₦300,000 grows for 1 year: 300,000 × 1.10 = ₦330,000
   - The second is at the end already: ₦300,000
   - F = 330,000 + 300,000 = ₦630,000

   $1 + ERR = \sqrt[n]{\dfrac{F}{C_0}}$

   - 630,000 ÷ 500,000 = 1.26
   - The square root of 1.26 is 1.1225
   - ERR = 0.1225 = **12.25%**

   </details>

## Before moving on
<!-- bite: 95b0e226-e6c2-4b7f-81df-5822c53ccdb7 -->

You can find an IRR by trying rates and drawing a line, check the extra money before you choose a bigger project, and find an ERR. If you can explain why the oven's ERR is lower than its IRR, move on.

**Next:** [[engineering-economics/14-comparing-alternatives-4|Comparing Alternatives 4]]. A road earns no money for the government that builds it. So how do they decide that it's worth building?

## Related
<!-- bite: d3408f04-add1-4b48-b65b-7ddc29fab5d6 -->

- [[engineering-economics/12-comparing-alternatives-2|Comparing Alternatives 2]]: the same oven, worth so many naira a year.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 19bdd4b5-8e9e-4de8-b6bc-cdc73bc7c2ee -->

**Level:** Beginner.

**Covers:** internal rate of return, trial and error with linear interpolation, incremental rate of return, more than one IRR, and external rate of return, with five worked examples: palm oil, an oven, a second shop, two stalls and the oven again with its money reinvested.

**Source:** the author's own GEG 501 note, section 6. Incremental IRR, the quarry and the external rate of return were added from standard engineering economics. The amounts are made-up numbers.
