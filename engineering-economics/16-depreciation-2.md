---
id: 85158af1-98dc-4d2b-8593-7543f0a030b4
---

# Depreciation 2: Straight Line and Declining Balance

**A new car loses most of its value early, and your books can show it.**

## Before you start
<!-- bite: 8ea77d79-0522-4008-86a5-9399ff2ef0b1 -->

You should have read [[engineering-economics/15-depreciation-1|Depreciation 1]], because we use first cost, salvage value and book value all the time here.

By the end of this lesson you can:

1. find the depreciation and the book value by the straight-line method;
2. do the same by the declining balance and double declining balance methods;
3. stop at the salvage value when the formula wants to go below it;
4. change to straight line when the formula would never finish.

## What a depreciation method is
<!-- bite: b534459f-e4b5-483c-8770-003f6fc99698 -->

The baker's oven will lose ₦2,200,000 in 5 years. How much of it should she write in year 1? She can share it equally, or write a lot at first and less later. Each one is a method.

> **A depreciation method is a rule for sharing the depreciable amount of an asset over its useful life.**

The **depreciable amount** is the total value it will lose, $FC - SV$. The **useful life** is how many years you expect to use it.

The methods come in three groups:

1. **By time:** every year gets the same. This is straight line.
2. **Faster at first:** the early years get more. These are called **accelerated** methods, and declining balance is one.
3. **By use:** the more you use it, the more you write. The next lesson does this one.

## Think of it like this
<!-- bite: 75957cb1-df28-47ee-9619-85b8fbfc0530 -->

You have a pot of jollof rice for 5 days.

You can divide it into 5 equal plates and eat one each day. That is straight line.

Or, each day, you can eat 40% of **what is left in the pot**. On day 1 the pot is full, so you eat plenty. On day 5 there is not much left, so your plate is small. That is declining balance. Same 40%, smaller plate!

**Where the picture stops working.** With jollof you want to empty the pot. With an oven you must stop at the salvage value, because that part you will get back.

## Terms used in depreciation methods
<!-- bite: de78514e-1bfd-4922-9c8c-74aaedc6f50a -->

1. **Straight-line method**: Every year gets the same depreciation.
2. **Declining balance method**: Every year gets the same percentage of the book value that is left.
3. **Depreciation rate ($k$)**: This is that percentage, written as a decimal. So 40% is 0.4.
4. **Double declining balance (DDB)**: This is declining balance with a rate of $2/n$.
5. **Opening book value ($BV_{t-1}$)**: This is what the asset is worth in the books when year $t$ starts.
6. **Closing book value ($BV_t$)**: This is what it is worth when year $t$ ends.
7. **Accelerated method**: This is any method that writes more in the early years.

The small letters only count the years. $D_3$ is the depreciation of year 3, and $BV_2$ is the book value at the end of year 2. The end of year 2 is also the start of year 3.

## The straight-line method
<!-- bite: 7cdcb3e2-88d6-4e48-9b32-f8a15dc9a79c -->

You met this one with the oven. Take what you will lose, and give every year the same part:

$$D = \frac{FC - SV}{n}$$

After $t$ years, you have written $D$ down $t$ times. So:

$$BV_t = FC - t \times D$$

> **The straight-line method charges the same amount of depreciation in every year of an asset's useful life.**

**Charges** means writes in the books as a cost. It is called *straight line* because if you draw the book value, it falls in a straight line.

If the asset will be worth nothing at the end, put $SV = 0$. The formula still works.

## Worked example 1: a keke by straight line
<!-- bite: cfaae56c-9ad7-4556-a63b-a996c6c286ef -->

**The question.** A keke costs ₦3,600,000. It lasts 6 years and then sells for ₦600,000. Find its depreciation each year and its book value after 4 years, by straight line.

**The formulas.** $D = \dfrac{FC - SV}{n}$, then $BV_t = FC - t \times D$

**What we know:** $FC$ = ₦3,600,000, $SV$ = ₦600,000, $n$ = 6, $t$ = 4. **What we want:** $D$ and $BV_4$ = ?

$$\begin{aligned}
D &= \frac{3{,}600{,}000 - 600{,}000}{6} &&\text{put the values in} \\
D &= \frac{3{,}000{,}000}{6} &&\text{subtract} \\
D &= \mathbf{500{,}000} &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
BV_4 &= 3{,}600{,}000 - 4 \times 500{,}000 &&\text{put the values in} \\
BV_4 &= 3{,}600{,}000 - 2{,}000{,}000 &&\text{multiply} \\
BV_4 &= \mathbf{1{,}600{,}000} &&\text{subtract}
\end{aligned}$$

It loses **₦500,000 a year**, and after 4 years it is worth **₦1,600,000** in the books.

![Book value of the keke: 3,600,000 naira when new, then down by 500,000 every year to 600,000 at the end of year 6.](images/ecn451-keke-straight-line.svg)

Every step down is the same size.

## The declining balance method
<!-- bite: 424199ab-08a8-420c-8626-0888719e7b1d -->

Now the car. In its first year it loses a lot. In its fifth year it loses only a little, because there is not much left to lose. So we take a percentage of **what is left**:

$$D_t = k \times BV_{t-1}$$

Then subtract it to find the new book value:

$$BV_t = BV_{t-1} - D_t$$

> **The declining balance method charges a fixed percentage of the opening book value as depreciation each year.**

**Fixed** means the percentage never changes. **Opening book value** is the book value at the start of the year.

The percentage stays the same, but the book value gets smaller. So the depreciation gets smaller too.

Did you notice that $SV$ is not in the formula? Remember it. It will matter soon.

## Worked example 2: a car that loses 25% a year
<!-- bite: 89e7e144-a00a-4641-93e7-6f35ba1a2925 -->

**The question.** A car costs ₦8,000,000. Its book value falls by 25% each year. Find the depreciation and the book value for each of the first 3 years.

**The formulas.** $D_t = k \times BV_{t-1}$, then $BV_t = BV_{t-1} - D_t$

**What we know:** $BV_0$ = ₦8,000,000 and $k$ = 0.25. **What we want:** $D$ and $BV$ for 3 years = ?

$$\begin{aligned}
D_1 &= 0.25 \times 8{,}000{,}000 = \mathbf{2{,}000{,}000} &&\text{25\% of what is left} \\
BV_1 &= 8{,}000{,}000 - 2{,}000{,}000 = \mathbf{6{,}000{,}000} &&\text{subtract}
\end{aligned}$$

$$\begin{aligned}
D_2 &= 0.25 \times 6{,}000{,}000 = \mathbf{1{,}500{,}000} &&\text{25\% of the new amount} \\
BV_2 &= 6{,}000{,}000 - 1{,}500{,}000 = \mathbf{4{,}500{,}000} &&\text{subtract}
\end{aligned}$$

$$\begin{aligned}
D_3 &= 0.25 \times 4{,}500{,}000 = \mathbf{1{,}125{,}000} &&\text{25\% again} \\
BV_3 &= 4{,}500{,}000 - 1{,}125{,}000 = \mathbf{3{,}375{,}000} &&\text{subtract}
\end{aligned}$$

![Book value of the car: 8,000,000 naira today, then 6,000,000, 4,500,000 and 3,375,000. Each year is the one before times 0.75.](images/ecn451-car-chain.svg)

The car lost ₦2,000,000 in year 1, but only ₦1,125,000 in year 3.

## A shortcut to any year
<!-- bite: 9f6df8f5-5a0b-4f37-8b57-0c5f2b3b7c11 -->

What if I ask for year 5? Must you do all the years one by one? No.

If the car loses 25%, it keeps 75%. So each year you only multiply by 0.75, which is $1 - k$. After $t$ years, you have multiplied by it $t$ times:

$$BV_t = FC \times (1 - k)^t$$

And if you want the depreciation of year $t$, find the book value at the start of that year first:

$$D_t = k \times FC \times (1 - k)^{t-1}$$

It is compound interest going backwards. There, money grows by a percentage each year. Here, value shrinks by a percentage each year.

Be careful: the shortcut knows nothing about the salvage value. Use it only while the answer is still above $SV$.

## Worked example 3: jump straight to year 5
<!-- bite: 4e0b7f0c-6a0e-4bb8-9c55-2d9a3ce1f7a4 -->

**The question.** The same car costs ₦8,000,000 and loses 25% a year. Its salvage value is ₦1,500,000. Find its book value after 5 years.

**The formula.** $BV_t = FC \times (1 - k)^t$

**What we know:** $FC$ = ₦8,000,000, $k$ = 0.25, $t$ = 5. **What we want:** $BV_5$ = ?

$$\begin{aligned}
BV_5 &= 8{,}000{,}000 \times (1 - 0.25)^5 &&\text{put the values in} \\
BV_5 &= 8{,}000{,}000 \times 0.75^5 &&\text{subtract} \\
BV_5 &= 8{,}000{,}000 \times 0.237305 &&\text{work out the power} \\
BV_5 &= \mathbf{1{,}898{,}440} &&\text{multiply}
\end{aligned}$$

After 5 years the car is worth about **₦1,898,440** in the books. That is above ₦1,500,000, so the answer is allowed. (The picture says ₦1,898,438, because the computer didn't round the power.)

![Book value of the car over 5 years, falling quickly at first and slowly later, from 8,000,000 naira to about 1,898,000.](images/ecn451-car-five-years.svg)

Look at the steps. They are big at first, then smaller and smaller.

## Double declining balance (DDB)
<!-- bite: 7a1d52c3-30f1-4f5e-a3a6-85f0f3f4be62 -->

In the car example, I gave you the 25%. What if nobody gives you the rate?

Go back to straight line. An oven that lasts 5 years gets 1/5 of the loss each year, which is 20%. So $1/n$ is the straight-line rate. Now double it:

$$k = \frac{2}{n}$$

For 5 years, $k = 2/5 = 0.4$. That is 40% a year.

> **Double declining balance is the declining balance method with a rate equal to twice the straight-line rate.**

**Twice** is where the word *double* comes from. The **straight-line rate** is $1/n$, one year's share.

So if a question says "double declining balance", don't look for the rate. Find $n$ and work it out.

Businesses like DDB for tax. Depreciation reduces the profit that is taxed, so writing more early saves tax early. [[engineering-economics/18-depreciation-4|Depreciation 4]] shows it.

## Worked example 4: the oven by DDB
<!-- bite: 00bf6aee-f43c-4610-91e8-35092eaa3b56 -->

**The question.** The baker's oven costs ₦2,500,000 and lasts 5 years. Its salvage value is ₦300,000. Find the depreciation of the first 4 years by double declining balance.

**The formulas.** $k = \dfrac{2}{n}$, then $D_t = k \times BV_{t-1}$, then $BV_t = BV_{t-1} - D_t$

**What we know:** $BV_0$ = ₦2,500,000, $n$ = 5. **What we want:** $D_1$ to $D_4$ = ?

$$\begin{aligned}
k &= \frac{2}{5} = 0.4 &&\text{the rate first} \\
D_1 &= 0.4 \times 2{,}500{,}000 = \mathbf{1{,}000{,}000} &&\text{40\% of what is left} \\
BV_1 &= 2{,}500{,}000 - 1{,}000{,}000 = 1{,}500{,}000 &&\text{subtract}
\end{aligned}$$

Do the same for the other years:

| Year | Opening book value | Depreciation (0.4 × opening) | Closing book value |
| --- | --- | --- | --- |
| 1 | 2,500,000 | **1,000,000** | 1,500,000 |
| 2 | 1,500,000 | **600,000** | 900,000 |
| 3 | 900,000 | **360,000** | 540,000 |
| 4 | 540,000 | **216,000** | 324,000 |

![Depreciation of the oven by double declining balance: 1,000,000 naira in year 1, then 600,000, 360,000 and 216,000.](images/ecn451-oven-ddb.svg)

Year 5 is missing. Something goes wrong there!

## Don't go below the salvage value
<!-- bite: 9598358d-78bf-4df1-9134-2b8eca8c64a3 -->

At the start of year 5, the oven is worth ₦324,000 in the books. The formula says:

$$D_5 = 0.4 \times 324{,}000 = 129{,}600$$

That would leave 324,000 − 129,600 = ₦194,400. But she can sell the oven for ₦300,000! The books would say she lost value that she still has.

So there is a rule: **the book value must never go below the salvage value.** In the year when the formula wants to cross it:

1. Forget the formula.
2. Write only what brings you down to $SV$: $D_t = BV_{t-1} - SV$.
3. After that, write nothing. If some years are left, their depreciation is 0.

This is the step people forget in exams. $SV$ is not in the DDB formula, so you must remember to check it yourself, every year.

## Worked example 5: the last year of the oven
<!-- bite: 1349e584-89f1-4ac4-b39f-252dde3f8afe -->

**The question.** The oven starts year 5 with a book value of ₦324,000. The DDB rate is 0.4, and the salvage value is ₦300,000. How much depreciation does year 5 get?

**The formulas.** $D_t = k \times BV_{t-1}$, but if that goes below $SV$, then $D_t = BV_{t-1} - SV$

**What we know:** $BV_4$ = ₦324,000, $k$ = 0.4, $SV$ = ₦300,000. **What we want:** $D_5$ = ?

$$\begin{aligned}
D_5 &= 0.4 \times 324{,}000 = 129{,}600 &&\text{try the formula} \\
BV_5 &= 324{,}000 - 129{,}600 = 194{,}400 &&\text{below 300,000, not allowed}
\end{aligned}$$

$$\begin{aligned}
D_5 &= 324{,}000 - 300{,}000 &&\text{go down to SV only} \\
D_5 &= \mathbf{24{,}000} &&\text{subtract}
\end{aligned}$$

![The oven starts year 5 at 324,000 naira. The formula would take it to 194,400, below the salvage value line. The rule stops it at 300,000.](images/ecn451-salvage-stop.svg)

**Check it.** Add all 5 years: 1,000,000 + 600,000 + 360,000 + 216,000 + 24,000 = ₦2,200,000. That is exactly $FC - SV$.

## The same oven, two ways
<!-- bite: 91dfcd33-773f-467b-9ff1-3a42d8e47ce9 -->

In the last lesson the oven got ₦440,000 every year. Put it beside DDB:

![Depreciation of the oven each year. Straight line: 440,000 naira every year. Double declining balance: 1,000,000, 600,000, 360,000, 216,000 and 24,000.](images/ecn451-oven-two-methods.svg)

DDB is higher in years 1 and 2, and lower from year 3. But both add up to ₦2,200,000. No method can make you lose more than $FC - SV$. It only changes **when** you write it.

So which one should you use?

1. **Straight line**, if the thing gives about the same service every year, like a shelf or a building. It is also the easiest.
2. **Declining balance**, if it loses value fast at first, like a car, a phone or a computer.

## When DDB never finishes
<!-- bite: c2f6a5f1-0d1c-4f39-9a0e-6b8e7f8d2a90 -->

The oven went too low. Sometimes the opposite happens, and DDB stays too high.

Suppose the thing will be worth ₦0 at the end. You take 50% of what is left, then 50% of what is left again. Can you ever reach 0? No! There is always a small part left in the pot.

So we do one more thing. Each year, also ask what straight line would give for **the years that are left**:

$$D = \frac{BV_{t-1} - SV}{\text{years left}}$$

Then use the bigger of the two answers. Once straight line is bigger, stay with it until the end.

> **Switching to straight line means changing from declining balance to the straight-line method in the year when straight line gives the bigger depreciation.**

**Years left** counts the year you are in. At the start of year 3 of 4, there are 2 years left.

## Worked example 6: a sewing machine worth nothing at the end
<!-- bite: e17d9b46-8f0b-4c0e-b5f7-31a6d3c48e05 -->

**The question.** A sewing machine costs ₦1,000,000, lasts 4 years and will be worth ₦0. Use DDB, and switch to straight line when it gives more. Find the depreciation of each year.

**The formulas.** DDB: $D_t = k \times BV_{t-1}$. Straight line: $D_t = \dfrac{BV_{t-1} - SV}{\text{years left}}$. Use the bigger one.

**What we know:** $BV_0$ = ₦1,000,000, $SV$ = 0, $n$ = 4, so $k = 2/4 = 0.5$. **What we want:** $D_1$ to $D_4$ = ?

| Year | Opening book value | DDB | Straight line | Use |
| --- | --- | --- | --- | --- |
| 1 | 1,000,000 | 500,000 | 1,000,000 ÷ 4 = 250,000 | **500,000** |
| 2 | 500,000 | 250,000 | 500,000 ÷ 3 = 166,667 | **250,000** |
| 3 | 250,000 | 125,000 | 250,000 ÷ 2 = 125,000 | **125,000** |
| 4 | 125,000 | 62,500 | 125,000 ÷ 1 = 125,000 | **125,000** |

In year 3 they are equal. In year 4 straight line is bigger, so switch.

![Each year of the sewing machine, by DDB and by straight line on what is left. DDB wins in years 1 and 2, they are equal in year 3, and straight line wins in year 4.](images/ecn451-switch.svg)

**Check it.** 500,000 + 250,000 + 125,000 + 125,000 = ₦1,000,000. Nothing is left over. With DDB alone, ₦62,500 would still be in the books.

## Common pitfalls
<!-- bite: 6509bbca-b77d-4991-a4d4-c35798aeb7c3 -->

1. **Subtracting the salvage value in DDB.** Use $k \times BV_{t-1}$, the whole opening book value. $SV$ only tells you where to stop.
2. **Using the first cost every year.** In year 2, take 40% of what is **left**, not 40% of the price again.
3. **Using $1/n$ for DDB.** That is the straight-line rate. DDB is $2/n$.
4. **Doubling a rate that was given.** If the question says "declining balance at 25%", use 25%.
5. **Forgetting to stop at the salvage value.** Check it every year.
6. **Rounding the rate early.** For 7 years, $k = 2/7$. If you write 0.29, every year after it will be wrong. Keep 2/7 in your calculator.

## Limits: a method is not the market
<!-- bite: 1bc35bb2-f38f-4af7-8e87-014aa3d27b39 -->

1. **No method tells you the selling price.** The car's book value is ₦3,375,000 after 3 years. A buyer may offer more or less.
2. **Both methods only count years.** A keke that works all day and a keke parked at home get the same depreciation. The next lesson has a method that counts use.
3. **The rate 2/n is only a rule.** Nothing in nature says an oven loses 40% a year.
4. **DDB can make early years look bad.** In year 1 the baker writes ₦1,000,000, so her profit looks small, even if business is good.

## Check your understanding
<!-- bite: bfbe7763-add4-4949-b420-6d38521ac5ad -->

Try each one before you open the answer.

1. <!-- q: mcq id="df9fde28" -->
   Why is double declining balance popular for tax purposes?

   - [ ] It writes off more in total than straight line
   - [x] It gives bigger deductions in the early years
   - [ ] It ignores the salvage value completely
   - [ ] It doesn't need the asset's life

   <details><summary>Answer</summary>

   It gives bigger deductions early, so the tax saving comes sooner. The total is the same as straight line, $FC - SV$.

   </details>

2. <!-- q: mcq id="3c9a71e4" -->
   A printing machine has a useful life of 8 years. What rate does double declining balance use?

   - [ ] 8%
   - [ ] 12.5%
   - [ ] 16%
   - [x] 25%

   <details><summary>Answer</summary>

   $k = \dfrac{2}{n} = \dfrac{2}{8} = 0.25$, which is 25%. The 12.5% is the straight-line rate, $1/8$.

   </details>

3. <!-- q: mcq id="b80d25f7" -->
   Under declining balance, the percentage is the same every year. Why does the depreciation get smaller?

   - [ ] Because the salvage value gets smaller
   - [ ] Because the asset is used less each year
   - [x] Because the percentage is taken from the book value, which gets smaller
   - [ ] Because the useful life gets longer

   <details><summary>Answer</summary>

   Each year takes a percentage of what is left. Less is left every year, so the same percentage gives a smaller amount.

   </details>

4. <!-- q: mcq id="5fe1c60b" -->
   A bus has a useful life of 10 years. By double declining balance, its book value reaches the salvage value at the end of year 8. What is the depreciation of year 9?

   - [x] ₦0
   - [ ] 20% of the salvage value
   - [ ] 20% of the first cost
   - [ ] The same as year 8

   <details><summary>Answer</summary>

   ₦0. The book value must never go below the salvage value, so there is nothing left to write.

   </details>

5. <!-- q: open id="a4726d9e" -->
   Give two differences between the straight-line method and the declining balance method, and one thing that is the same. (3 marks)

   <details><summary>Answer</summary>

   Two differences:

   1. Straight line charges the same amount every year. Declining balance charges more in the early years and less later.
   2. Straight line uses the depreciable amount, $FC - SV$. Declining balance uses the opening book value, and the salvage value only tells you where to stop.

   The same: when the asset reaches its salvage value, both have charged $FC - SV$ in total.

   </details>

## Check your understanding: worked problems
<!-- bite: 2b2eed3e-4a06-46a3-8888-a9a1531a9006 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="b4cd96e8" answer="1000000" accept="1,000,000|₦1,000,000" -->
   A machine costs ₦7,200,000, has a salvage value of ₦1,200,000 and a life of 6 years. What is its straight-line depreciation each year, in naira?

   <details><summary>Answer</summary>

   $D = \dfrac{FC - SV}{n}$

   - (7,200,000 − 1,200,000) ÷ 6
   - 6,000,000 ÷ 6 = **₦1,000,000**

   </details>

2. <!-- q: exact id="55d176db" answer="6000000" accept="6,000,000|₦6,000,000" -->
   A machine costs ₦9,000,000, has a salvage value of ₦1,000,000 and a life of 8 years. By straight line, what is its book value after 3 years, in naira?

   <details><summary>Answer</summary>

   $D = \dfrac{FC - SV}{n}$

   - (9,000,000 − 1,000,000) ÷ 8 = ₦1,000,000 a year

   $BV_t = FC - t \times D$

   - 9,000,000 − 3 × 1,000,000 = **₦6,000,000**

   </details>

3. <!-- q: exact id="d2683f1a" answer="5120000" accept="5,120,000|₦5,120,000" -->
   A van costs ₦10,000,000 and is depreciated by declining balance at 20% a year. Its salvage value is ₦2,000,000. What is its book value after 3 years, in naira?

   <details><summary>Answer</summary>

   $BV_t = FC \times (1 - k)^t$

   - 10,000,000 × (1 − 0.20)³
   - 10,000,000 × 0.512 = **₦5,120,000**

   This is above the salvage value, so it is allowed.

   </details>

4. <!-- q: gap id="399ef903" answers="4000000|4,000,000;2400000|2,400,000;2160000|2,160,000" -->
   An asset costs ₦10,000,000, lasts 5 years and has no salvage value. It is depreciated by double declining balance. Fill in the gaps, in naira. Depreciation in year 1 is ___, depreciation in year 2 is ___, and the book value at the end of year 3 is ___.

   <details><summary>Answer</summary>

   $k = \dfrac{2}{n}$, which is 2 ÷ 5 = 0.4. Then $D_t = k \times BV_{t-1}$.

   - Year 1: 0.4 × 10,000,000 = **₦4,000,000**, which leaves ₦6,000,000
   - Year 2: 0.4 × 6,000,000 = **₦2,400,000**, which leaves ₦3,600,000
   - Year 3: 0.4 × 3,600,000 = ₦1,440,000, which leaves **₦2,160,000**

   </details>

5. <!-- q: exact id="323658d6" answer="200000" accept="200,000|₦200,000" -->
   An asset costs ₦4,000,000, has a life of 4 years and a salvage value of ₦800,000. It is depreciated by double declining balance. After year 2 its book value is ₦1,000,000. How much is the depreciation of year 3, in naira?

   <details><summary>Answer</summary>

   $k = \dfrac{2}{n}$, which is 2 ÷ 4 = 0.5. Then $D_t = k \times BV_{t-1}$.

   - 0.5 × 1,000,000 = ₦500,000, which would leave ₦500,000

   That is below ₦800,000, so go down to the salvage value only: $D_t = BV_{t-1} - SV$

   - 1,000,000 − 800,000 = **₦200,000**

   </details>

6. <!-- q: exact id="7be40c95" answer="324000" accept="324,000|₦324,000" -->
   An asset with a 5-year life will be worth ₦0 at the end. At the start of year 4 its book value is ₦648,000, and 2 years are left. The firm uses double declining balance, and switches to straight line when straight line gives more. How much is the depreciation of year 4, in naira?

   <details><summary>Answer</summary>

   DDB: $D_t = k \times BV_{t-1}$, with $k$ = 2 ÷ 5 = 0.4

   - 0.4 × 648,000 = ₦259,200

   Straight line: $D_t = \dfrac{BV_{t-1} - SV}{\text{years left}}$

   - (648,000 − 0) ÷ 2 = ₦324,000

   Straight line is bigger, so the answer is **₦324,000**.

   </details>

## Before moving on
<!-- bite: b28eea0b-4cd0-49b1-be7c-63f1243e6ad0 -->

You can depreciate an asset by straight line and by declining balance, stop at the salvage value, and switch when DDB would never finish. If you can explain why the oven gets only ₦24,000 in year 5, move on.

**Next:** [[engineering-economics/17-depreciation-3|Depreciation 3]]. DDB went too low for the oven and never finished for the sewing machine. Is there a method that is fast at first, but lands exactly on the salvage value by itself?

## Related
<!-- bite: 668b14b3-c6bf-4ad0-8ff7-92d3d0792faa -->

- [[engineering-economics/15-depreciation-1|Depreciation 1]]: what depreciation is, and why we do it.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: d9605132-f318-4955-afed-aa373145adc3 -->

**Level:** Beginner.

**Covers:** the straight-line, declining balance and double declining balance methods, the salvage value rule and switching to straight line, with six worked examples: a keke, a car in two parts, the baker's oven in two parts, and a sewing machine.

**Source:** the author's own GEG 501 note, section 7 (lectures 3 and 6 and the FE review slides). The shortcut to any year and switching to straight line were added from standard engineering economics. The amounts are made-up numbers.
