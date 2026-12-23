---
id: d8d1bbda-6540-462d-8b70-8fe3beec80af
---

# Depreciation 3: Sum-of-the-Years Digits, Units of Production and Others

**Some methods land exactly on the salvage value, and one of them doesn't even look at the calendar.**

## Before you start
<!-- bite: 9fc271c0-ee4e-4075-8789-8a2df1ff8ef4 -->

You should have read [[engineering-economics/16-depreciation-2|Depreciation 2]], because we compare the new methods with straight line and double declining balance (DDB). One method uses the sinking fund factor from [[engineering-economics/06-interest-factors-1|Interest Factors 1]].

By the end of this lesson you can:

1. find depreciation by sum-of-the-years digits;
2. find depreciation by how much a machine is used;
3. find depreciation by a sinking fund, and from a table;
4. compare the methods and choose one.

## What sum-of-the-years digits is
<!-- bite: 34a193b5-0e0d-46d5-901e-803f23f9a362 -->

DDB is fast at first, but it misses the end. For the oven it wanted to go too low. For the sewing machine it never finished.

Here is a neat trick. Something lasts 4 years. Write the years as numbers, 4, 3, 2, 1, and add them:

$$4 + 3 + 2 + 1 = 10$$

Now cut the loss into 10 equal parts. Year 1 takes 4 parts, year 2 takes 3, year 3 takes 2 and year 4 takes 1. It is fast at first, and nothing is left over!

> **The sum-of-the-years digits method charges each year a fraction of the depreciable amount: the years of life left, divided by the sum of all the years' digits.**

**Digits** here means the year numbers. **Depreciable amount** is $FC - SV$. **Years of life left** counts the year you are in.

## Think of it like this
<!-- bite: 0baff49e-10c8-4ee5-b5fc-c631fdc0a9f8 -->

Four children are sharing 10 pieces of meat, by age. The oldest takes 4, the next takes 3, the next takes 2, and the last born takes 1. (The last born will complain. It is always so.)

4 + 3 + 2 + 1 = 10, so the plate is empty and nobody argues about a remaining piece.

**Where the picture stops working.** The meat is shared once, in one afternoon. Depreciation is written one year at a time.

## Terms used in this lesson
<!-- bite: f6114570-e837-48cc-8ab6-46ea4d251cc8 -->

1. **Sum of the years' digits ($SYD$)**: This is what you get when you add 1, 2, 3 and so on, up to the useful life.
2. **Remaining life ($RF$)**: This is how many years are left, counting the year you are in.
3. **Accumulated depreciation ($AD$)**: This is all the depreciation written so far. In every method, $BV = FC - AD$.
4. **Units of production**: This is a method that follows use, not years.
5. **Sinking fund**: This is money you save every year, with interest, to reach an amount you need later.
6. **ACRS and MACRS**: These are methods from United States tax law. They give you a table of percentages.

## The sum-of-the-years digits formula
<!-- bite: 25324d2d-9355-4be8-b631-747addaf828f -->

You can add the digits by hand. For a long life, use this instead:

$$SYD = \frac{n(n+1)}{2}$$

Test it with 4 years: 4 × 5 ÷ 2 = 10. Correct!

Then the depreciation of year $t$ is:

$$D_t = \frac{RF}{SYD} \times (FC - SV)$$

$RF$ goes **down**: in year 1 it is $n$, in year 2 it is $n - 1$, and in the last year it is 1. If you want it straight away:

$$RF = n - t + 1$$

For year 2 of 5 years, $RF$ = 5 − 2 + 1 = 4. That makes sense: years 2, 3, 4 and 5 are left.

## Worked example 1: a laptop by SYD
<!-- bite: cbc0c85f-e94b-48b2-9324-293fcd6c4f97 -->

**The question.** A laptop costs ₦600,000, lasts 4 years and then sells for ₦100,000. Find the depreciation of each year by sum-of-the-years digits.

**The formulas.** $SYD = \dfrac{n(n+1)}{2}$, then $D_t = \dfrac{RF}{SYD} \times (FC - SV)$

**What we know:** $FC$ = ₦600,000, $SV$ = ₦100,000, $n$ = 4. **What we want:** $D_1$ to $D_4$ = ?

$$\begin{aligned}
SYD &= \frac{4 \times 5}{2} = 10 &&\text{add the digits} \\
FC - SV &= 600{,}000 - 100{,}000 = 500{,}000 &&\text{what it will lose} \\
D_1 &= \frac{4}{10} \times 500{,}000 = \mathbf{200{,}000} &&\text{4 years left} \\
D_2 &= \frac{3}{10} \times 500{,}000 = \mathbf{150{,}000} &&\text{3 years left} \\
D_3 &= \frac{2}{10} \times 500{,}000 = \mathbf{100{,}000} &&\text{2 years left} \\
D_4 &= \frac{1}{10} \times 500{,}000 = \mathbf{50{,}000} &&\text{1 year left}
\end{aligned}$$

![Depreciation of the laptop by sum-of-the-years digits: 200,000 naira in year 1, then 150,000, 100,000 and 50,000.](images/ecn451-laptop-syd.svg)

**Check it.** 200,000 + 150,000 + 100,000 + 50,000 = ₦500,000, which is $FC - SV$.

## Worked example 2: the oven by SYD
<!-- bite: b34c98bb-0752-4f7e-a1e9-e70cbc2a4cf7 -->

**The question.** The baker's oven costs ₦2,500,000, lasts 5 years and has a salvage value of ₦300,000. Find its depreciation and book value each year by sum-of-the-years digits.

**The formulas.** $D_t = \dfrac{RF}{SYD} \times (FC - SV)$, then $BV_t = BV_{t-1} - D_t$

**What we know:** $FC - SV$ = ₦2,200,000, and $SYD$ = 5 × 6 ÷ 2 = 15. **What we want:** $D$ and $BV$ for 5 years = ?

| Year | $RF$ | Depreciation | Closing book value |
| --- | --- | --- | --- |
| 1 | 5 | 5/15 × 2,200,000 = **733,333** | 1,766,667 |
| 2 | 4 | 4/15 × 2,200,000 = **586,667** | 1,180,000 |
| 3 | 3 | 3/15 × 2,200,000 = **440,000** | 740,000 |
| 4 | 2 | 2/15 × 2,200,000 = **293,333** | 446,667 |
| 5 | 1 | 1/15 × 2,200,000 = **146,667** | 300,000 |

![Book value of the oven by sum-of-the-years digits: 2,500,000 naira when new, then 1,766,667, 1,180,000, 740,000, 446,667 and 300,000.](images/ecn451-oven-syd.svg)

It lands exactly on ₦300,000. We didn't stop it, and we didn't switch.

## The same oven, three ways
<!-- bite: e078558d-8d41-4cfb-8e4b-1a2acf1ab9c3 -->

Now put the three methods on one picture:

![Book value of the oven over 5 years by three methods. All start at 2,500,000 naira and end at 300,000. Double declining balance falls fastest, then sum-of-the-years digits, then straight line.](images/ecn451-oven-three-methods.svg)

1. **DDB** falls fastest.
2. **SYD** is in the middle.
3. **Straight line** falls slowest.

All three start at ₦2,500,000 and finish at ₦300,000. They only take different roads.

## The units of production method
<!-- bite: e1cef63f-3145-42d4-aba4-1b323008a580 -->

All the methods so far look at the calendar. But a machine that rests all year hardly wears out. Why charge it like one that worked day and night?

So forget the years and count the work. First, how much value does one unit of work use up?

$$\text{Depreciation per unit} = \frac{FC - SV}{\text{total units in its life}}$$

Then multiply by the work done this year:

$$D_t = \text{depreciation per unit} \times \text{units in year } t$$

> **The units of production method charges depreciation according to how much an asset is used, not how old it is.**

A **unit** is anything you can count: pages, bottles, hours or kilometres. If the machine does nothing this year, the depreciation is ₦0.

Does it look familiar? It is the same idea as cost depletion, where you counted the tonnes of stone.

## Worked example 3: a photocopier
<!-- bite: e795178b-159d-4c7e-8500-bf1c648515fb -->

**The question.** A photocopier costs ₦1,500,000 and will sell for ₦300,000 at the end. It should make 400,000 copies in its life. It makes 120,000 copies in year 1, 40,000 in year 2 and 90,000 in year 3. Find the depreciation of each year, and the book value after year 3.

**The formulas.** $\text{Depreciation per unit} = \dfrac{FC - SV}{\text{total units}}$, then $D_t = \text{depreciation per unit} \times \text{units in year } t$

**What we know:** $FC$ = ₦1,500,000, $SV$ = ₦300,000, 400,000 copies in all. **What we want:** $D_1$, $D_2$, $D_3$ and $BV_3$ = ?

$$\begin{aligned}
\text{Per copy} &= \frac{1{,}500{,}000 - 300{,}000}{400{,}000} = 3 &&\text{₦3 a copy} \\
D_1 &= 3 \times 120{,}000 = \mathbf{360{,}000} &&\text{a busy year} \\
D_2 &= 3 \times 40{,}000 = \mathbf{120{,}000} &&\text{a quiet year} \\
D_3 &= 3 \times 90{,}000 = \mathbf{270{,}000} &&\text{busy again} \\
BV_3 &= 1{,}500{,}000 - 750{,}000 = \mathbf{750{,}000} &&\text{subtract all three}
\end{aligned}$$

![Depreciation of the photocopier: 360,000 naira for 120,000 copies, 120,000 for 40,000 copies and 270,000 for 90,000 copies.](images/ecn451-photocopier.svg)

It went down in year 2 and up again in year 3. It follows the copies, not the years.

## The sinking fund method
<!-- bite: 849b0b06-06bd-4bd7-b229-bcdfbef823db -->

The baker wants money ready to replace what the oven loses. So she saves the same amount every year in a bank that pays interest. This savings pot is a **sinking fund**. You find the yearly deposit with the $(A/F)$ factor:

$$\text{Deposit} = (FC - SV)\,(A/F, i, n)$$

The fund grows from two things: her deposit, and the interest on what is already there. The depreciation of the year is both together:

$$D_t = \text{Deposit} \times (1 + i)^{t-1}$$

> **The sinking fund method charges each year the amount by which a savings fund grows, so that the fund equals the depreciable amount at the end of the asset's life.**

The interest gets bigger every year, so the depreciation gets bigger too. This method is **slow** at first, the opposite of DDB.

Some books and exam questions call the deposit itself the yearly depreciation. If a question asks for one equal yearly charge, give the deposit.

## Worked example 4: a sinking fund for the oven
<!-- bite: bbe81689-2268-46d9-b7ed-d8d5d9640174 -->

**The question.** The oven will lose ₦2,200,000 in 5 years, and the bank pays 10%. Find the yearly deposit, and the depreciation of years 1, 2 and 3 by the sinking fund method.

**The formulas.** $\text{Deposit} = (FC - SV)\,(A/F, i, n)$, then $D_t = \text{Deposit} \times (1 + i)^{t-1}$

**What we know:** $FC - SV$ = ₦2,200,000, and $(A/F, 10\%, 5)$ = 0.1638. **What we want:** the deposit, $D_1$, $D_2$ and $D_3$ = ?

$$\begin{aligned}
\text{Deposit} &= 2{,}200{,}000 \times 0.1638 = \mathbf{360{,}360} &&\text{the same every year} \\
D_1 &= 360{,}360 \times 1.1^0 = \mathbf{360{,}360} &&\text{no interest yet} \\
D_2 &= 360{,}360 \times 1.1^1 = \mathbf{396{,}396} &&\text{one year of interest} \\
D_3 &= 360{,}360 \times 1.1^2 = \mathbf{436{,}036} &&\text{two years of interest}
\end{aligned}$$

![Growth of the sinking fund each year: 360,360 naira, then 396,396, 436,036, 479,639 and 527,603. The deposit is the same and the interest grows.](images/ecn451-sinking-fund.svg)

**Check it.** The five years add up to about ₦2,200,000. (It gives ₦34 more, because 0.1638 is rounded.) Her deposits are only 5 × 360,360 = ₦1,801,800. The interest pays the rest!

## ACRS and MACRS: read it from a table
<!-- bite: 3cc318f3-cb26-4803-ad61-ff56289cc09d -->

In the United States, tax law doesn't let you choose freely. It gives you a table, and you read the percentage for each year:

$$D_t = FC \times \text{percentage of year } t$$

The salvage value is not used at all. The whole first cost is written off.

> **ACRS (Accelerated Cost Recovery System) and MACRS (Modified Accelerated Cost Recovery System) are United States tax methods that find depreciation as the first cost times a percentage from a table.**

**Accelerated** means more in the early years. **Modified** means changed: MACRS replaced ACRS in 1986.

Most MACRS tables start with DDB and switch to straight line, just like the sewing machine. They also count only **half a year** in the first year, because you may buy the machine in any month.

Nigerian tax has its own rates. Use these tables only when a question gives them to you.

## Worked example 5: a machine from a table
<!-- bite: 4b11059e-ae47-4b30-930f-5595c6bce10a -->

**The question.** A machine costs ₦9,000,000. The MACRS table gives 10%, 18% and 14.4% for its first 3 years. It could be sold for ₦200,000 at the end. Find its depreciation for the 3 years and its book value after them.

**The formulas.** $D_t = FC \times \text{percentage of year } t$, then $BV_3 = FC - AD_3$

**What we know:** $FC$ = ₦9,000,000 and the percentages. The ₦200,000 is not used. **What we want:** $D_1$, $D_2$, $D_3$ and $BV_3$ = ?

$$\begin{aligned}
D_1 &= 9{,}000{,}000 \times 0.10 = \mathbf{900{,}000} &&\text{only half a year} \\
D_2 &= 9{,}000{,}000 \times 0.18 = \mathbf{1{,}620{,}000} &&\text{the first full year} \\
D_3 &= 9{,}000{,}000 \times 0.144 = \mathbf{1{,}296{,}000} &&\text{getting smaller} \\
AD_3 &= 900{,}000 + 1{,}620{,}000 + 1{,}296{,}000 = 3{,}816{,}000 &&\text{add them} \\
BV_3 &= 9{,}000{,}000 - 3{,}816{,}000 = \mathbf{5{,}184{,}000} &&\text{subtract}
\end{aligned}$$

![The price of the machine after 3 years: 900,000, 1,620,000 and 1,296,000 naira written off, and 5,184,000 still in the books.](images/ecn451-macrs.svg)

Every year uses the same ₦9,000,000. The percentage changes, not the amount.

## Which method should you use?
<!-- bite: 6e356567-6e70-4886-8867-bdff064e14e8 -->

| Method | Pace | Good for |
| --- | --- | --- |
| Straight line | The same every year | Buildings and furniture |
| DDB | Fastest at first | Cars, phones and computers |
| SYD | Fast at first, and finishes by itself | The same things as DDB |
| Units of production | Follows the work | Printers, lorries and drilling machines |
| Sinking fund | Slow at first | When you save to replace something |
| MACRS | From a table | United States tax |

In an exam, use the method the question names. If it gives you the output of each year, such as copies or hours, it wants units of production.

## Common pitfalls
<!-- bite: 79727ea2-510d-445a-a979-5477e964f49f -->

1. **Using the year number in SYD.** Year 2 of 5 is 4/15, not 2/15. Count the years **left**.
2. **Forgetting the salvage value in SYD.** The fraction multiplies $FC - SV$, not $FC$.
3. **Dividing by the years in units of production.** Divide by the total units in its life.
4. **Subtracting the salvage value in MACRS.** The table multiplies the whole first cost.
5. **Multiplying a MACRS percentage by the book value.** That is DDB. MACRS uses the first cost every year.

## Limits: neat numbers, rough guesses
<!-- bite: 7b5fc515-5270-4c6e-a3d7-ed6f70717172 -->

1. **SYD is only a neat pattern.** No laptop knows that it must lose 4/10 of its value in year 1.
2. **Units of production needs a good guess.** If the photocopier makes only 200,000 copies in its life, the ₦3 should have been ₦6.
3. **Resting machines still get old.** A lorry that never moves gets ₦0 by units of production, but it still rusts.
4. **The sinking fund needs a steady bank rate.** If the 10% changes, the fund won't reach ₦2,200,000.

## Check your understanding
<!-- bite: 6ffaaaa5-d77a-42ea-8351-44cedd11af87 -->

Try each one before you open the answer.

1. <!-- q: mcq id="35ed42b9" -->
   Two firms buy identical machines. One uses straight line, the other sum-of-the-years digits, with the same life and salvage value. Which statement is true?

   - [ ] SYD writes off more in total
   - [x] Both write off the same total, but SYD writes off more in the early years
   - [ ] Straight line writes off more in the early years
   - [ ] SYD ends below the salvage value

   <details><summary>Answer</summary>

   Both write off $FC - SV$ in total. SYD only writes more of it early.

   </details>

2. <!-- q: mcq id="04020a91" -->
   Which depreciation method ignores salvage value and uses a percentage from a table each year?

   - [ ] Straight line
   - [ ] Sum-of-the-years digits
   - [x] ACRS
   - [ ] Units of production

   <details><summary>Answer</summary>

   ACRS. MACRS, which replaced it, does the same.

   </details>

3. <!-- q: mcq id="c15e8a37" -->
   A drilling machine was not used at all this year. Which method gives it a depreciation of ₦0 for the year?

   - [ ] Straight line
   - [ ] Double declining balance
   - [ ] Sum-of-the-years digits
   - [x] Units of production

   <details><summary>Answer</summary>

   Units of production. It multiplies by the work done, and the work done is 0. The others only count years.

   </details>

4. <!-- q: mcq id="6d0b94f2" -->
   An asset has a life of 6 years. By sum-of-the-years digits, what fraction of its depreciable amount is charged in year 3?

   - [ ] 3/6
   - [ ] 3/21
   - [x] 4/21
   - [ ] 6/21

   <details><summary>Answer</summary>

   $SYD$ = 6 × 7 ÷ 2 = 21. In year 3, years 3, 4, 5 and 6 are left, so $RF$ = 4. The fraction is 4/21.

   </details>

5. <!-- q: open id="e93f27ab" -->
   Sum-of-the-years digits and double declining balance are both accelerated methods. State what accelerated means, and give two differences between them. (3 marks)

   <details><summary>Answer</summary>

   Accelerated means that more depreciation is charged in the early years than in the later ones.

   1. SYD multiplies the depreciable amount, $FC - SV$. DDB multiplies the opening book value.
   2. SYD reaches the salvage value exactly, by itself. DDB may go below it or never reach it, so you must stop it or switch to straight line.

   Another one you can give: the SYD fraction changes every year, but the DDB rate stays the same.

   </details>

## Check your understanding: worked problems
<!-- bite: 28ba3f8c-b8f6-4176-bdf7-a2854d90a191 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="72693227" answer="15" -->
   An asset has a useful life of 5 years. What is the sum of the years' digits?

   <details><summary>Answer</summary>

   $SYD = \dfrac{n(n+1)}{2}$

   - 5 × 6 ÷ 2 = **15**

   </details>

2. <!-- q: gap id="9d4152be" answers="500000|500,000;300000|300,000" -->
   A machine costs ₦1,600,000, has a salvage value of ₦100,000 and a life of 5 years. It is depreciated by sum-of-the-years digits. Fill in the gaps, in naira. Depreciation in year 1 is ___ and in year 3 is ___.

   <details><summary>Answer</summary>

   $D_t = \dfrac{RF}{SYD} \times (FC - SV)$

   - $FC - SV$ = 1,600,000 − 100,000 = ₦1,500,000, and $SYD$ = 5 × 6 ÷ 2 = 15
   - Year 1 has 5 years left: 5/15 × 1,500,000 = **₦500,000**
   - Year 3 has 3 years left: 3/15 × 1,500,000 = **₦300,000**

   </details>

3. <!-- q: exact id="8cc4a673" answer="714285.71" sigfigs="4" tolerance="10" -->
   A machine costs ₦3,600,000, has a salvage value of ₦600,000 and a life of 6 years. It is depreciated by sum-of-the-years digits. What is the depreciation of year 2, in naira?

   <details><summary>Answer</summary>

   $D_t = \dfrac{RF}{SYD} \times (FC - SV)$

   - $FC - SV$ = ₦3,000,000, and $SYD$ = 6 × 7 ÷ 2 = 21
   - Year 2 has 5 years left: 5/21 × 3,000,000 = **₦714,286**

   </details>

4. <!-- q: exact id="2f7ad61c" answer="500000" accept="500,000|₦500,000" -->
   A pump costs ₦1,200,000, has a salvage value of ₦200,000 and a life of 4 years. By sum-of-the-years digits, what is its book value after 2 years, in naira?

   <details><summary>Answer</summary>

   $D_t = \dfrac{RF}{SYD} \times (FC - SV)$

   - $FC - SV$ = ₦1,000,000, and $SYD$ = 4 × 5 ÷ 2 = 10
   - Year 1: 4/10 × 1,000,000 = ₦400,000
   - Year 2: 3/10 × 1,000,000 = ₦300,000

   $BV = FC - AD$

   - 1,200,000 − 700,000 = **₦500,000**

   </details>

5. <!-- q: exact id="8c070063" answer="1500000" accept="1,500,000|₦1,500,000" -->
   A compressor costs ₦8,000,000, has a salvage value of ₦500,000 and is expected to run 150,000 hours in its life. This year it ran 30,000 hours. What is this year's units-of-production depreciation, in naira?

   <details><summary>Answer</summary>

   $\text{Depreciation per unit} = \dfrac{FC - SV}{\text{total units}}$

   - 7,500,000 ÷ 150,000 = ₦50 an hour

   $D_t = \text{depreciation per unit} \times \text{units in year } t$

   - 50 × 30,000 = **₦1,500,000**

   </details>

6. <!-- q: exact id="ab5e584e" answer="163797.48" sigfigs="4" tolerance="100" -->
   An asset costs ₦1,000,000, has no salvage value and lasts 5 years. A sinking fund at 10% will replace its cost. With (A/F, 10%, 5) = 0.1638, what is the equal yearly deposit, in naira?

   <details><summary>Answer</summary>

   $\text{Deposit} = (FC - SV)\,(A/F, i, n)$

   - (1,000,000 − 0) × 0.1638 = **₦163,800**

   </details>

## Before moving on
<!-- bite: 40d3e7fe-047b-495d-ba5b-f2088d05d8ed -->

You can depreciate by sum-of-the-years digits, by use, by a sinking fund and from a table. If you can explain why SYD needs no salvage value rule, move on.

**Next:** [[engineering-economics/18-depreciation-4|Depreciation 4]]. No money leaves you when you write depreciation. So how can it put real cash in the baker's pocket?

## Related
<!-- bite: 6659c3db-20d5-4f9c-92ce-87eb8b8c2389 -->

- [[engineering-economics/16-depreciation-2|Depreciation 2]]: straight line and declining balance.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: c8a4ca13-28fd-4a83-b4a6-355f1b4f9469 -->

**Level:** Beginner.

**Covers:** sum-of-the-years digits, units of production, sinking fund depreciation, ACRS and MACRS, and choosing a method, with five worked examples: a laptop, the baker's oven, a photocopier, a sinking fund for the oven, and a machine from a MACRS table.

**Source:** the author's own GEG 501 note, sections 7 and 14.5. The growing yearly charge of the sinking fund method was added from standard engineering economics. The amounts are made-up numbers.
