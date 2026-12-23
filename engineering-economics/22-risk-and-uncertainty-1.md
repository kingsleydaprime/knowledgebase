---
id: cb0a731d-2193-4d50-8232-31a666b1f535
---

# Risk and Uncertainty 1: What They Are and the Five Categories

**Not knowing what will happen is one problem. Not knowing the chances is a bigger one.**

## Before you start
<!-- bite: 085b5777-58e1-4a23-946e-fc8440611a9b -->

You should have read [[engineering-economics/11-comparing-alternatives-1|Comparing Alternatives 1]], because the last example uses present worth.

By the end of this lesson you can:

1. say what risk is and what uncertainty is, and tell them apart;
2. find a probability from records;
3. sort a decision into certainty, risk or uncertainty;
4. name the five categories of risk, and find what a risk costs in naira.

## What risk and uncertainty are
<!-- bite: ba991fe9-4364-4fc1-ba5f-ad6cc14301e7 -->

I have a bag with 3 red balls and 7 blue balls. Close your eyes and pick one. If it is red, you win ₦1,000. Will you win? You don't know. But you know your chance: 3 out of 10.

Now take my second bag. It has red and blue balls too, but I won't tell you how many. Will you win? You don't know. What is your chance? You don't know that either!

The first bag is risk. The second bag is uncertainty.

> **Risk is a situation where the outcome is unknown, but the probability of each outcome is known or can be estimated.**
>
> **Uncertainty is a situation where the outcome is unknown, and the probabilities are unknown too.**

The **outcome** is what happens in the end. The **probability** is how likely it is. **Estimated** means worked out from what you have seen before.

## Seeing the two bags
<!-- bite: 851b1d49-1fb7-4a8a-a89d-673cdb027275 -->

![Two bags. The first shows 3 red balls and 7 blue balls, so the chance of red is 3 out of 10. The second is closed, so the chance of red is unknown.](images/ecn451-two-bags.svg)

In both bags, you can't say which ball will come out. The only difference is what you know about the chances.

So when someone says "this project is risky", ask one question: *do we know the chances?*

## Think of it like this
<!-- bite: a79292f1-555f-4357-9820-f87e1c901623 -->

You drive to work in Lagos every morning. In your last 100 trips, 20 took more than two hours. Will you be late tomorrow? You don't know, but the chance is about 20 out of 100. That is risk.

Then your company sends you to a town you have never seen. How long will that drive take? You have no trips to count. That is uncertainty.

**Where this picture stops working.** You drive to work again and again. You build most projects only once. So the records often come from other people's projects, and theirs may not be like yours.

## Terms used in risk and uncertainty
<!-- bite: 4d750848-1a57-4a19-be19-94ac49592164 -->

1. **Outcome**: This is one thing that can happen, such as *the generator breaks down*.
2. **Probability**: This is a number from 0 to 1 that says how likely an outcome is. 0 means never, and 1 means always.
3. **Certainty**: This is when you know what will happen.
4. **Records**: These are what you wrote down about the past, such as the years a machine broke down.
5. **Subjective probability**: This is a probability that comes from a person's judgement, not from records.
6. **Partial ignorance**: This is uncertainty where you can still give a subjective probability.
7. **Complete ignorance**: This is uncertainty where you can't even guess the chances.

*Ignorance* is not an insult here. It only means *not knowing*.

## Getting a probability from records
<!-- bite: 0bf56a99-5b7e-460d-866a-bbb7e1788812 -->

With the bag, you counted the balls. With a machine, you count the past:

$$\text{Probability} = \frac{\text{number of times it happened}}{\text{number of times you checked}}$$

The answer is a decimal. Multiply it by 100 to read it as a percentage.

Something either happens or it does not, so the two chances add up to 1:

$$\text{Probability that it does not happen} = 1 - \text{probability that it happens}$$

That is all "can be estimated" means in the definition of risk. Somebody kept records, and you counted.

## Worked example 1: will the generator break down?
<!-- bite: ef8d9f13-0eff-47eb-acfc-f13c9fd0f8c8 -->

**The question.** A hospital has 20 years of records for its generator. It broke down in 3 of those years. (a) What is the probability that it breaks down this year? (b) What is the probability that it does not?

**The formula.** $\text{Probability} = \dfrac{\text{times it happened}}{\text{times you checked}}$

**What we know:** it happened 3 times, and we checked 20 years. **What we want:** the two probabilities = ?

$$\begin{aligned}
\text{(a)}\quad \text{Probability} &= \frac{3}{20} &&\text{put the values in} \\
\text{Probability} &= \mathbf{0.15} = 15\% &&\text{it breaks down} \\
\text{(b)}\quad \text{Probability} &= 1 - 0.15 = \mathbf{0.85} &&\text{it does not}
\end{aligned}$$

![Twenty squares, one for each year. Three are red, the years the generator broke down. 3 out of 20 is 15 percent.](images/ecn451-breakdown-years.svg)

Nobody knows if it will break down **this** year. But we know the chance, so this is risk.

## Certainty, risk and uncertainty
<!-- bite: 36960a22-ef17-4240-8379-efa5f2aa1270 -->

Every decision is made under one of three conditions:

| Condition | Do you know what will happen? | Do you know the chances? |
| --- | --- | --- |
| **Certainty** | Yes | You don't need them |
| **Risk** | No | Yes |
| **Uncertainty** | No | No |

Certainty is rare. A signed contract that pays you ₦500,000 next month is close to it.

Look back at your present worth sums. You wrote "₦700,000 a year for 5 years" as if it was certain. It was only an estimate! We did it to keep the sums simple.

## Two kinds of not knowing the chances
<!-- bite: 2ae41d84-3767-445b-800d-403e12a8c819 -->

Suppose there are no records. You still have to decide, so ask: can anybody give an honest guess?

1. **Partial ignorance.** Yes. An experienced baker says, "I think there is a 60% chance that people will like this bread." The 60% is a **subjective probability**. Now you have a number, so you can work as if it was risk.
2. **Complete ignorance.** No. Nobody can give even a guess. Then you need special decision rules that work without any probability.

The rules for each one come later. With probabilities you use the expected value, in [[engineering-economics/23-risk-and-uncertainty-2|Risk and Uncertainty 2]]. Without them you use rules such as maximin and maximax, in [[engineering-economics/24-risk-and-uncertainty-3|Risk and Uncertainty 3]].

## Worked example 2: sort four decisions
<!-- bite: d4b548b3-b7fd-47e8-87e7-c69159572e1b -->

**The question.** Which condition is each one?

![Three questions in order. Do you know what will happen? Yes: certainty. No: do you have records to count? Yes: risk. No: can anyone give an honest guess of the chances? Yes: partial ignorance, work as if it was risk. No: complete ignorance, use special rules.](images/ecn451-which-condition.svg)

| Decision | Follow the questions | Answer |
| --- | --- | --- |
| A bank will pay you a fixed ₦180,000 in one year | You know what will happen | **Certainty** |
| A roof that leaked in 6 of the last 30 years | No, but there are records | **Risk** |
| A new drink that the owner gives a 70% chance | No, no records, but there is a guess | **Uncertainty**, partial ignorance |
| The first machine of its kind in the world | No, no records, no guess | **Uncertainty**, complete ignorance |

## The five categories of risk
<!-- bite: 846cfc8e-c105-4771-bcca-8420765a7370 -->

Where can trouble come from? Engineers sort it into five groups:

1. **Market risk**: prices change. Steel, diesel or cement goes up, or the price you sell at comes down.
2. **Technical risk**: the machine or the design does not work as planned. The causes are poor design, poor testing, old age and poor maintenance.
3. **Financial risk**: the cost of money changes. The bank raises its interest rate, or the exchange rate moves.
4. **Regulatory or political risk**: the government changes the rules, with a new tax, a ban, a licence or an import duty.
5. **Environmental risk**: nature gets in the way, with a flood, a drought, a storm or great heat.

You may also hear smaller names, such as *credit risk* or *currency risk*. Most of them fit inside one of these five. Those two are financial.

## What each category does to a project
<!-- bite: 31b08a42-a679-4e95-8489-314ed45ff0a6 -->

An exam often asks for the effect too, so learn one for each:

| Category | What it does to your project |
| --- | --- |
| Market | Running cost goes up, or sales money goes down |
| Technical | You pay for repairs, lose working days and replace the machine early |
| Financial | Loan payments grow, and some projects become too expensive |
| Regulatory or political | Work is delayed, legal costs rise, or you must design again |
| Environmental | Things are damaged, work stops, and insurance costs more |

They all end in the same place. Money goes out faster, or comes in slower, so the present worth falls. A good project can become a bad one.

## Worked example 3: five pieces of news
<!-- bite: 849f1b7b-cd7a-4b10-8839-40d0acdfa0b8 -->

**The question.** You are building a bread factory. Which category is each piece of news?

**The test.** Ask where the trouble **started**: a price, a machine, the cost of money, the government or nature?

![Five pieces of news and their categories. Diesel goes up by 40 percent: market. The new oven bakes half of what was promised: technical. The naira falls and you owe dollars: financial. A new import duty on flour: regulatory or political. A flood closes the site for six weeks: environmental.](images/ecn451-five-news.svg)

Look at the import duty again. It makes flour more expensive, and flour is a price. So is it market risk? No. The price moved **because** the government made a rule. Name the place where it started: regulatory.

## Worked example 4: when the naira falls
<!-- bite: 686e78ba-607f-43a7-81d8-47e08b1bfcac -->

**The question.** You bought an oven from abroad and must pay $40,000 in one year. Today a dollar costs ₦1,500. When you pay, it costs ₦1,800. How much more do you pay, in naira?

**The formula.** $\text{Naira to pay} = \text{dollars} \times \text{naira for one dollar}$

**What we know:** 40,000 dollars, ₦1,500 before, ₦1,800 after. **What we want:** the extra naira = ?

$$\begin{aligned}
\text{Before} &= 40{,}000 \times 1{,}500 = 60{,}000{,}000 \\
\text{After} &= 40{,}000 \times 1{,}800 = 72{,}000{,}000 \\
\text{Extra} &= 72{,}000{,}000 - 60{,}000{,}000 = \mathbf{12{,}000{,}000}
\end{aligned}$$

![The oven costs 60 million naira at 1,500 naira to a dollar, and 72 million at 1,800. The extra is 12 million.](images/ecn451-naira-falls.svg)

It is the same oven and the same $40,000, but you pay **₦12,000,000** more. This is financial risk.

## Worked example 5: a good project turns bad
<!-- bite: 2bf26743-7055-4bd0-8081-56b81a42dc17 -->

**The question.** A flour mill has a present worth of ₦2,500,000, for 5 years at 10%. Then the price of diesel jumps, and its fuel bill goes from ₦2,000,000 to ₦2,800,000 every year. Is the mill still a good project? $(P/A, 10\%, 5) = 3.7908$.

**The formula.** $\text{Worth lost} = \text{extra cost a year} \times (P/A, i, n)$

**What we know:** the two fuel bills, $i$ = 10%, $n$ = 5. **What we want:** the new $PW$ = ?

$$\begin{aligned}
\text{Extra cost a year} &= 2{,}800{,}000 - 2{,}000{,}000 = 800{,}000 \\
\text{Worth lost} &= 800{,}000 \times 3.7908 = 3{,}032{,}640 \\
\text{New } PW &= 2{,}500{,}000 - 3{,}032{,}640 = \mathbf{-532{,}640}
\end{aligned}$$

![The present worth of the mill is 2,500,000 naira above zero before the diesel price jumps, and 532,640 below zero after.](images/ecn451-mill-turns-bad.svg)

The new $PW$ is negative, so **reject** it. One price moved, and the answer changed.

## Common pitfalls
<!-- bite: 0b1b3fb1-f8b0-4e86-bc08-4e56d6312f5b -->

1. **Calling every danger a risk.** If you don't know the chances, it is uncertainty.
2. **Swapping the two meanings.** Some books print them the wrong way round. Known chances mean **risk**.
3. **Calling a guess a record.** "I think 60%" is a subjective probability. Say that it is a guess.
4. **Thinking 15% means it won't happen.** It happened in 3 of the 20 years. It can happen this year too.
5. **Naming the result, not the start.** Ask what moved first, then choose the category.
6. **Treating an estimate as certain.** Writing ₦700,000 on paper does not make it come.

## Limits: what the names can't tell you
<!-- bite: 93743552-820d-491e-8694-486acb020bb1 -->

1. **It depends on who is asking.** One company has 20 years of records for a pump, so for them it is risk. A new company has none. For them, the same pump is uncertainty.
2. **The past is not the future.** An old generator breaks down more often than it did when it was new, so the old count can be too low.
3. **A few records are not enough.** If a machine broke down in 1 of 2 years, the sum gives 50%. Would you trust it? Two years is too short.
4. **The five groups touch each other.** A flood is environmental, but it can spoil a machine, and then you also have a technical problem.

## Check your understanding
<!-- bite: b0f3a48e-4603-4ca8-ac7c-540e150ff867 -->

Try each one before you open the answer.

1. <!-- q: mcq id="57a3ce7d" -->
   A water company has 40 years of pump records. From them, it estimates a 5% chance that a pump fails in any year. Is this risk or uncertainty?

   - [x] Risk, because the probability can be estimated from records
   - [ ] Uncertainty, because the pump might not fail
   - [ ] Certainty, because the records are complete
   - [ ] Uncertainty, because 5% is a small number

   <details><summary>Answer</summary>

   Risk. Nobody knows if a pump will fail this year, but the records give the probability.

   </details>

2. <!-- q: mcq id="c8fcd476" -->
   A firm plans the first plant of its kind in a region with no weather records, using a technology that nobody has sold before. Which condition is this?

   - [ ] Certainty
   - [ ] Risk
   - [x] Uncertainty

   <details><summary>Answer</summary>

   Uncertainty. The outcome is unknown, and there are no records to find the probabilities from.

   </details>

3. <!-- q: mcq id="be875c8e" -->
   A manager has a brand-new product and no records. From experience, they judge that it has about a 60% chance of success. Which condition is this?

   - [ ] Certainty
   - [ ] Complete ignorance
   - [x] Partial ignorance
   - [ ] Risk, because 60% came from records

   <details><summary>Answer</summary>

   Partial ignorance. The 60% is a subjective probability, a guess from experience. The manager can now work as if it was risk, but should say that the number is a guess.

   </details>

4. <!-- q: mcq id="58c6c0c1" -->
   A company has a bank loan. The bank raises the interest rate from 20% to 27%, and the yearly payment grows. Which category of risk is this?

   - [ ] Market
   - [ ] Technical
   - [x] Financial
   - [ ] Environmental

   <details><summary>Answer</summary>

   Financial risk. The cost of money changed.

   </details>

5. <!-- q: mcq id="a4a0a763" -->
   The government removes the fuel subsidy, and a factory's running cost doubles. Which category of risk is this?

   - [ ] Market
   - [x] Regulatory or political
   - [ ] Technical
   - [ ] Environmental

   <details><summary>Answer</summary>

   Regulatory or political. The fuel price went up, but it started with a government decision.

   </details>

6. <!-- q: mcq id="c54103c2" -->
   There is little rain for a whole season, so a dam makes less electricity. Which category of risk is this?

   - [ ] Market
   - [ ] Technical
   - [ ] Financial
   - [x] Environmental

   <details><summary>Answer</summary>

   Environmental. The turbines are fine. The trouble started with nature.

   </details>

7. <!-- q: gap id="719109db" answers="partial;complete" -->
   Fill in the gaps. Under ___ ignorance you can give subjective probabilities, so you can work as if it was risk. Under ___ ignorance you can't, so you need special decision rules.

   <details><summary>Answer</summary>

   Partial; complete.

   </details>

8. <!-- q: open id="2e6e28de" -->
   Write a short note on risk and uncertainty in engineering economic analysis. (5 marks)

   <details><summary>Answer</summary>

   1. **Why it matters:** engineering economic analysis uses estimates of the future, and the future is not certain.
   2. **Risk:** the outcome is unknown, but the probability of each outcome is known or can be estimated from records. Example: a machine that broke down in 3 of the last 20 years.
   3. **Uncertainty:** the outcome is unknown and the probabilities are unknown too. Example: a technology that nobody has used before.
   4. **What to do:** under partial ignorance, use subjective probabilities and work as if it was risk. Under complete ignorance, use special decision rules, such as maximin and maximax.
   5. **The five categories:** market, technical, financial, regulatory or political, and environmental. Each one can lower the present worth and turn a good project into a bad one.

   </details>

## Check your understanding: worked problems
<!-- bite: 0a7e33a1-ab7a-4981-bbba-6f2a4cc427e3 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="e990ccde" answer="0.35" accept="35%|35" -->
   A factory checked its records for 40 weeks. The power failed in 14 of them. What is the probability that the power fails in any one week, as a decimal?

   <details><summary>Answer</summary>

   $\text{Probability} = \dfrac{\text{times it happened}}{\text{times you checked}}$

   - 14 ÷ 40 = **0.35**, which is 35%

   </details>

2. <!-- q: exact id="2d7116b3" answer="0.92" accept="92%|92" -->
   A road was flooded in 4 of the last 50 years. What is the probability that it is **not** flooded this year, as a decimal?

   <details><summary>Answer</summary>

   $\text{Probability that it does not happen} = 1 - \text{probability that it happens}$

   - 4 ÷ 50 = 0.08
   - 1 − 0.08 = **0.92**, which is 92%

   </details>

3. <!-- q: exact id="fb87733f" answer="5250000" accept="5,250,000|₦5,250,000" -->
   A clinic must pay $25,000 for a scanner. The dollar goes from ₦1,400 to ₦1,610 before it pays. How much more does the clinic pay, in naira?

   <details><summary>Answer</summary>

   $\text{Naira to pay} = \text{dollars} \times \text{naira for one dollar}$

   - Before: 25,000 × 1,400 = 35,000,000
   - After: 25,000 × 1,610 = 40,250,000
   - Extra: 40,250,000 − 35,000,000 = **₦5,250,000**

   </details>

4. <!-- q: exact id="7613f491" answer="1584950" accept="1,584,950|₦1,584,950" tolerance="10" -->
   A price jump adds ₦500,000 a year to a project's running cost for 4 years. At 10%, $(P/A, 10\%, 4) = 3.1699$. How much present worth does the project lose, in naira?

   <details><summary>Answer</summary>

   $\text{Worth lost} = \text{extra cost a year} \times (P/A, i, n)$

   - 500,000 × 3.1699 = **₦1,584,950**

   </details>

5. <!-- q: exact id="26e7f8bc" answer="-67960" accept="-67,960|−67,960|-₦67,960|−₦67,960" tolerance="20" -->
   A project has a present worth of ₦1,200,000, for 4 years at 10%. A new tax then takes ₦400,000 from it every year. With $(P/A, 10\%, 4) = 3.1699$, what is its new present worth, in naira? Use a minus sign if it is negative.

   <details><summary>Answer</summary>

   $\text{Worth lost} = \text{extra cost a year} \times (P/A, i, n)$

   - 400,000 × 3.1699 = 1,267,960
   - New $PW$: 1,200,000 − 1,267,960 = **−₦67,960**

   It is negative, so the project is no longer worth doing.

   </details>

## Before moving on
<!-- bite: 41117bde-edf2-49cb-bab6-69d217a5ef3b -->

You can tell risk from uncertainty, get a probability from records, and name the five categories. If you can explain the two bags to a friend, move on.

**Next:** [[engineering-economics/23-risk-and-uncertainty-2|Risk and Uncertainty 2]]. Two projects earn the same money on average, but one of them can ruin you. How do you put a number on that?

## Related
<!-- bite: d810be84-c46d-4c69-94a4-219253871fe0 -->

- [[engineering-economics/24-risk-and-uncertainty-3|Risk and Uncertainty 3]]: how to choose when you don't know the chances.
- [[engineering-economics/25-sensitivity-analysis|Sensitivity Analysis]]: how far one number can move before your answer changes.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 84d19627-ad99-40f9-8081-f390778ad3fc -->

**Level:** Beginner.

**Covers:** risk and uncertainty, a probability from records, decisions under certainty, risk and uncertainty, partial and complete ignorance, and the five categories of risk with their causes and effects, with five worked examples: a generator's records, four decisions to sort, five pieces of news, a debt in dollars, and a flour mill that turns bad.

**Source:** the author's own GEG 501 note, section 9 (lecture and textbook unit 5), with a correction from section 15 of the note. The probability from records and the debt in dollars were added from standard engineering economics. The amounts are made-up numbers.
