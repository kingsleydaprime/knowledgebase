---
id: 4451bae5-96fe-4229-8e21-fa5b3eec8ab4
---

# Cost Estimation 1: Estimating From Experience and Past Costs

**You need to know what a project will cost before you have paid for any of it.**

## Before you start
<!-- bite: dae91c71-e5c3-4f26-9a62-cefdd6e06bd5 -->

You should have read [[engineering-economics/01-introduction-to-engineering-economics|Introduction to Engineering Economics]]. Step 3 there was "estimate the cash flows", and we just asked around for the numbers. Now you learn how to get them properly.

By the end of this lesson you can:

1. say what cost estimation is, what it is for, and what a bad estimate causes;
2. choose a technique that fits your project;
3. estimate a cost from experts, from a similar project, and from past years.

## What cost estimation is
<!-- bite: 45d9b315-2424-4a8d-b751-823bd19fb493 -->

A town wants a water treatment plant, which is a place that cleans river water so people can drink it. The town asks you, "How much will it cost?"

Nothing has been built. There is no receipt to look at. But if you say nothing, nobody can plan. So you must work out a sensible figure from what you know today.

> **Cost estimation is the systematic process of forecasting the financial resources needed to complete a project, produce a product or deliver a service over its life cycle.**

Now slowly:

1. **Systematic process**: you follow steps. You don't just call a number.
2. **Forecasting**: saying what you expect in the future, using what you know now.
3. **Financial resources**: money.
4. **Life cycle**: the whole life of the thing, from buying it to throwing it away.

## Think of it like this
<!-- bite: 589c8c2e-87c0-44b9-9862-90725ba8c3b7 -->

Your sister is getting married, and you must say what the food will cost. How do you do it?

You can ask an aunty who has cooked for ten weddings. You can remember that your cousin's wedding fed 200 people for ₦1 million, so 400 people may need ₦2 million. Or you can write down every bag of rice and every chicken, and add up the prices.

All three are estimates. The first is quick and rough. The last is slow, but much closer.

**Where the picture stops working.** A wedding finishes in one day. A water plant runs for 20 years, so you must also estimate what it costs to keep it working.

## Terms used in cost estimation
<!-- bite: 488593e3-9781-41cc-9d88-1213fca78cf3 -->

1. **Estimate**: This is a careful guess of a cost, made before you know the real one.
2. **Actual cost**: This is what you really paid in the end.
3. **Cost overrun**: This is what happens when the actual cost is more than the estimate.
4. **Initial cost**: This is also known as **capital cost** or **first cost**. It is what you pay before the thing starts working: land, equipment, installation and commissioning (testing it, then starting it).
5. **Operation and maintenance (O&M) cost**: This is what you pay to keep it working: workers, fuel, repairs, spare parts, insurance and office work.
6. **Adjustment factor**: This is the number you multiply an old cost by, to make it fit a new project.

## What it is used for, and what goes wrong
<!-- bite: 47874929-aa86-4be4-8fb0-26fe89454057 -->

People use a cost estimate to:

1. check if a project is worth doing (feasibility);
2. plan big spending (capital budgeting);
3. compare alternative projects;
4. set a price, or bid for a contract;
5. control the budget while the work is going on.

And if the estimate is poor? Three things happen:

1. **cost overruns**: the money is not enough;
2. **project abandonment**: people stop the work and leave it;
3. **inefficient use of resources**: money and materials are wasted.

You have seen number 2 on the road: the flyover that stops in the air, the hospital with no roof. A very low estimate is one way that happens.

## Worked example 1: how big is the overrun?
<!-- bite: 07ed61fa-cefd-451f-b2a2-9824fe0d8249 -->

**The question.** The town was told the plant would cost ₦450 million. It finally cost ₦585 million. How big is the overrun, in naira and as a percentage?

**The formulas.**

- Overrun = actual cost − estimate
- Overrun % = (overrun ÷ estimate) × 100

**What we know:** estimate = 450, actual = 585, in millions of naira. **What we want:** overrun = ?, overrun % = ?

$$\begin{aligned}
\text{Overrun} &= 585 - 450 &&\text{put the values in} \\
\text{Overrun} &= \mathbf{135} &&\text{subtract}
\end{aligned}$$

$$\begin{aligned}
\text{Overrun \%} &= (135 \div 450) \times 100 &&\text{put the values in} \\
\text{Overrun \%} &= 0.30 \times 100 &&\text{divide} \\
\text{Overrun \%} &= \mathbf{30\%} &&\text{multiply}
\end{aligned}$$

The town must find another **₦135 million**, which is **30%** more than it planned.

![The estimate of 450 million naira against the actual cost of 585 million. The extra 135 million is the overrun.](images/ecn451-overrun.svg)

We divide by the *estimate*, because that is the number people planned with.

## Costs to estimate
<!-- bite: f30ab31e-7e5f-4178-86b8-8cc563d8f4fd -->

So what must be inside the estimate? Two big groups:

1. **Initial (capital) cost**: land, equipment, installation and commissioning.
2. **Operation and maintenance (O&M) cost**: labour, energy and fuel, repairs and spare parts, insurance and administration.

You can also sort the same costs in two other ways:

- **Fixed or variable**: does it stay the same, or grow with how much you produce?
- **Direct or indirect**: is it for this one job, or shared by many jobs?

[[engineering-economics/02-cost-concepts-1|Cost Concepts 1]] explains both.

## Seeing the cost people forget
<!-- bite: 8ca180eb-385a-4708-94fd-b9e9030083cd -->

People remember the initial cost and forget the O&M. Say the plant costs ₦450 million to build and ₦40 million a year to run, for 20 years. The running alone is 40 × 20 = ₦800 million!

![Building the plant costs 450 million naira. Running it for 20 years at 40 million a year costs 800 million.](images/ecn451-build-and-run.svg)

## Which technique should you use?
<!-- bite: 4ac5eb88-18d4-48ae-8905-61509229f9f9 -->

There are many ways to estimate. Three questions help you pick:

1. **Project stage**: is it only an idea, or is the drawing finished?
2. **Data available**: do you have past costs to look at?
3. **Accuracy needed**: is "about ₦500 million" enough, or will you sign a contract with the number?

The techniques come in three families:

- **Subjective techniques** use people's judgement: expert judgement and analogy.
- **Time-series techniques** use the costs of past years.
- **Cost engineering techniques** use formulas, or a list of every part. They come in [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

**Subjective** means it depends on the person. Two people can give two different answers.

## Seeing the choice
<!-- bite: b34cf490-7a48-4467-89f5-e03cc82cecbc -->

![Choosing a technique. Is the design finished? If yes, use a detailed estimate. If no: do you have the cost of a similar project? If yes, use analogy. If no: do you have costs from past years? If yes, use time series. If no, use expert judgement.](images/ecn451-technique-choice.svg)

This is a guide, not a law. When you have time, use two techniques. If their answers are far apart, something is wrong, so find it.

## A1. Expert judgement
<!-- bite: d9175061-2054-473e-b188-36dc80855ccf -->

It is still an idea, and nobody near you has built a plant like this. Who can you ask? Someone who has built one somewhere else.

> **Expert judgement is estimating a cost from the knowledge and experience of people who have done similar work.**

You ask engineers or managers with experience, then adjust what they say to fit your own project.

- **Advantages:** it is fast, it is cheap, and it works when you have little data.
- **Limits:** it is very subjective, and it has **bias**, which means leaning to one side. Many people hope for the best, so their numbers come out too low. That is called **optimism bias**.

So don't ask one expert. Ask several, and ask them *separately*, so that nobody copies another person's number.

## Worked example 2: three experts, one plant
<!-- bite: b03274ec-4c61-44a9-a532-28a5f585a8ae -->

**The question.** Three engineers estimate the town's plant at ₦400 million, ₦430 million and ₦520 million. What figure do you give the town?

**The formula.** Average = sum of the estimates ÷ number of estimates

**What we know:** the estimates are 400, 430 and 520, in millions of naira. There are 3. **What we want:** average = ?

$$\begin{aligned}
\text{Average} &= (400 + 430 + 520) \div 3 &&\text{put the values in} \\
\text{Average} &= 1{,}350 \div 3 &&\text{add} \\
\text{Average} &= \mathbf{450} &&\text{divide}
\end{aligned}$$

**The answer:** "About **₦450 million**, but it can be anywhere from ₦400 million to ₦520 million."

![Three expert estimates on a line: 400, 430 and 520 million naira. Their average is 450 million.](images/ecn451-three-experts.svg)

Why say the second part? Because the experts differ by 520 − 400 = ₦120 million. If you say only "₦450 million", people will think you are sure. You are not!

## A2. Analogy (comparative) estimation
<!-- bite: 1118a1ee-488c-464b-b69c-2458cd219731 -->

Now say you find a similar project that is already finished. You don't need to guess from nothing. You start from its real cost.

> **Analogy estimation, also known as comparative estimation, is estimating the cost of a new project from the actual cost of a similar completed project, adjusted for the differences.**

An **analogy** is a comparison between two things that are alike. In symbols:

$$\text{Estimated cost} = \text{cost of similar project} \times \text{adjustment factor}$$

When the difference is size, the factor is:

$$\text{adjustment factor} = \frac{\text{new size}}{\text{old size}}$$

- **Advantages:** it is simple, and useful in early planning.
- **Limits:** it is only as good as the similarity. It also ignores changes in technology.

## Worked example 3: from 6 km of pipe to 11 km
<!-- bite: 1ace5b1e-d783-4bb3-9061-751ff7ec17f4 -->

**The question.** The plant needs 11 km of pipe to reach the town. A town nearby laid 6 km of the same pipe for ₦90 million. Estimate the cost of ours.

**The formula.** Estimated cost = cost of similar project × (new size ÷ old size)

**What we know:** old cost = ₦90 million, old size = 6 km, new size = 11 km. **What we want:** estimated cost = ?

In millions of naira:

$$\begin{aligned}
\text{Estimated cost} &= 90 \times \frac{11}{6} &&\text{put the values in} \\
\text{Estimated cost} &= \frac{990}{6} &&\text{multiply 90 by 11} \\
\text{Estimated cost} &= \mathbf{165} &&\text{divide}
\end{aligned}$$

Our pipe should cost about **₦165 million**.

![Six kilometres of pipe cost 90 million naira, which is 15 million for each kilometre. Eleven kilometres at 15 million each is 165 million.](images/ecn451-pipe.svg)

**Check it another way.** One km cost 90 ÷ 6 = ₦15 million. So 11 km cost 15 × 11 = ₦165 million. It matches!

## Worked example 4: when prices have gone up too
<!-- bite: 1b6033af-2123-437d-99c8-90a9517ec012 -->

**The question.** A school built 8 classrooms for ₦40 million. You want to build 10 of the same classrooms. Since then, building prices have gone up by 20%. Estimate your cost.

There are two differences now, size and price. So we need two factors.

**The formula.** Estimated cost = old cost × size factor × price factor

**What we know:** old cost = ₦40 million, old size = 8, new size = 10, price rise = 20% = 0.20. **What we want:** estimated cost = ?

- Size factor = 10 ÷ 8 = 1.25
- Price factor = 1 + 0.20 = 1.20

In millions of naira:

$$\begin{aligned}
\text{Estimated cost} &= 40 \times 1.25 \times 1.20 &&\text{put the values in} \\
\text{Estimated cost} &= 50 \times 1.20 &&\text{multiply by the size factor} \\
\text{Estimated cost} &= \mathbf{60} &&\text{multiply by the price factor}
\end{aligned}$$

Your classrooms should cost about **₦60 million**.

![The old 8 classrooms cost 40 million naira. Ten classrooms at the old prices cost 50 million. At today's prices they cost 60 million.](images/ecn451-classrooms.svg)

If you forget the price factor, you will be ₦10 million short before you start.

## Time-series estimation
<!-- bite: e9535a1c-e81e-4b65-9717-3c26edbbefea -->

Some costs come back every year, like fuel. For those, you don't need an expert or another town. Your own old records can tell you.

> **Time-series estimation is forecasting a future cost from the record of that cost over past periods of time.**

A **time series** is a list of the same thing measured again and again: this year, next year, the year after. If the numbers keep moving in one direction, that direction is called the **trend**.

The simplest way is to find how much the cost goes up in a normal year, then add that to the last figure:

$$\text{Average yearly increase} = \frac{\text{last cost} - \text{first cost}}{\text{number of increases}}$$

$$\text{Next year's cost} = \text{last cost} + \text{average yearly increase}$$

- **Advantages:** it uses real records, so it is less subjective.
- **Limits:** it believes the future will behave like the past. One sudden jump in fuel price can spoil it.

## Worked example 5: next year's fuel
<!-- bite: f6351c17-1b37-4597-bf3f-cc3266590a1c -->

**The question.** A plant's fuel cost, in millions of naira, was 4.0 in 2021, 4.6 in 2022, 5.1 in 2023, 5.9 in 2024 and 6.4 in 2025. Estimate the cost for 2026.

**The formulas.** The two we just saw.

**What we know:** first cost = 4.0, last cost = 6.4. From 2021 to 2025 there are 4 increases. **What we want:** cost in 2026 = ?

$$\begin{aligned}
\text{Average increase} &= (6.4 - 4.0) \div 4 &&\text{put the values in} \\
\text{Average increase} &= 2.4 \div 4 &&\text{subtract} \\
\text{Average increase} &= \mathbf{0.6} &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
\text{Cost in 2026} &= 6.4 + 0.6 &&\text{put the values in} \\
\text{Cost in 2026} &= \mathbf{7.0} &&\text{add}
\end{aligned}$$

Plan for about **₦7 million**.

![Fuel cost from 2021 to 2025 rising from 4.0 to 6.4 million naira, and the trend carried on to 7.0 million in 2026.](images/ecn451-fuel-trend.svg)

Be careful here: five years give only **four** increases. Count the gaps, not the years.

## Common pitfalls
<!-- bite: dc92dc88-7ef7-43a5-967d-8cbf2cbaa624 -->

1. **Giving a rough estimate as if it is exact.** Say the range too: "about ₦450 million, from ₦400 million to ₦520 million".
2. **Turning the factor upside down.** It is new ÷ old. If the new project is bigger, your answer must be bigger.
3. **Forgetting that prices have changed.** An old cost needs a price factor as well as a size factor.
4. **Estimating only the initial cost.** Add the O&M for the whole life.
5. **Dividing by the number of years in a time series.** Divide by the number of increases, which is one less.
6. **Signing a contract with a rough estimate.** At that stage the design is finished, so do a detailed estimate.

## Limits: what these techniques can't do
<!-- bite: 8d92e269-e788-49a0-8d60-26f4cdb68e29 -->

1. **They can't make experts agree.** If three experts sat together before answering, you really have one opinion, not three.
2. **They treat twice the size as twice the cost.** For pipes that is close. For a whole plant, twice the size often costs *less* than twice as much.
3. **They can't see a sudden change.** A new law, a new technology or a jump in the dollar rate is not in the old records.

## Check your understanding
<!-- bite: d705e265-232f-4b12-94f4-db74379271c4 -->

Try each one before you open the answer.

1. <!-- q: gap id="0864f293" answers="forecasting;life cycle|lifecycle" -->
   Fill in the gaps. Cost estimation is the systematic process of ___ the financial resources needed to complete a project, produce a product or deliver a service over its ___.

   <details><summary>Answer</summary>

   Forecasting; life cycle.

   </details>

2. <!-- q: mcq id="b67854a8" -->
   Which three things decide which estimation technique you use?

   - [ ] The interest rate, the inflation rate and the tax rate
   - [x] The project stage, the data available and the accuracy you need
   - [ ] The client, the contractor and the consultant
   - [ ] The first cost, the salvage value and the life

   <details><summary>Answer</summary>

   The project stage, the data available and the accuracy you need.

   </details>

3. <!-- q: mcq id="950e5b94" -->
   A new type of plant has never been built before, and there is almost no cost data. Which technique is most useful at the idea stage?

   - [x] Expert judgement
   - [ ] Analogy estimation
   - [ ] Time-series estimation
   - [ ] Detailed estimation

   <details><summary>Answer</summary>

   Expert judgement. Analogy needs a similar project, time series needs past records, and a detailed estimate needs a finished design. You have none of them.

   </details>

4. <!-- q: mcq id="57a3ce7b" -->
   What is a cost overrun?

   - [ ] When a project finishes early
   - [x] When the actual cost is above the estimate
   - [ ] When the estimate is above the actual cost
   - [ ] When the project is abandoned

   <details><summary>Answer</summary>

   A cost overrun is when the actual cost is above the estimate.

   </details>

5. <!-- q: mcq id="29f98b01" -->
   The design of a bridge is finished, and a company must put a price in the contract. Which technique fits?

   - [ ] Expert judgement
   - [ ] Analogy estimation
   - [ ] Time-series estimation
   - [x] Detailed estimation

   <details><summary>Answer</summary>

   Detailed estimation. The design shows every part, and a contract needs an accurate number.

   </details>

6. <!-- q: open id="c8fcd474" -->
   Give one advantage and one limitation each of expert judgement and analogy estimation. (4 marks)

   <details><summary>Answer</summary>

   **Expert judgement**

   - Advantage: it is fast and cheap, and it works when there is little data.
   - Limitation: it is very subjective, and it can be biased or too hopeful.

   **Analogy estimation**

   - Advantage: it is simple, and useful in early planning.
   - Limitation: it is only as accurate as the projects are similar, and it ignores changes in technology.

   </details>

## Check your understanding: worked problems
<!-- bite: 8254001e-bf4d-4d01-8d08-9c8ca1a7a929 -->

Take a pen and paper for these.

1. <!-- q: exact id="e3b7a49e" answer="25" accept="25%" -->
   A clinic was estimated at ₦20 million. It finally cost ₦25 million. What is the cost overrun, as a percentage of the estimate?

   <details><summary>Answer</summary>

   - Overrun = 25 − 20 = ₦5 million
   - Overrun % = (5 ÷ 20) × 100
   - 0.25 × 100 = **25%**

   </details>

2. <!-- q: exact id="00cb1819" answer="70" accept="₦70M|70M|₦70 million|70 million" -->
   Three experts estimate a small bridge at ₦60 million, ₦66 million and ₦84 million. What is their average, in millions of naira?

   <details><summary>Answer</summary>

   - (60 + 66 + 84) ÷ 3
   - 210 ÷ 3
   - **₦70 million**

   </details>

3. <!-- q: exact id="895d4fdb" answer="200" accept="₦200M|200M|₦200 million|200 million" -->
   A 4 km water pipeline cost ₦80 million. Using analogy estimation, what would a similar 10 km pipeline cost, in millions of naira?

   <details><summary>Answer</summary>

   - 80 × (10 ÷ 4)
   - 80 × 2.5
   - **₦200 million**

   </details>

4. <!-- q: exact id="2b89e4b8" answer="52.8" accept="₦52.8M|52.8M|₦52.8 million|52.8 million" -->
   A row of 5 shops cost ₦30 million. You want 8 of the same shops, and prices have gone up by 10% since then. Estimate your cost, in millions of naira.

   <details><summary>Answer</summary>

   - Size factor = 8 ÷ 5 = 1.6
   - Price factor = 1 + 0.10 = 1.10
   - 30 × 1.6 = 48
   - 48 × 1.10 = **₦52.8 million**

   </details>

5. <!-- q: exact id="770cc99a" answer="460000" accept="₦460,000|460,000|N460,000" -->
   A workshop paid ₦300,000 for repairs in 2022, ₦340,000 in 2023, ₦390,000 in 2024 and ₦420,000 in 2025. Use the average yearly increase to estimate the repairs for 2026, in naira.

   <details><summary>Answer</summary>

   Four years give 3 increases.

   - Average increase = (420,000 − 300,000) ÷ 3
   - 120,000 ÷ 3 = ₦40,000
   - Next year = 420,000 + 40,000 = **₦460,000**

   </details>

## Before moving on
<!-- bite: 9561a3af-b1c8-4852-81f2-4b46ad6607ed -->

You can say what cost estimation is, pick a technique, and estimate from experts, from a similar project and from past years. If you can write the definition without looking, move on.

**Next:** [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]]. We said a plant of twice the size often costs less than twice as much. How much less? That lesson has a formula for it.

## Related
<!-- bite: 75fa2e38-19df-4b2c-bcbf-4ef0ddb33685 -->

- [[engineering-economics/02-cost-concepts-1|Cost Concepts 1]]: the kinds of cost that go into an estimate.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 008476ce-7d48-4ba1-a318-34db80d02c42 -->

**Level:** Beginner.

**Covers:** the definition and uses of cost estimation, what poor estimates cause, the costs to estimate, how to choose a technique, expert judgement, analogy and time-series estimation, with five worked examples: an overrun, three experts, a pipeline, a block of classrooms and a fuel bill.

**Source:** the author's own GEG 501 note, section 8. The time-series part was added for the ECN 451 outline. The amounts in the worked examples are made-up numbers.
