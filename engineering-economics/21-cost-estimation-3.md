---
id: bfac501b-cf97-4c86-87dd-a576a0d0324b
---

# Cost Estimation 3: The Learning Curve, Errors and Best Practices

**The first one you make is always the slowest and the most expensive.**

## Before you start
<!-- bite: d2a8cada-8024-4ab5-8417-b879213982b6 -->

You should know powers and the formula $C = aX^b$ from [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

By the end of this lesson you can:

1. find the hours for any unit on a learning curve;
2. say what the learning curve means for a manager;
3. list the causes of error in cost estimation, including scope creep;
4. list the best practices that make an estimate safer.

## What the learning curve is
<!-- bite: bdd26dd8-c25a-4d6b-a66b-3a93f8535688 -->

Do you remember the first time you cooked egusi soup alone? You checked the phone after every step, and it took you two hours. By the tenth time, you were also talking to somebody and washing plates.

Factories are the same. The first unit is slow, because the workers are still learning. Then they find shortcuts and make fewer mistakes, so each unit takes less time.

> **The learning curve shows that the labour time or cost of each unit falls by a fixed percentage every time the total number of units made doubles.**

Read the end again: every time the total **doubles**. From 1 to 2, from 2 to 4, from 4 to 8. Not for every new unit.

So if you estimate a job of 100 units with the time of the first one, your price will be far too high, and somebody else will get the contract.

## Think of it like this
<!-- bite: bf42879b-5994-4496-a341-703f4d1b7034 -->

When you got your first phone, you typed with one finger. After 10 messages you were better. After 20, better again. After 1,000 messages you typed fast. And from 1,000 to 1,010? No difference at all.

You improve a lot at the beginning, and then slowly. That's why we count in doubles.

**Where the picture stops working.** Your fingers are always yours. In a factory, workers leave, and the new ones start learning again.

## Terms used in the learning curve
<!-- bite: 1f46a3f9-137b-4090-bc62-b9c47f20ad90 -->

1. **Learning rate**: This is the percentage that remains after each doubling. With an 80% learning rate, the next one takes 80% of the time, so it falls **by** 20%.
2. **Cumulative output**: This is all the units you've made since the beginning, added together.
3. **Scope**: This is everything that the project has agreed to do.
4. **Scope creep**: This is when the project grows little by little, and nobody adds the cost.
5. **Contingency allowance**: This is extra money in the estimate for things that you can't name yet.

## The easy way: count the doublings
<!-- bite: f4fc9423-233d-46cd-a000-40907ec12c32 -->

If the learning rate is 80% and the first unit takes 100 hours:

| Unit | Working | Hours |
| --- | --- | --- |
| 1 | | 100 |
| 2 | 100 × 0.80 | 80 |
| 4 | 80 × 0.80 | 64 |
| 8 | 64 × 0.80 | 51.2 |

![Learning curve on an 80 percent rate with first unit 100 hours: hours per unit fall to 80 at unit 2, 64 at unit 4 and 51.2 at unit 8, following Y equals 100 X to the power minus 0.322, flattening as cumulative output grows](images/ee-21-curve.svg)

Look at the shape. It falls fast, and then it becomes nearly flat.

So for unit 2, 4, 8, 16 and so on, count how many times you doubled, and multiply by the rate that many times.

## Worked example 1: an 85% curve
<!-- bite: 4ba9e66b-3f21-4bfe-91ab-fc30c8efdc6f -->

**The question.** The first unit of a machine takes 400 hours, and the learning rate is 85%. How many hours does unit 16 take?

**The formula.** $\text{Hours} = a \times r^{\,\text{number of doublings}}$

**What we know:** $a$ = 400, $r$ = 0.85. **What we want:** the hours of unit 16 = ?

Count the doublings: 1 → 2 → 4 → 8 → 16. That's **4**.

$$\begin{aligned}
\text{Hours} &= a \times r^4 &&\text{put the values in} \\
\text{Hours} &= 400 \times 0.85^4 &&\text{find the power} \\
\text{Hours} &= 400 \times 0.52201 &&\text{multiply} \\
\text{Hours} &= \mathbf{208.80}
\end{aligned}$$

![An 85 percent learning curve with first unit 400 hours: hours fall to 340 at unit 2, 289 at unit 4, 245.65 at unit 8 and 208.80 at unit 16, each doubling of cumulative output cutting hours to 85 percent of what they were](images/ee-21-doubles85.svg)

**208.8 hours**, about half of the first one.

## The formula for any unit
<!-- bite: c097f9bd-5a2c-42e2-868b-27b1fea906a3 -->

What about unit 10? You can't reach 10 by doubling. For that there is a formula:

$$Y = aX^b, \qquad b = \frac{\log r}{\log 2}$$

1. $Y$ is the hours (or cost) of unit number $X$.
2. $a$ is the hours of the first unit.
3. $r$ is the learning rate as a decimal.
4. $b$ comes out **negative**, because the hours fall.

Don't be afraid of the log. It's a key on your calculator. Type log 0.8, divide by log 2, and you get −0.3219. You don't need to know more than that here.

It's the parametric formula of [[engineering-economics/20-cost-estimation-2|lesson 20]], with a minus power.

## Worked example 2: the tenth unit
<!-- bite: 84df1d7b-a2f5-4426-a30f-98f51ffebdd0 -->

**The question.** The first unit takes 100 hours, and the learning rate is 80%. How many hours does unit 10 take?

**The formulas.** $b = \dfrac{\log r}{\log 2}$, then $Y = aX^b$

**What we know:** $a$ = 100, $r$ = 0.80, $X$ = 10. **What we want:** $Y$ = ?

$$\begin{aligned}
b &= \frac{\log r}{\log 2} &&\text{put the value in} \\
b &= \frac{\log 0.80}{\log 2} &&\text{use the log key} \\
b &= \frac{-0.09691}{0.30103} &&\text{divide} \\
b &= -0.3219
\end{aligned}$$

$$\begin{aligned}
Y &= aX^b &&\text{put the values in} \\
Y &= 100 \times 10^{-0.3219} &&\text{find the power} \\
Y &= 100 \times 0.47654 &&\text{multiply} \\
Y &= \mathbf{47.65}
\end{aligned}$$

![The 80 percent learning curve. Unit 8 takes 51.2 hours, unit 10 takes 47.7 hours and unit 16 takes 41 hours](images/ees-21-tenth.svg)

**About 47.7 hours.** Does it make sense? Unit 8 took 51.2 hours, and unit 16 will take 51.2 × 0.80 = 40.96. Our answer is between them. Good.

## Worked example 3: pricing the whole order
<!-- bite: c3308203-de8e-49cd-88cc-afac2843ad72 -->

**The question.** A workshop must build 4 identical gates. The first takes 50 hours and the learning rate is 90%. Labour costs ₦2,000 an hour. Unit 3 takes 42.31 hours. What is the labour cost of the whole order? What would you say if you forgot about learning?

**The formula.** $\text{Labour cost} = \text{total hours} \times \text{cost of an hour}$

**What we know:** unit 1 = 50 hours, unit 3 = 42.31 hours. **What we want:** the total = ?

1. Unit 2 is one doubling: 50 × 0.90 = 45
2. Unit 4 is two doublings: 45 × 0.90 = 40.5

$$\begin{aligned}
\text{Total hours} &= \text{unit 1} + \text{unit 2} + \text{unit 3} + \text{unit 4} &&\text{put the values in} \\
\text{Total hours} &= 50 + 45 + 42.31 + 40.5 &&\text{add} \\
\text{Total hours} &= 177.81
\end{aligned}$$

$$\begin{aligned}
\text{Labour cost} &= \text{total hours} \times \text{cost of an hour} &&\text{put the values in} \\
\text{Labour cost} &= 177.81 \times 2{,}000 &&\text{multiply} \\
\text{Labour cost} &= \mathbf{355{,}620}
\end{aligned}$$

![Hours for each of the four gates: 50, 45, 42.31 and 40.5. A dashed line at 50 shows what you say if you forget about learning](images/ees-21-gates.svg)

If you forget about learning, you say 4 × 50 = 200 hours, which is 200 × 2,000 = ₦400,000. That is ₦44,380 too much, and your competitor may win the job with that difference.

## What it means for a manager
<!-- bite: 0946b832-5830-4c0d-96b1-d821ef834ec6 -->

Examiners love this part.

1. **Estimating:** don't use the first unit's cost for the whole job.
2. **Pricing:** a firm that has made many units can offer a lower price and still make a profit. Some firms start with a low price on purpose, to sell more and learn faster.
3. **Planning workers:** later units need fewer hours. So you need fewer workers, or you can promise an earlier date.
4. **Competition:** a new competitor starts at the top of the curve, with a higher cost. Your experience protects you.
5. **Make or buy:** if you'll make thousands, learn to make it yourself. If you need three, buy it.
6. **Training:** good training and workers who stay make the learning faster.

## Causes of error in cost estimation
<!-- bite: 1b3fd44b-27c3-41eb-8bc7-0e7914aacde7 -->

Even with good formulas, estimates go wrong. These are the usual five:

1. **Ignoring inflation.** Using last year's price for next year's work.
2. **Too much optimism.** "Rain won't fall. Nobody will be sick."
3. **Poor data.** The old records are incomplete, or for a different kind of project.
4. **Scope creep.** The project grows quietly.
5. **New technology.** Nobody has done it before, so there is nothing to compare with.

Scope creep deserves a closer look, because it always arrives smiling. "Just a small boys' quarters at the back." "Can the kitchen be a little bigger?" "A small borehole, sef."

## Worked example 4: the bungalow that grew
<!-- bite: e8f05737-85b6-44af-9aaa-d2ccc3160f04 -->

**The question.** A bungalow was estimated at ₦85 million. During the work, the client adds a boys' quarters (₦12 million), a bigger kitchen (₦6.5 million) and a borehole (₦3.8 million). What is the final cost, and by what percentage did it pass the estimate?

**The formulas.** $\text{Final cost} = \text{estimate} + \text{additions}$, then $\text{Overrun} = \dfrac{\text{additions}}{\text{estimate}} \times 100$

$$\begin{aligned}
\text{Additions} &= \text{quarters} + \text{kitchen} + \text{borehole} &&\text{put the values in} \\
\text{Additions} &= 12 + 6.5 + 3.8 &&\text{add} \\
\text{Additions} &= 22.3
\end{aligned}$$

$$\begin{aligned}
\text{Final cost} &= \text{estimate} + \text{additions} &&\text{put the values in} \\
\text{Final cost} &= 85 + 22.3 &&\text{add} \\
\text{Final cost} &= \mathbf{107.3}
\end{aligned}$$

$$\begin{aligned}
\text{Overrun} &= \frac{\text{additions}}{\text{estimate}} \times 100 &&\text{put the values in} \\
\text{Overrun} &= \frac{22.3}{85} \times 100 &&\text{divide, then multiply} \\
\text{Overrun} &= \mathbf{26.2\%}
\end{aligned}$$

![Scope creep on a bungalow budget: the estimated 85 million naira house grows by a boys quarters at 12 million, a bigger kitchen at 6.5 million and a borehole at 3.8 million, reaching 107.3 million naira, a 26.2 percent overrun from additions nobody estimated](images/ee-21-scope.svg)

**₦107.3 million**, which is 26.2% more. No single addition looked dangerous. So each time the client says "just", stop, price it, and get a signature.

## Best practices
<!-- bite: 7e99b592-2d20-4ad9-ac8b-0baec9a606b4 -->

1. **Use more than one technique,** and compare the answers. If they're far apart, find out why.
2. **Update the estimate** as the design becomes clearer.
3. **Write down where every number came from,** and every change you made to it.
4. **Add a contingency allowance,** such as 10%, for the things you can't name yet.
5. **Test it.** Ask what happens if a number is wrong. That's [[engineering-economics/25-sensitivity-analysis|sensitivity analysis]].
6. **Control the scope.** No addition without a price.

## Common pitfalls
<!-- bite: 4e44b7a4-388c-4e17-895f-7b207b141a33 -->

1. **Multiplying by the rate for every unit.** The rate is for every **doubling**.
2. **Reading 80% as "falls by 80%".** It falls **to** 80%, so it falls by 20%.
3. **Losing the minus in $b$.** If your hours go up, this is what happened.
4. **Multiplying the hours of the last unit by the number of units.** Each unit has its own hours, so add them.
5. **Treating contingency as free money.** It's for surprises, not for the bigger kitchen.
6. **Expecting the curve to fall forever.** It becomes nearly flat.

## Limits: when the learning stops
<!-- bite: 9bece21c-85e7-4ef6-bcf9-d56af63f11a7 -->

1. **It becomes flat.** Paint still needs its time to dry, however clever you are.
2. **The work must stay the same.** Change the design, and you start learning again.
3. **The workers must stay.** If they leave, the experience leaves with them.
4. **The learning rate is a guess.** An 80% rate and a 90% rate give very different prices. Test both before you sign.
5. **Machines don't learn.** If a machine does most of the work, the curve is nearly flat from the start.

## Check your understanding
<!-- bite: 4e7a8558-6b2a-4fa1-a575-03509f56c2e0 -->

Try each one before you open the answer.

1. <!-- q: exact id="d1031a05" answer="162" -->
   The first unit of a new pump takes 200 labour hours, and production follows a 90% learning curve. How many hours does the 4th unit take?

   <details><summary>Answer</summary>

   Output doubles twice from unit 1 to unit 4, so 200 × 0.9 × 0.9 = 162 hours.

   </details>

2. <!-- q: exact id="0864f294" answer="145.8" sigfigs="4" -->
   The first unit of a new pump takes 200 labour hours, and production follows a 90% learning curve. How many hours does the 8th unit take?

   <details><summary>Answer</summary>

   Three doublings (1 → 2 → 4 → 8): 200 × 0.9³ = 200 × 0.729 = 145.8 hours.

   </details>

3. <!-- q: gap id="895d4fdc" answers="20" -->
   Fill in the gap. An 80% learning curve means labour hours fall by ___% each time cumulative output doubles.

   <details><summary>Answer</summary>

   20%. Each doubling, the unit cost is 80% of what it was.

   </details>

4. <!-- q: mcq id="b67854aa" -->
   A client keeps adding small extra features to a building after the budget was agreed, and none of them were costed. Which cause of estimation error is this?

   - [ ] Over-optimism bias
   - [ ] Poor data quality
   - [x] Scope creep
   - [ ] Technological uncertainty

   <details><summary>Answer</summary>

   Scope creep: the project quietly grows beyond what was planned and costed.

   </details>

5. <!-- q: mcq id="950e5b96" -->
   A firm has made 5,000 aircraft parts and is far down its learning curve. A new rival has made 200. What does the learning curve suggest?

   - [x] The experienced firm can bid lower and still make a profit
   - [ ] The new rival has lower unit cost because its workers are fresh
   - [ ] Both firms have the same unit cost, because the product is the same

   <details><summary>Answer</summary>

   The experienced firm is further down the curve, so its unit cost is lower and it can bid lower and still profit. This is why market share is a barrier to new competitors.

   </details>

6. <!-- q: open id="950e5b97" -->
   Write a short note on learning curve theory and its managerial implications. (A 2.5-mark short note in the 2025/2026 exam.)

   <details><summary>Answer</summary>

   The learning curve says cost (or labour hours) per unit falls as cumulative output grows, because workers learn the job: Y = aX^b with b negative. On an 80% curve, the unit cost falls to 80% each time cumulative output doubles. It is used in manufacturing, defence and aircraft production. For managers: estimate later units with the curve, not the first unit's cost; a firm further down the curve can bid lower and still profit; fewer labour hours are needed as production continues; more market share means lower unit cost, a barrier to competitors; it helps make-or-buy decisions; and training and stable crews speed up learning. Its limits: it flattens after many units, assumes no big change in product or process, and the learning rate is only an estimate.

   </details>

## Check your understanding: worked problems
<!-- bite: 21588eec-5f14-4b68-9bb1-e6fa4d510689 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="42cc6149" answer="184.24" sigfigs="4" tolerance="0.1" -->
   The first unit of a new pump takes 300 labour hours, and production follows an 85% learning curve. How many hours does the 8th unit take?

   <details><summary>Answer</summary>

   Three doublings (1 → 2 → 4 → 8): $300 \times 0.85^3 = 300 \times 0.614125 = \mathbf{184.24}$ hours.

   </details>

2. <!-- q: exact id="adf88464" answer="57.18" sigfigs="3" tolerance="0.1" -->
   The first unit takes 120 labour hours on an 80% learning curve. Using $Y = aX^{b}$ with $b = \frac{\log 0.8}{\log 2}$, how many hours does the 10th unit take?

   <details><summary>Answer</summary>

   $b = -0.3219$, so $Y = 120 \times 10^{-0.3219} \approx \mathbf{57.18}$ hours.

   </details>

3. <!-- q: exact id="21388ebd" answer="29.49" sigfigs="3" tolerance="0.05" -->
   The first unit takes 90 labour hours on an 80% learning curve. How many hours does the 32nd unit take?

   <details><summary>Answer</summary>

   Five doublings (1 → 2 → 4 → 8 → 16 → 32): $90 \times 0.8^5 = 90 \times 0.32768 = \mathbf{29.49}$ hours.

   </details>

## Before moving on
<!-- bite: a6b95867-88e2-4cd1-a10f-14d864999e4f -->

You can find the time of any unit on a learning curve, and you know what makes estimates fail. If you can explain why the word "just" is expensive, move on.

**Next:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]]. Even the best estimate is a guess about the future, and the future has its own plans. How do we deal with that?

## Related
<!-- bite: 4b56ea3a-2cdf-4949-9b13-7e2f6d7878a3 -->

- [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]]: formulas, plant size and detailed estimates.
- [[engineering-economics/38-projects-2|Projects 2]]: the documents that stop scope creep.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 690176f3-e57a-4ccc-be3b-7aed9f131db7 -->

Part 3 of 3 on cost estimation.

**Level:** Beginner.

**Covers:** the learning curve by doublings and by formula, what it means for managers, the causes of error, scope creep and best practices, with four worked examples.

**Source:** the author's own GEG 501 note, sections 8 and 14.2. What the curve means for managers is general knowledge, not from the lecture materials. The amounts are made-up numbers.
