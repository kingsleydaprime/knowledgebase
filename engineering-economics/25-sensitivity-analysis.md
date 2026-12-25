---
id: cadce37d-e138-480c-8afc-f41c268b5cb5
---

# Sensitivity Analysis

**Some of your guesses can be very wrong and change nothing, while others only need to be a little wrong to spoil everything.**

## Before you start
<!-- bite: 1ed0a280-72e0-4bb5-ad41-5d81bb3dc1f0 -->

You should know present worth from [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], because we use its bread oven again. We also use the internal rate of return (IRR) from [[engineering-economics/13-comparing-alternatives-3|Comparing Alternatives 3]] once.

By the end of this lesson you can:

1. do a sensitivity analysis, one guess at a time;
2. find the switching value, where your yes becomes a no;
3. read a spider diagram;
4. change several guesses together with a scenario analysis;
5. give the advantages and limits of both.

## What sensitivity analysis is
<!-- bite: 16926caf-0439-42aa-a7b0-2ccfab1f6b22 -->

Remember the baker's oven? The present worth said yes, buy it. But look at what we used to get that yes: the price, the money it brings each year, how long it lasts, the interest rate. Nobody has seen the future, so all of them are guesses.

So ask a simple question about each guess: **what if this one is wrong?** Change it a little, find the present worth again, and see if your yes is still a yes.

> **Sensitivity analysis is the study of how much a project's result changes when one of its estimates changes and the others stay the same.**

An **estimate** is a careful guess. The **result** is usually the present worth (PW), but it can also be the annual worth or the IRR. If a small change in one estimate moves the result a lot, we say the result is **sensitive** to it.

And you don't need any probabilities. That makes it the easiest way to test a risky decision.

## Think of it like this
<!-- bite: f7aabb46-f261-4b80-ba33-64f7d4683760 -->

You are cooking a pot of jollof rice. If you add a little extra onion, nobody will notice. But a little extra salt, and nobody can eat it.

So where will you be careful? You don't measure the onion. You measure the salt!

Sensitivity analysis looks for the salt in your project.

**Where the picture stops working.** You control the salt, because it's in your hand. Nobody controls the price of diesel. All you can do is find out which guess is the dangerous one, and check it well before you spend the money.

## Terms used in sensitivity analysis
<!-- bite: 69b7ae6d-de70-4fea-a1e4-5edd37d94c27 -->

1. **Base case**: This is the result when you use your best guesses, before you change anything.
2. **Switching value**: This is also known as the **break-even value**. This is the value of one estimate that makes the present worth exactly zero. Cross it, and your decision changes.
3. **Spider diagram**: This is one graph with a line for each estimate. It shows how the present worth moves as each one changes.
4. **Scenario**: This is a story about the future in which several estimates change together, such as "prices go up and customers stop buying".

## The steps
<!-- bite: e35d22dd-6c80-40f9-bc00-3dd0d66bafb7 -->

1. Find the **base case**: the present worth with your best guesses.
2. Choose **one** estimate. Change it by some percentages, such as −20% and +20%. Leave the others alone.
3. Find the present worth again each time.
4. Put the first value back, then do the same for the next estimate.
5. See which estimate moves the present worth most.
6. Find the **switching value** of the important ones.

## Worked example 1: what if the oven brings less money?
<!-- bite: fdaef46f-3c23-4120-a020-7d28ae926ecc -->

**The question.** The oven costs ₦2,500,000 and lasts 5 years. It brings ₦700,000 a year, and she can sell it for ₦300,000 at the end. The MARR is 12%. Find the present worth, then find it again if the yearly money is 20% lower and 20% higher.

**The formula.** $PW = A \times (P/A, 12\%, 5) + SV \times (P/F, 12\%, 5) - \text{cost}$

**What we know:** $A$ = ₦700,000, $SV$ = ₦300,000, cost = ₦2,500,000, $(P/A)$ = 3.6048 and $(P/F)$ = 0.5674. **What we want:** three present worths = ?

**The base case:**

$$\begin{aligned}
PW &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 700{,}000 \times 3.6048 + 300{,}000 \times 0.5674 - 2{,}500{,}000 &&\text{multiply} \\
PW &= 2{,}523{,}360 + 170{,}220 - 2{,}500{,}000 &&\text{add} \\
PW &= 2{,}693{,}580 - 2{,}500{,}000 &&\text{subtract} \\
PW &= \mathbf{193{,}580}
\end{aligned}$$

**The other two.** 20% of ₦700,000 is ₦140,000. So the yearly money becomes ₦560,000 or ₦840,000. Only the first part of the sum changes:

| Yearly money | $A$ × 3.6048 | Add 170,220 | Subtract 2,500,000 | Decision |
| --- | --- | --- | --- | --- |
| ₦560,000 (−20%) | 2,018,688 | 2,188,908 | **−311,092** | reject |
| ₦700,000 (our guess) | 2,523,360 | 2,693,580 | **193,580** | accept |
| ₦840,000 (+20%) | 3,028,032 | 3,198,252 | **698,252** | accept |

![Present worth of the oven against the money it brings each year. At 560,000 naira it is about 311,000 below zero, at 700,000 it is about 194,000 above zero, at 840,000 it is about 698,000 above zero. It crosses zero at about 646,000](images/ees-25-money-line.svg)

If customers buy 20% less bread, the oven is a bad buy. So the yes was not as strong as it looked.

## How wrong can it be?
<!-- bite: 9297f573-f8e3-433a-84a5-556c1be63eae -->

20% less money is too much. But what about 5% less? Or 10%? Don't keep trying numbers one after the other. Ask for the exact point where the yes becomes a no.

At that point the present worth is zero. So:

1. write the present worth formula;
2. put $PW = 0$;
3. solve for the one estimate you are checking.

> **The switching value of an estimate is the value that makes the present worth zero while all the other estimates stay the same.**

Then find how far it is from your guess, as a percentage. A small percentage means danger, because a small mistake is enough to cross it.

## Worked example 2: the two switching values that matter
<!-- bite: a0ccafc7-ff4f-413f-912a-83c56884b616 -->

**The question.** The oven costs ₦2,500,000, brings ₦700,000 a year for 5 years and sells for ₦300,000 at the end. The MARR is 12%. Find the switching value of (a) the yearly money and (b) the price of the oven.

**The formula.** $0 = A \times (P/A) + SV \times (P/F) - \text{cost}$

**What we know:** $(P/A)$ = 3.6048, and $SV \times (P/F)$ = ₦170,220. **What we want:** (a) $A$ = ? and (b) cost = ?

**(a) The yearly money.**

$$\begin{aligned}
0 &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
0 &= A \times 3.6048 + 170{,}220 - 2{,}500{,}000 &&\text{subtract} \\
0 &= A \times 3.6048 - 2{,}329{,}780 &&\text{add 2,329,780 to both sides} \\
2{,}329{,}780 &= A \times 3.6048 &&\text{divide both sides by 3.6048} \\
A &= \mathbf{646{,}299}
\end{aligned}$$

$$\begin{aligned}
\text{Fall} &= \frac{\text{guess} - \text{switching value}}{\text{guess}} \times 100 &&\text{put the values in} \\
\text{Fall} &= \frac{700{,}000 - 646{,}299}{700{,}000} \times 100 &&\text{subtract} \\
\text{Fall} &= \frac{53{,}701}{700{,}000} \times 100 &&\text{divide, then multiply} \\
\text{Fall} &= \mathbf{7.67\%}
\end{aligned}$$

**(b) The price.**

$$\begin{aligned}
0 &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
0 &= 2{,}523{,}360 + 170{,}220 - \text{cost} &&\text{add} \\
0 &= 2{,}693{,}580 - \text{cost} &&\text{add the cost to both sides} \\
\text{cost} &= \mathbf{2{,}693{,}580}
\end{aligned}$$

$$\begin{aligned}
\text{Rise} &= \frac{\text{switching value} - \text{guess}}{\text{guess}} \times 100 &&\text{put the values in} \\
\text{Rise} &= \frac{2{,}693{,}580 - 2{,}500{,}000}{2{,}500{,}000} \times 100 &&\text{subtract} \\
\text{Rise} &= \frac{193{,}580}{2{,}500{,}000} \times 100 &&\text{divide, then multiply} \\
\text{Rise} &= \mathbf{7.74\%}
\end{aligned}$$

So if the oven brings less than **₦646,299** a year, or costs more than **₦2,693,580**, she should not buy it. Both are less than 8% away from her guesses.

## Worked example 3: the salvage value and the interest rate
<!-- bite: 67ff8460-624e-404e-ba2d-72a36b1e1eab -->

**The question.** For the same oven, how wrong can (a) the salvage value and (b) the interest rate be?

**(a) The salvage value.** Take the worst thing that can happen: nobody buys the old oven, so $SV$ = 0.

$$\begin{aligned}
PW &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 700{,}000 \times 3.6048 + 0 \times 0.5674 - 2{,}500{,}000 &&\text{multiply} \\
PW &= 2{,}523{,}360 + 0 - 2{,}500{,}000 &&\text{subtract} \\
PW &= \mathbf{23{,}360}
\end{aligned}$$

It is still above zero. So even if she gets **nothing** for the old oven, she should buy it. The salvage value can't change this decision.

**(b) The interest rate.** Which rate makes the present worth zero? You already know its name: it's the IRR. In [[engineering-economics/13-comparing-alternatives-3|lesson 13]] we found 14.93%.

$$\begin{aligned}
\text{Rise} &= \frac{\text{IRR} - \text{MARR}}{\text{MARR}} \times 100 &&\text{put the values in} \\
\text{Rise} &= \frac{14.93 - 12}{12} \times 100 &&\text{subtract} \\
\text{Rise} &= \frac{2.93}{12} \times 100 &&\text{divide, then multiply} \\
\text{Rise} &= \mathbf{24.42\%}
\end{aligned}$$

The rate can go up by about 24% of itself, from 12% to 14.93%.

![How far each guess can go wrong before the oven becomes a bad buy. Yearly money: down 7.7 percent. Price of the oven: up 7.7 percent. Interest rate: up 24.4 percent. Salvage value: even losing all of it does not change the answer](images/ees-25-room.svg)

So now she knows where the salt is: the yearly money and the price. She should ask the seller for a fixed price, and count her customers again.

## The spider diagram
<!-- bite: 4c3dcd62-d560-4a8e-9ee1-e5639195762c -->

You can put all of this in one picture. Draw the present worth going up, and the change in the guess going across. Then draw one line for each estimate.

![Spider diagram of the oven. All four lines meet at our guess, about 194 thousand naira. The yearly money line is the steepest and rises. The price line is nearly as steep and falls. The interest rate line falls gently and stays above zero. The salvage value line is nearly flat](images/ees-25-spider.svg)

It looks like a spider with its legs spread out. That is where the name comes from. Read it like this:

1. **All the lines meet at one point.** That point is the base case, where nothing has changed.
2. **The steeper the line, the more sensitive.** The yearly money and the price are the steepest. The salvage value is almost flat.
3. **Which way it goes tells you what is good.** More yearly money is good, so its line goes up. A higher price is bad, so its line goes down.
4. **Where a line crosses zero is its switching value.** The yearly money crosses near −8%, and the price near +8%.

But a steep line does not mean the change will happen. It only means that **if** it happens, it will hurt.

## Worked example 4: what if the oven dies early?
<!-- bite: 99af8e21-5199-46de-85fc-d4d111734fbd -->

**The question.** The oven costs ₦2,500,000 and brings ₦700,000 a year. The MARR is 12%. We guessed it lasts 5 years, but it may last only 4, and still sell for ₦300,000. Is it still a good buy?

**The formula.** $PW = A \times (P/A, 12\%, 4) + SV \times (P/F, 12\%, 4) - \text{cost}$

**What we know:** for 4 years, $(P/A)$ = 3.0373 and $(P/F)$ = 0.6355. **What we want:** $PW$ = ?

$$\begin{aligned}
PW &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 700{,}000 \times 3.0373 + 300{,}000 \times 0.6355 - 2{,}500{,}000 &&\text{multiply} \\
PW &= 2{,}126{,}110 + 190{,}650 - 2{,}500{,}000 &&\text{add} \\
PW &= 2{,}316{,}760 - 2{,}500{,}000 &&\text{subtract} \\
PW &= \mathbf{-183{,}240}
\end{aligned}$$

**No.** One year less, and the yes becomes a no.

Notice what we changed. When the life changes, **both factors change**, because both have the 4 inside. Many people change only one of them.

## Scenario analysis
<!-- bite: 026ec5fd-0285-454a-bf1f-14af57d9b2ef -->

Until now, only one guess was wrong at a time. But trouble likes to bring friends. When fuel becomes expensive, the oven costs more to bring from Lagos, **and** customers have less money for bread.

So tell a full story, and change everything that belongs to it.

> **Scenario analysis finds the result of a project when several estimates change together, usually in a worst case, a base case and a best case.**

1. **Worst case**: the bad things happen together.
2. **Base case**: your best guesses.
3. **Best case**: the good things happen together.

If even the worst case is above zero, relax. If only the best case is above zero, run!

## Worked example 5: three stories about one oven
<!-- bite: acc42926-adab-46e7-a7bc-8ac242406b6f -->

**The question.** The oven costs ₦2,500,000, brings ₦700,000 a year for 5 years and sells for ₦300,000. The MARR is 12%. In the worst case the yearly money is 10% lower and the price is 10% higher. In the best case it's the other way round. Find the present worth of each.

**The formula.** $PW = A \times (P/A, 12\%, 5) + SV \times (P/F, 12\%, 5) - \text{cost}$

**What we know:** 10% of ₦700,000 is ₦70,000, and 10% of ₦2,500,000 is ₦250,000. **What we want:** the worst and the best $PW$ = ?

**Worst case:** $A$ = 700,000 − 70,000 = 630,000, and cost = 2,500,000 + 250,000 = 2,750,000.

$$\begin{aligned}
PW &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 630{,}000 \times 3.6048 + 170{,}220 - 2{,}750{,}000 &&\text{multiply} \\
PW &= 2{,}271{,}024 + 170{,}220 - 2{,}750{,}000 &&\text{add} \\
PW &= 2{,}441{,}244 - 2{,}750{,}000 &&\text{subtract} \\
PW &= \mathbf{-308{,}756}
\end{aligned}$$

**Best case:** $A$ = 700,000 + 70,000 = 770,000, and cost = 2,500,000 − 250,000 = 2,250,000.

$$\begin{aligned}
PW &= A \times (P/A) + SV \times (P/F) - \text{cost} &&\text{put the values in} \\
PW &= 770{,}000 \times 3.6048 + 170{,}220 - 2{,}250{,}000 &&\text{multiply} \\
PW &= 2{,}775{,}696 + 170{,}220 - 2{,}250{,}000 &&\text{add} \\
PW &= 2{,}945{,}916 - 2{,}250{,}000 &&\text{subtract} \\
PW &= \mathbf{695{,}916}
\end{aligned}$$

![Present worth of the oven in three scenarios: 308,756 naira below zero in the worst case, 193,580 above zero in the base case and 695,916 above zero in the best case](images/ees-25-three-stories.svg)

She can lose about ₦309,000 or gain about ₦696,000. Now she can decide with her eyes open.

## Advantages and limits
<!-- bite: f239c4d1-63b4-41ed-819d-3a151dab2c01 -->

**Advantages:**

1. It is simple, and it needs no probabilities.
2. It shows which guesses matter, so you know where to spend time getting better numbers.
3. It shows how strong your yes is, not only that it's a yes.
4. The person who gives you the money can see the danger before they sign.

**Limits:**

1. It changes one guess at a time, but in real life they move together. (Scenario analysis helps here.)
2. It doesn't say how likely a change is.
3. Somebody chose the −20% and +20%. They are not a law, and a real change can be bigger.
4. It shows you the problem. It doesn't tell you what to do about it.

**Which guesses are usually the weakest?** How much you will sell, the selling price, the tax rate and inflation. They are hard to know, and they move the result a lot. The price of the machine is easier: ask the seller.

## Common pitfalls
<!-- bite: 30efa6fe-103e-409c-8c51-46a86219ee11 -->

1. **Changing two guesses at once and calling it sensitivity analysis.** Then you can't tell which one did it. Two or more together is scenario analysis.
2. **Forgetting to put the first value back.** Every change starts from the base case, not from the last change.
3. **Thinking a steep line means it will probably happen.** Steep means "it hurts if it happens". It says nothing about the chance.
4. **Stopping at −20% and +20%.** The yes can die at −8%, hidden between your numbers. So always find the switching value.
5. **Changing only one factor when the life changes.** $(P/A)$ and $(P/F)$ both use the number of years.
6. **Dividing by the switching value.** The percentage is always out of your own guess.

## Check your understanding
<!-- bite: 028ecba1-7389-4824-b742-c656e926acc9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="010fb6e0" -->
   On a spider diagram, the line for "selling price" is the steepest and the line for "maintenance cost" is almost flat. What does this tell you?

   - [x] The decision is most sensitive to selling price, so it must be estimated most carefully
   - [ ] Maintenance cost is the most important variable
   - [ ] Selling price is the most likely to change
   - [ ] The project should be rejected

   <details><summary>Answer</summary>

   The steepest line is the most sensitive variable. A small error in selling price moves the PW a lot. The diagram doesn't say how likely a change is.

   </details>

2. <!-- q: mcq id="a2ac4af8" -->
   How does scenario analysis differ from sensitivity analysis?

   - [ ] It uses probabilities for every variable
   - [x] It changes several variables together, as best, base and worst cases
   - [ ] It only changes the interest rate
   - [ ] It needs no base case

   <details><summary>Answer</summary>

   Scenario analysis changes several variables together. Sensitivity analysis changes one at a time.

   </details>

3. <!-- q: mcq id="01290b9b" -->
   You test five guesses one at a time. The switching values are: selling price −3%, sales −9%, first cost +15%, salvage value never, repairs +60%. Which guess should you check first?

   - [x] The selling price
   - [ ] The first cost
   - [ ] The repairs
   - [ ] The salvage value

   <details><summary>Answer</summary>

   The selling price. It only has to be 3% wrong before the decision changes. Repairs can go up by 60% first, so they are safe.

   </details>

4. <!-- q: open id="6e38e15b" -->
   Write a short note on sensitivity analysis in engineering economics. (5 marks)

   <details><summary>Answer</summary>

   Sensitivity analysis studies how much a project's result, such as its present worth, changes when one estimate changes and the others stay the same.

   **Steps:** find the base case with the best estimates; change one estimate at a time, such as by −20% and +20%; find the present worth again; see which estimate moves it most; and find the switching value, where the present worth is zero and the decision changes. The results go in a table or a spider diagram, where the steepest line is the most sensitive estimate.

   **Advantages:** it is simple, needs no probabilities, and shows which estimates need better data.

   **Limits:** it changes one estimate at a time although they move together in real life, it doesn't say how likely a change is, and the percentages are chosen by a person. Scenario analysis changes several estimates together.

   </details>

## Check your understanding: worked problems
<!-- bite: 079f9fe3-b2d9-454c-b8fa-54e39018f06d -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="c6199c0f" answer="4.072" sigfigs="3" tolerance="0.02" -->
   A project costs ₦50 million and returns ₦15 million a year for 5 years. The MARR is 12%, so $(P/A, 12\%, 5)$ = 3.6048. What is its base-case present worth, in millions of naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   PW &= A \times (P/A) - \text{cost} &&\text{put the values in} \\
   PW &= 15 \times 3.6048 - 50 &&\text{multiply} \\
   PW &= 54.072 - 50 &&\text{subtract} \\
   PW &= \mathbf{4.072}
   \end{aligned}$$

   It is above zero, so accept.

   </details>

2. <!-- q: exact id="7f42ac42" answer="13.870" sigfigs="3" tolerance="0.02" -->
   A project costs ₦50 million and returns an equal benefit each year for 5 years. The MARR is 12%, so $(P/A, 12\%, 5)$ = 3.6048. What is the switching value of the yearly benefit, in millions of naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   0 &= A \times (P/A) - \text{cost} &&\text{put the values in} \\
   0 &= A \times 3.6048 - 50 &&\text{add 50 to both sides} \\
   50 &= A \times 3.6048 &&\text{divide both sides by 3.6048} \\
   A &= \mathbf{13.870}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="f4d3543f" answer="7.533" sigfigs="2" tolerance="0.1" accept="7.5%|7.53%|7.5" -->
   You expect ₦15 million a year from a project. The switching value is ₦13.87 million a year. By what percentage can the yearly benefit fall before you should reject the project?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Fall} &= \frac{\text{guess} - \text{switching value}}{\text{guess}} \times 100 &&\text{put the values in} \\
   \text{Fall} &= \frac{15 - 13.87}{15} \times 100 &&\text{subtract} \\
   \text{Fall} &= \frac{1.13}{15} \times 100 &&\text{divide, then multiply} \\
   \text{Fall} &= \mathbf{7.53\%}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="f08893b3" answer="14.77" sigfigs="3" tolerance="0.05" -->
   A borehole costs ₦80 million and earns ₦25 million a year for 5 years. The MARR is 10%, so $(P/A, 10\%, 5)$ = 3.7908. What is its present worth, in millions of naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   PW &= A \times (P/A) - \text{cost} &&\text{put the values in} \\
   PW &= 25 \times 3.7908 - 80 &&\text{multiply} \\
   PW &= 94.77 - 80 &&\text{subtract} \\
   PW &= \mathbf{14.77}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="9008c713" answer="94.77" sigfigs="3" tolerance="0.05" -->
   A borehole earns ₦25 million a year for 5 years. The MARR is 10%, so $(P/A, 10\%, 5)$ = 3.7908. What is the highest price you can pay for it before the present worth goes below zero, in millions of naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   0 &= A \times (P/A) - \text{cost} &&\text{put the values in} \\
   0 &= 25 \times 3.7908 - \text{cost} &&\text{multiply} \\
   0 &= 94.77 - \text{cost} &&\text{add the cost to both sides} \\
   \text{cost} &= \mathbf{94.77}
   \end{aligned}$$

   </details>

6. <!-- q: exact id="eb6b48c2" answer="-15.002" sigfigs="3" tolerance="0.05" accept="-15|−15" -->
   In the worst case, a borehole costs ₦88 million (10% more than planned) and earns only ₦20 million a year (20% less than planned) for 5 years, and the interest rate goes up to 11.5%. With $(P/A, 11.5\%, 5)$ = 3.6499, what is the present worth, in millions of naira? (Write a minus sign if it is below zero.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   PW &= A \times (P/A) - \text{cost} &&\text{put the values in} \\
   PW &= 20 \times 3.6499 - 88 &&\text{multiply} \\
   PW &= 72.998 - 88 &&\text{subtract} \\
   PW &= \mathbf{-15.002}
   \end{aligned}$$

   </details>

## Before moving on
<!-- bite: 3cf05a2d-3529-4d12-95fd-308a580cd3e2 -->

You can test a decision one guess at a time, find the value that changes it, and tell a worst-case story. If you can explain why the baker should worry about her customers and not about the salvage value, move on.

**Next:** [[engineering-economics/26-break-even-analysis-1|Break-Even Analysis 1]]. We found the yearly money that makes the present worth zero. Now ask the same thing about a shop: how many must you sell before you stop losing money?

## Related
<!-- bite: a5862323-9896-43cd-a41d-e1c6a349fcb7 -->

- [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]]: the kinds of trouble that make your guesses wrong.
- [[engineering-economics/24-risk-and-uncertainty-3|Risk and Uncertainty 3]]: what to do when you know the chance of each story.
- [[engineering-economics/41-software-for-engineering-economics|Software for Engineering Economics]]: a spreadsheet does all these changes for you in seconds.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 334eccc1-a38b-4369-b3d2-6c24a5f4f7a8 -->

**Level:** Beginner.

**Covers:** the steps of a sensitivity analysis, switching values, the spider diagram, scenario analysis, and the advantages and limits, with five worked examples on the bread oven.

**Source:** the author's own GEG 501 note, sections 14.1 and 14.5. The amounts are made-up numbers.
