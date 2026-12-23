---
id: bf0d4be3-52df-4fc1-8a1d-f580e2ff82da
---

# Risk and Uncertainty 2: Measuring Risk

**Two businesses can earn the same money on average, and only one of them can ruin you.**

## Before you start
<!-- bite: c0c4ae1b-43ef-4186-96ec-268d812982d8 -->

You should have read [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]], because we use a probability from records. You also need square roots from school.

By the end of this lesson you can:

1. find the expected value of a decision;
2. find its variance and standard deviation, and say what they mean;
3. compare the risk of a small project and a big one with the coefficient of variation;
4. name the three attitudes to risk.

## What measuring risk means
<!-- bite: 342057ad-65c0-4063-9a59-0767a1ca7531 -->

Ada sells rice by the road. On a good day she makes ₦5,500, and on a bad day ₦4,500. Bola sells phones. On a good day he makes ₦15,000, but on a bad day he **loses** ₦5,000. For both of them, half the days are good and half are bad.

What does each one make on average? ₦5,000 a day. The same!

But would you sleep the same way? A few bad days in a row can close Bola's shop. Ada will hardly notice hers.

So one number is not enough. To measure risk, ask two questions:

1. What do I get **on average**? The answer is the **expected value**.
2. How **far** from that average can I land? The answer is the **standard deviation**.

## Seeing the two stalls
<!-- bite: 31fb0930-18e7-4626-9e84-aaeee9ca7493 -->

![Ada's two outcomes, 4,500 and 5,500 naira, sit close to the average of 5,000. Bola's two outcomes, a loss of 5,000 and a gain of 15,000, sit far from the same average.](images/ecn451-two-stalls.svg)

The dashed line is the average, and it is in the same place for both. Ada's dots stay close to it. Bola's dots are far away.

That distance is the risk. We only need a way to put a number on it.

## Think of it like this
<!-- bite: 698a7049-cd21-4f99-b8d8-b7a07cdd44ab -->

Two students both have an average of 60 in Maths. The first one scores 58, 60 and 62. The second one scores 20, 60 and 100. If you must choose one for a competition tomorrow, you know what the first will bring. The second can win it or disgrace you!

The average tells you the level. The spread tells you how much to trust it.

**Where this picture stops working.** A student writes many tests, so the average shows itself. You build a factory only once. You get **one** of the outcomes, not the average.

## Terms used in measuring risk
<!-- bite: 312e2a5d-ce8b-4979-bd97-7367e09dd7e7 -->

1. **Outcome ($x$)**: This is one result you can get, such as a profit of ₦15,000. A loss is a negative outcome.
2. **Probability ($p$)**: This is how likely that outcome is, as a decimal.
3. **Mean ($\mu$)**: This is another name for the expected value. $\mu$ is a Greek letter, and you say *mew*.
4. **Spread**: This is how far the outcomes are from the mean.
5. **Variance ($\sigma^2$)**: This measures the spread in squared units.
6. **Standard deviation ($\sigma$)**: This measures the spread in the units you started with, such as naira. $\sigma$ is a Greek letter, and you say *sigma*.
7. **$\sum$**: This is the big sigma. It is an instruction: *add them all up*.

## Expected value (mean)
<!-- bite: 5f015a3d-4306-48c3-9f9e-5f757ef77b94 -->

Remember the bag with 3 red balls and 7 blue balls? Red wins you ₦1,000, and blue wins nothing. You put the ball back and play again and again. What do you make per game?

In 10 games, you expect about 3 reds. That is ₦3,000 in 10 games, or ₦300 a game. There is a shorter way to get it:

$$1{,}000 \times 0.3 + 0 \times 0.7 = 300$$

You multiplied each outcome by its probability, then added.

> **The expected value is the average of all the possible outcomes, with each outcome weighted by its probability.**

**Weighted** means that a likely outcome counts more than an unlikely one. As a formula:

$$E(x) = \mu = \sum x\,p$$

$E(x)$ is read as *the expected value of x*. So if I charge you ₦400 a game, don't play!

## Worked example 1: a day of selling zobo
<!-- bite: ca415c28-8b1c-496e-bc2b-e88d6d3f3f9d -->

**The question.** You sell cold zobo. You make ₦10,000 on a dry day and ₦2,000 on a rainy day. It rained on 20 of the last 50 days. What is your expected profit for a day?

**The formula.** $E(x) = \sum x\,p$

**What we know:** the outcomes are ₦2,000 and ₦10,000, with 20 rainy days in 50. **What we want:** $E(x)$ = ?

$$\begin{aligned}
p(\text{rain}) &= \frac{20}{50} = 0.4 &&\text{from the records} \\
p(\text{dry}) &= 1 - 0.4 = 0.6 &&\text{the rest} \\
E(x) &= 2{,}000 \times 0.4 + 10{,}000 \times 0.6 &&\text{put the values in} \\
E(x) &= 800 + 6{,}000 &&\text{multiply} \\
E(x) &= \mathbf{6{,}800} &&\text{add}
\end{aligned}$$

![Ten days of selling zobo: 4 rainy days at 2,000 naira and 6 dry days at 10,000. The dashed line shows the average, 6,800 naira a day.](images/ecn451-zobo-days.svg)

You will never make ₦6,800 in one day. You make ₦2,000 or ₦10,000. The ₦6,800 is your average over many days.

## Worked example 2: boom, normal and slump
<!-- bite: 1654cb7b-d3d7-4114-90cb-69893f9ef377 -->

**The question.** A new factory will return 50% if the economy booms, 20% if it is normal, and −10% if there is a slump. The probability of a boom is 0.2 and of a normal economy 0.5. What is the expected return?

**The formula.** $E(x) = \sum x\,p$

**What we know:** the three returns and two of the probabilities. **What we want:** $E(x)$ = ?

$$\begin{aligned}
p(\text{slump}) &= 1 - 0.2 - 0.5 = 0.3 &&\text{all of them add up to 1} \\
E(x) &= 50(0.2) + 20(0.5) + (-10)(0.3) &&\text{put the values in} \\
E(x) &= 10 + 10 - 3 &&\text{multiply} \\
E(x) &= \mathbf{17\%} &&\text{add}
\end{aligned}$$

![A boom adds 10, a normal economy adds 10 more, and a slump takes 3 away. The expected return is 17 percent.](images/ecn451-boom-normal-slump.svg)

The slump is a loss, so keep its minus sign. If you forget it, you get 23%, and the factory looks better than it is.

## Why we square the distances
<!-- bite: 143b6db6-9a1a-4ecd-b15e-ec62bcd9818d -->

Now the second question: how far from the average can you land? Take Bola, whose mean is ₦5,000:

| Day | Outcome | Distance from the mean |
| --- | --- | --- |
| Good | 15,000 | 15,000 − 5,000 = **10,000** |
| Bad | −5,000 | −5,000 − 5,000 = **−10,000** |

Average the two distances and you get 0. That says Bola has no risk at all, which is a lie! The plus and the minus cancelled each other.

So we square each distance first. A negative number times itself is positive, so nothing cancels.

But squaring gives you *square naira*, and nobody spends that. So at the end we take the square root, and we are back in naira.

## Variance and standard deviation
<!-- bite: d0eede99-bd8f-46ac-a460-bddc49c14f10 -->

Those two steps have names:

> **The variance is the average of the squared distances of the outcomes from the mean, with each one weighted by its probability. The standard deviation is the square root of the variance.**

$$\sigma^2 = \sum p\,(x - \mu)^2 \qquad\qquad \sigma = \sqrt{\sigma^2}$$

Read the first formula from the inside:

1. $x - \mu$: how far is this outcome from the mean?
2. $(\ldots)^2$: square it.
3. $p \times$: multiply by its probability.
4. $\sum$: do the same for every outcome, and add them up.

A small $\sigma$ means the outcomes stay close to the mean. A big $\sigma$ means they are far from it, so there is more risk.

## Worked example 3: Ada and Bola
<!-- bite: 6e3a575f-7412-4f8c-9628-39b58aecbee6 -->

**The question.** Ada makes ₦4,500 or ₦5,500. Bola makes −₦5,000 or ₦15,000. Every outcome has a probability of 0.5, and both means are ₦5,000. Find each standard deviation.

**The formulas.** $\sigma^2 = \sum p\,(x - \mu)^2$, then $\sigma = \sqrt{\sigma^2}$

**What we know:** the outcomes, $p$ = 0.5, $\mu$ = ₦5,000. **What we want:** $\sigma$ = ?

**Ada:**

$$\begin{aligned}
\sigma^2 &= 0.5(4{,}500 - 5{,}000)^2 + 0.5(5{,}500 - 5{,}000)^2 \\
\sigma^2 &= 0.5(-500)^2 + 0.5(500)^2 \\
\sigma^2 &= 125{,}000 + 125{,}000 = 250{,}000 \\
\sigma &= \sqrt{250{,}000} = \mathbf{500}
\end{aligned}$$

**Bola:**

$$\begin{aligned}
\sigma^2 &= 0.5(-5{,}000 - 5{,}000)^2 + 0.5(15{,}000 - 5{,}000)^2 \\
\sigma^2 &= 0.5(-10{,}000)^2 + 0.5(10{,}000)^2 \\
\sigma^2 &= 50{,}000{,}000 + 50{,}000{,}000 = 100{,}000{,}000 \\
\sigma &= \sqrt{100{,}000{,}000} = \mathbf{10{,}000}
\end{aligned}$$

![Ada's distance of 500 is squared to 250,000, averaged, and the square root brings back 500. Bola's distance of 10,000 is squared to 100,000,000, averaged, and the square root brings back 10,000.](images/ecn451-square-then-root.svg)

Same average, but Bola carries **20 times** Ada's risk.

## Worked example 4: three outcomes in a table
<!-- bite: 75a6a356-d91c-40a4-806c-f8a158d5788d -->

**The question.** A factory returns 50% with probability 0.2, 20% with probability 0.5, and −10% with probability 0.3. Its expected return is 17%. Find the standard deviation.

**The formulas.** $\sigma^2 = \sum p\,(x - \mu)^2$, then $\sigma = \sqrt{\sigma^2}$

**What we know:** the three outcomes, their probabilities, $\mu$ = 17. **What we want:** $\sigma$ = ?

With three outcomes, a table keeps you safe. Give each outcome one row:

| $x$ | $p$ | $x - \mu$ | $(x - \mu)^2$ | $p\,(x - \mu)^2$ |
| --- | --- | --- | --- | --- |
| 50 | 0.2 | 33 | 1,089 | 217.8 |
| 20 | 0.5 | 3 | 9 | 4.5 |
| −10 | 0.3 | −27 | 729 | 218.7 |

$$\begin{aligned}
\sigma^2 &= 217.8 + 4.5 + 218.7 = 441 &&\text{add the last column} \\
\sigma &= \sqrt{441} = \mathbf{21\%} &&\text{take the square root}
\end{aligned}$$

![The returns minus 10, 20 and 50 percent on a line, with the mean at 17. One standard deviation each side reaches from minus 4 to 38 percent.](images/ecn451-factory-spread.svg)

So the factory returns 17% on average, give or take about 21%. The spread is bigger than the average!

## Coefficient of variation (CV)
<!-- bite: 9d640354-122a-43a4-92bb-b540af3ee25d -->

You drop ₦5,000 on the road. If you earn ₦20,000 a month, you will cry. If you earn ₦2,000,000, you may not even turn back. The same ₦5,000 is big or small depending on what you compare it with.

Risk is like that too. A big project moves by more naira simply because it is big. So before you compare two projects, divide the spread by the mean:

$$CV = \frac{\sigma}{\mu}$$

> **The coefficient of variation is the standard deviation divided by the expected value. It measures the risk for each unit of expected return.**

**For each unit of expected return** means *for every ₦1 you expect to make*. The naira on top cancels the naira below, so the CV has no unit. The project with the **smaller** CV has less risk for its size.

## Worked example 5: a small project and a big one
<!-- bite: 15b90bae-a448-4270-bb89-91af67bdf60b -->

**The question.** A bakery has an expected profit of ₦100,000 a month, with a standard deviation of ₦40,000. A block factory has an expected profit of ₦500,000, with a standard deviation of ₦100,000. Which one is riskier for its size?

**The formula.** $CV = \dfrac{\sigma}{\mu}$

**What we know:** each $\mu$ and each $\sigma$. **What we want:** the two CVs = ?

$$\begin{aligned}
CV(\text{bakery}) &= \frac{40{,}000}{100{,}000} = \mathbf{0.40} \\
CV(\text{block factory}) &= \frac{100{,}000}{500{,}000} = \mathbf{0.20}
\end{aligned}$$

![For every 100 naira of expected profit, the bakery has 40 naira of spread and the block factory has 20.](images/ecn451-risk-per-100.svg)

The **bakery** is riskier for its size. If you looked only at $\sigma$, you would have blamed the block factory.

## Attitude to risk
<!-- bite: 6f23ac7e-21a6-4d25-a089-9f813d0c858c -->

I will toss a coin. Heads, you get ₦100,000. Tails, you get nothing. The expected value is ₦50,000. Or I can give you sure money now, and we forget the coin. What is the smallest amount you would take?

> **A risk-averse person prefers a certain amount to a gamble with the same expected value. A risk-neutral person sees the two as equal. A risk lover prefers the gamble.**

**Averse** means *not liking*.

## Seeing the three attitudes
<!-- bite: a1ec1575-614c-4d6f-9186-e0253b033f52 -->

![A line of sure amounts from 0 to 100,000 naira. Someone who accepts less than the expected value of 50,000 is risk averse, someone who wants exactly 50,000 is risk neutral, and someone who wants more is a risk lover.](images/ecn451-coin-or-cash.svg)

The risk-averse person gives up some money to sleep well, and takes maybe ₦40,000. The risk lover enjoys the coin, so you must offer more than ₦50,000 to stop them.

Many companies are risk averse with big projects, because one bad outcome can close them.

## Measuring risk on one page
<!-- bite: 35b15cea-4e78-455d-a54b-87f7fe9a33e9 -->

1. **Check the probabilities.** They must add up to 1. If one is missing, subtract the others from 1.
2. **Expected value:** $\mu = \sum x\,p$
3. **Variance:** $\sigma^2 = \sum p\,(x - \mu)^2$
4. **Standard deviation:** $\sigma = \sqrt{\sigma^2}$
5. **Coefficient of variation:** $CV = \dfrac{\sigma}{\mu}$

Then compare:

| What you see | What to use | Less risk |
| --- | --- | --- |
| The means are the same | $\sigma$ | the smaller $\sigma$ |
| The means are different | $CV$ | the smaller $CV$ |

**Quick check.** The mean must be between the smallest and the biggest outcome. $\sigma$ can never be negative.

## Common pitfalls
<!-- bite: 46f88f68-2df1-41ab-81aa-ca146cae49b8 -->

1. **Waiting to receive the expected value.** The coin pays ₦0 or ₦100,000, never ₦50,000.
2. **Losing the minus sign.** A loss is a negative outcome. Subtract it when you add up.
3. **Forgetting to square.** The distances cancel, and you get 0.
4. **Forgetting the probability.** Every squared distance must be multiplied by its own $p$.
5. **Stopping at the variance.** If the question asks for the standard deviation, take the square root.
6. **Comparing $\sigma$ for projects of different sizes.** Use the CV.

## Limits: three numbers don't tell the whole story
<!-- bite: 81eab758-93bc-47a3-b0b8-d452ce251e10 -->

1. **You may get only one try.** The expected value is an average over many tries. If one bad outcome can close your company, look at that outcome first.
2. **$\sigma$ does not know good from bad.** A surprise profit makes it bigger, just like a surprise loss.
3. **The answer is as good as the probabilities.** If the 0.3 was a guess, your 17% is a guess too.
4. **The CV needs a positive mean.** If the mean is zero, you can't divide by it. If it is negative, the CV means nothing.

## Check your understanding
<!-- bite: fe969efa-8762-48a7-996e-c122776ea4bf -->

Try each one before you open the answer.

1. <!-- q: mcq id="997521d5" -->
   Two investments both have an expected return of 12%. One has a standard deviation of 2% and the other 9%. What does this tell you?

   - [ ] They are equally good, because the expected values are the same
   - [x] The second is riskier, because its outcomes are further from the mean
   - [ ] The second is better, because it can return more
   - [ ] The first is riskier, because its standard deviation is smaller

   <details><summary>Answer</summary>

   The second is riskier. The mean is the same, but its outcomes are further from it. A risk-averse investor would choose the first.

   </details>

2. <!-- q: mcq id="a19dc9b5" -->
   Project X has an expected profit of ₦200,000 and a standard deviation of ₦50,000. Project Y has an expected profit of ₦120,000 and a standard deviation of ₦36,000. Which one has less risk for its size?

   - [x] X, with CV = 0.25
   - [ ] Y, with CV = 0.30
   - [ ] Y, because its standard deviation is smaller
   - [ ] They have the same risk

   <details><summary>Answer</summary>

   X. The means are different, so use $CV = \dfrac{\sigma}{\mu}$.

   - X: 50,000 ÷ 200,000 = 0.25
   - Y: 36,000 ÷ 120,000 = 0.30

   Y has the smaller standard deviation, but X has less risk for every naira it expects to make.

   </details>

3. <!-- q: mcq id="4f9f3e91" -->
   A student finds the distance of each outcome from the mean, multiplies each one by its probability, and adds them up. The answer is 0. What went wrong?

   - [ ] Nothing. The project has no risk
   - [ ] The mean must be wrong
   - [x] The distances were not squared, so the pluses and minuses cancelled
   - [ ] The probabilities do not add up to 1

   <details><summary>Answer</summary>

   The distances were not squared. Without squaring, this sum is **always** 0, for every project.

   </details>

4. <!-- q: mcq id="c8ef0f14" -->
   A manager can take a certain ₦45,000, or a 50-50 bet on ₦0 or ₦100,000 (expected value ₦50,000). They take the certain ₦45,000. What is the manager's attitude to risk?

   - [ ] Risk lover
   - [x] Risk averse
   - [ ] Risk neutral

   <details><summary>Answer</summary>

   Risk averse. The manager gives up ₦5,000 of expected value to avoid the bet.

   </details>

5. <!-- q: mcq id="79523c22" -->
   A trader can take a certain ₦70,000, or a 50-50 bet on ₦0 or ₦120,000. They choose the bet. What is the trader's attitude to risk?

   - [x] Risk lover
   - [ ] Risk averse
   - [ ] Risk neutral

   <details><summary>Answer</summary>

   Risk lover. The expected value of the bet is 0 × 0.5 + 120,000 × 0.5 = ₦60,000. The certain money is more than that, and the trader still wants the bet.

   </details>

6. <!-- q: open id="3c753b98" -->
   Explain how the expected value, the standard deviation and the coefficient of variation are used to compare two risky projects. (6 marks)

   <details><summary>Answer</summary>

   1. **Expected value (2 marks):** the average of the possible outcomes, each weighted by its probability, $\mu = \sum x\,p$. It shows what a project earns on average.
   2. **Standard deviation (2 marks):** the square root of the variance, $\sigma = \sqrt{\sum p\,(x - \mu)^2}$. It shows how far the outcomes are from the mean. If two projects have the same expected value, the one with the smaller standard deviation has less risk.
   3. **Coefficient of variation (2 marks):** $CV = \dfrac{\sigma}{\mu}$, the risk for each unit of expected return. Use it when the expected values are different. The smaller CV has less risk for its size.

   </details>

## Check your understanding: worked problems
<!-- bite: 0001d664-ad6c-489f-8ba4-8cc4200949d0 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="2e6e28df" answer="95" accept="95 million|₦95 million|95000000|95,000,000" -->
   A project has a 30% chance of a profit of ₦200 million and a 70% chance of a profit of ₦50 million. What is its expected profit, in millions of naira?

   <details><summary>Answer</summary>

   $E(x) = \sum x\,p$

   - 200 × 0.3 + 50 × 0.7
   - 60 + 35 = **₦95 million**

   </details>

2. <!-- q: exact id="53047df1" answer="10000" accept="10,000|₦10,000" -->
   A woman sells fish. In her last 40 market days, 10 were slow. She makes ₦4,000 on a slow day and ₦12,000 on every other day. What is her expected profit for a day, in naira?

   <details><summary>Answer</summary>

   $E(x) = \sum x\,p$

   - Slow: 10 ÷ 40 = 0.25
   - Other days: 1 − 0.25 = 0.75
   - 4,000 × 0.25 + 12,000 × 0.75
   - 1,000 + 9,000 = **₦10,000**

   </details>

3. <!-- q: exact id="ddd6bb64" answer="69" accept="69 million|₦69 million|69000000|69,000,000" -->
   A project returns −₦30 million with probability 0.2, ₦60 million with probability 0.5, and ₦150 million with probability 0.3. What is its expected profit, in millions of naira?

   <details><summary>Answer</summary>

   $E(x) = \sum x\,p$

   - (−30) × 0.2 + 60 × 0.5 + 150 × 0.3
   - −6 + 30 + 45 = **₦69 million**

   </details>

4. <!-- q: exact id="8b578307" answer="100" -->
   A bet pays ₦10 or ₦30 with equal probability, so its mean is ₦20. What is its variance?

   <details><summary>Answer</summary>

   $\sigma^2 = \sum p\,(x - \mu)^2$

   - 0.5 × (10 − 20)² + 0.5 × (30 − 20)²
   - 0.5 × 100 + 0.5 × 100 = **100**

   </details>

5. <!-- q: exact id="b1c2f06d" answer="40" accept="₦40" -->
   A bet loses ₦20 or wins ₦60, with equal probability. Its mean is ₦20. What is its standard deviation, in naira?

   <details><summary>Answer</summary>

   $\sigma^2 = \sum p\,(x - \mu)^2$

   - 0.5 × (−20 − 20)² + 0.5 × (60 − 20)²
   - 0.5 × 1,600 + 0.5 × 1,600 = 1,600

   $\sigma = \sqrt{\sigma^2}$

   - √1,600 = **₦40**

   </details>

6. <!-- q: exact id="06b6aa0d" answer="173.205" sigfigs="3" tolerance="0.5" -->
   A machine saves ₦200 with probability 0.25 or ₦600 with probability 0.75. What is the standard deviation of the saving, in naira?

   <details><summary>Answer</summary>

   Find the mean first.

   $\mu = \sum x\,p$

   - 200 × 0.25 + 600 × 0.75 = 50 + 450 = 500

   $\sigma^2 = \sum p\,(x - \mu)^2$

   - 0.25 × (200 − 500)² + 0.75 × (600 − 500)²
   - 22,500 + 7,500 = 30,000

   $\sigma = \sqrt{\sigma^2}$

   - √30,000 = **₦173.21**

   </details>

7. <!-- q: exact id="520f4b3e" answer="14.177" sigfigs="3" tolerance="0.05" accept="14.18%|14.2%|14.2" -->
   A plan returns 30% in a boom (probability 0.3), 10% in a normal year (probability 0.6) and −20% in a slump. What is the standard deviation of its return, in percent?

   <details><summary>Answer</summary>

   The slump has the rest of the probability: 1 − 0.3 − 0.6 = 0.1.

   $\mu = \sum x\,p$

   - 30 × 0.3 + 10 × 0.6 + (−20) × 0.1
   - 9 + 6 − 2 = 13

   $\sigma^2 = \sum p\,(x - \mu)^2$

   - 0.3 × 17² + 0.6 × (−3)² + 0.1 × (−33)²
   - 86.7 + 5.4 + 108.9 = 201

   $\sigma = \sqrt{\sigma^2}$

   - √201 = **14.18%**

   </details>

8. <!-- q: exact id="0853fbe2" answer="0.3" sigfigs="2" accept="30%" -->
   A project has an expected profit of ₦250,000 and a standard deviation of ₦75,000. What is its coefficient of variation?

   <details><summary>Answer</summary>

   $CV = \dfrac{\sigma}{\mu}$

   - 75,000 ÷ 250,000 = **0.30**

   </details>

## Before moving on
<!-- bite: 4d8d6122-3b47-41fa-860e-8be1c0d4e771 -->

You can find an expected value, a standard deviation and a coefficient of variation, and name the three attitudes to risk. If you can explain why Bola's stall is riskier than Ada's, move on.

**Next:** [[engineering-economics/24-risk-and-uncertainty-3|Risk and Uncertainty 3]]. Everything here needed probabilities. What do you do when nobody can give you even one?

## Related
<!-- bite: 2c0eb4b5-0442-48bc-924d-5373071bd0a9 -->

- [[engineering-economics/25-sensitivity-analysis|Sensitivity Analysis]]: how far one number can move before your answer changes.
- [[data-analysis/index|Data Analysis]]: mean, variance and standard deviation for any kind of data.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 0260818f-2460-4ae5-b0fa-e1ef64d1e58b -->

**Level:** Beginner.

**Covers:** the expected value, variance, standard deviation, the coefficient of variation and the three attitudes to risk, with five worked examples: a day of selling zobo, a factory in a boom, a normal year and a slump, two stalls with the same average, the factory's standard deviation in a table, and a small project against a big one.

**Source:** the author's own GEG 501 note, section 9. The step-by-step standard deviations and the probability from records in the zobo example were added from standard engineering economics. The amounts are made-up numbers.
