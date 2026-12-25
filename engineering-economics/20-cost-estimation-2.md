---
id: c4219872-a374-4f0c-b2d5-862a3267cba0
---

# Cost Estimation 2: Parametric, Capacity and Detailed Estimates

**A plant that is twice as big almost never costs twice as much.**

## Before you start
<!-- bite: 0b7f59b8-b63f-4030-ae50-9c2f82c1a994 -->

You should have read [[engineering-economics/19-cost-estimation-1|Cost Estimation 1]], especially analogy estimation. Your calculator needs a power key, marked $x^y$ or ^.

By the end of this lesson you can:

1. estimate a cost from a formula (parametric estimation);
2. scale the cost of one plant to another size (capacity factoring);
3. explain internal and external economies of scale;
4. add up a detailed estimate;
5. bring an old cost to today's prices with an index.

## What the quantitative techniques are
<!-- bite: e1801e84-da85-4850-af9f-975388f8777c -->

In [[engineering-economics/19-cost-estimation-1|lesson 19]] we asked experts, and we compared with a similar project. Both depend on somebody's feeling. The comparison had another weakness: it said that a pipe twice as long costs twice as much. Is that true for a power plant? No.

So now we use numbers from past projects. There are three techniques, from the quickest to the most careful:

1. **Parametric**: put one measurement into a formula.
2. **Capacity factoring**: take a plant you know, and scale its cost to a new size.
3. **Detailed**: list every part and add the prices.

> **A quantitative estimating technique finds a cost from measured data of past projects, using a formula or a full list of the parts.**

## Think of it like this
<!-- bite: 1fe9cc59-f9d8-4dc6-9003-274233057555 -->

You're buying a pot. The small one holds 5 litres and costs ₦6,000. The big one holds 10 litres. Will it cost ₦12,000?

No. A pot that holds twice as much doesn't need twice the metal. And it still has one lid and two handles. So maybe it's ₦9,000.

Big things are cheaper **for each litre**. These techniques tell you how much cheaper.

**Where the picture stops working.** You can see the price of the big pot in the shop. Nobody has a shop for power plants, so we need a formula.

## Terms used in quantitative estimation
<!-- bite: 8a4a0dd0-31e9-4d6f-a56a-0d5dda03f34b -->

1. **Parameter**: This is one measured thing that decides the cost, such as the volume of a tank or the length of a road.
2. **Capacity**: This is how much a plant can produce, such as 100 megawatts (MW).
3. **Exponent**: This is also known as a **power**. In $16^{0.6}$, the exponent is 0.6.
4. **Economies of scale**: This is when each unit gets cheaper because you produce more.
5. **Cost index**: This is a number that shows the level of prices in a year. If it goes from 100 to 120, prices rose by 20%.

## Parametric estimation
<!-- bite: 45a7c0b1-a2b9-412b-996d-2369f101c4dd -->

Engineers collect the costs of many past projects, and find a formula that fits them. It usually looks like this:

$$C = aX^b$$

1. $C$ is the cost.
2. $X$ is the parameter, such as the volume of the tank.
3. $a$ and $b$ are numbers found from the past projects. The question gives them to you.

> **Parametric estimation finds the cost of a project from a statistical relationship between cost and one or more of its measurable features.**

**Statistical relationship** only means "a formula that fits the past data".

It's quick, and it doesn't depend on anybody's mood. But it needs good past data, and it only works for projects like those in the data.

## Worked example 1: a storage tank
<!-- bite: f5cee1b2-25e1-420e-9919-774796978086 -->

**The question.** Past data for tanks gives $C = 500X^{0.6}$, where $X$ is the volume in cubic metres and $C$ is in thousands of naira. Estimate the cost of a tank of 16 cubic metres.

**The formula.** $C = aX^b$

**What we know:** $a$ = 500, $b$ = 0.6, $X$ = 16. **What we want:** $C$ = ?

$$\begin{aligned}
C &= aX^b &&\text{put the values in} \\
C &= 500 \times 16^{0.6} &&\text{find the power first} \\
C &= 500 \times 5.2780 &&\text{multiply} \\
C &= \mathbf{2{,}639}
\end{aligned}$$

![Parametric cost curve C equals 500 X to the power 0.6: cost rises with the parameter X but ever more slowly, reaching 2,639 at X equals 16 and about 5,278 at X equals 32, because the exponent 0.6 is below 1](images/ee-20-param-curve.svg)

About **₦2,639,000**. Look at the curve: it goes up, but it bends. At 32 cubic metres, which is twice the size, the cost is only about 4,000 and not 5,278.

**On the calculator:** type 16, press the power key, type 0.6, press =. Do it before you multiply by 500.

## Capacity factoring
<!-- bite: 3a7fa548-f1fa-43c4-89d8-eb6626e9aeb4 -->

You know the cost of one plant, and you want another size. Compare the two sizes, and raise the answer to a power:

$$C_2 = C_1 \left(\frac{Q_2}{Q_1}\right)^n$$

1. $C_1$ and $Q_1$ are the cost and the capacity of the plant you know.
2. $C_2$ and $Q_2$ belong to the new plant.
3. $n$ is the **cost-capacity exponent**. It is usually between 0.5 and 0.8.

It has other names: the **power-sizing model**, and the **six-tenths rule** when $n$ is 0.6.

What does $n$ do? If $n$ is 1, a plant twice as big costs twice as much. That's the simple comparison of [[engineering-economics/19-cost-estimation-1|lesson 19]]. When $n$ is less than 1, it costs less than twice.

## Worked example 2: a power plant twice as big
<!-- bite: a32a723e-bfc3-4b9e-861f-7b444d5821d0 -->

**The question.** A 100 MW power plant costs ₦120 billion. Estimate the cost of a 200 MW plant, with $n$ = 0.6.

**The formula.** $C_2 = C_1 \left(\dfrac{Q_2}{Q_1}\right)^n$

**What we know:** $C_1$ = 120, $Q_1$ = 100, $Q_2$ = 200, $n$ = 0.6. **What we want:** $C_2$ = ?

$$\begin{aligned}
C_2 &= C_1 \times (\frac{Q_2}{Q_1})^n &&\text{put the values in} \\
C_2 &= 120 \times (\frac{200}{100})^{0.6} &&\text{divide} \\
C_2 &= 120 \times 2^{0.6} &&\text{find the power} \\
C_2 &= 120 \times 1.5157 &&\text{multiply} \\
C_2 &= \mathbf{181.88}
\end{aligned}$$

![Capacity factoring with exponent 0.6: a 100 MW plant costs 120 billion naira and a 200 MW plant is estimated at 182 billion naira, so doubling capacity multiplies cost by only about 1.52, the economies-of-scale effect](images/ee-20-capacity-bars.svg)

About **₦182 billion**. Twice the power, for only about 1.5 times the money.

## Worked example 3: going down in size
<!-- bite: dc8b541e-d569-429b-bf0e-39522d17a045 -->

**The question.** A 300 MW plant cost ₦450 billion. Estimate the cost of a 120 MW plant, with $n$ = 0.65.

**The formula.** $C_2 = C_1 \left(\dfrac{Q_2}{Q_1}\right)^n$

**What we know:** $C_1$ = 450, $Q_1$ = 300, $Q_2$ = 120, $n$ = 0.65. **What we want:** $C_2$ = ?

$$\begin{aligned}
C_2 &= C_1 \times (\frac{Q_2}{Q_1})^n &&\text{put the values in} \\
C_2 &= 450 \times (\frac{120}{300})^{0.65} &&\text{divide} \\
C_2 &= 450 \times 0.4^{0.65} &&\text{find the power} \\
C_2 &= 450 \times 0.55124 &&\text{multiply} \\
C_2 &= \mathbf{248.06}
\end{aligned}$$

![Two bars for each of size and cost. The small plant has 40 percent of the size of the big one, but 55 percent of its cost](images/ees-20-smaller.svg)

About **₦248 billion**. The plant is only 40% of the size, but it costs 55% of the money. Small plants are expensive for what they give you.

**Remember this one:** the new capacity goes on **top**, whether it is bigger or smaller.

## Economies of scale
<!-- bite: 4114c8c9-fdf8-4f06-bb76-34035466c11f -->

Why does twice the power not cost twice the money?

1. A plant twice as big doesn't need two gates, two control rooms or two managers.
2. If you order more, the supplier gives you a better price.
3. A pipe that carries twice as much doesn't need twice the steel.

> **Economies of scale are the falls in the cost of each unit that come from producing on a larger scale.**

In capacity factoring, the exponent $n$ is where this hides. The further it is below 1, the more you gain by being big.

## Internal and external economies of scale
<!-- bite: a838d2e6-8bfa-48d6-b8ed-34e8bfe0d333 -->

Bigger is cheaper, but who has to get bigger? There are two answers.

> **Internal economies of scale are the falls in unit cost that come from the firm itself growing.**

**Unit cost** is the cost of each thing you make. These savings belong to that firm alone. A cement company buys limestone in bulk at a lower price, and spreads the cost of one large kiln (the big oven that makes cement) over more bags. The power plant above is this kind too.

> **External economies of scale are the falls in unit cost that come from the whole industry or area growing.**

An **industry** is all the firms doing the same kind of work. Every firm there gains, even one that stays small. Think of Ikeja's Computer Village. So many shops sell computers there that suppliers, repairers and trained workers come to them. A shop with one table pays less for all of that than it would pay alone in a far-away town.

## Telling internal from external
<!-- bite: 9432bc9c-b9a3-4d48-86cf-da527ca3b391 -->

![Two boxes. Internal: one cement firm grows, it buys in bulk and spreads one kiln over more bags, and only that firm's unit cost falls. External: many computer shops gather in one area, suppliers, repairers and trained workers come, and every shop's unit cost falls.](images/ecn451-internal-external.svg)

To tell them apart, ask: **if this firm stayed the same size, would its costs still fall?** If yes, it is external.

Capacity factoring counts only the internal kind, because $Q$ is the size of one plant. Now, what if you want a more accurate cost than any formula can give? Then you count every part.

## Detailed estimation
<!-- bite: 6cf5b3db-00c0-4fa9-bd0c-dc43b02417d4 -->

Take the finished design. List every item in it. Find the price of each one. Add them up.

> **Detailed estimation, also known as bottom-up estimation, finds the cost of a project by estimating every component separately and adding them together.**

It's the most accurate technique, because nothing is hidden inside a formula. But it's slow, and you need a full design before you can start.

So in a real project, you use all of them at different times:

1. At the idea stage: an expert, or a comparison.
2. At the early design: parametric or capacity factoring.
3. Before you sign the contract: a detailed estimate.

## Worked example 4: adding up a small plant
<!-- bite: e5193f6b-f076-4faa-8a57-84fbcf57bc00 -->

**The question.** The design of a small water plant is complete. The prices are: equipment ₦260m, installation ₦75m, labour ₦48m, utilities ₦17m and testing ₦10m. What is the total estimate, and which part of it is the equipment?

**The formula.** $\text{Total} = \text{the sum of all the components}$

$$\begin{aligned}
\text{Total} &= \text{equipment} + \text{installation} + \text{labour} + \text{utilities} + \text{testing} &&\text{put the values in} \\
\text{Total} &= 260 + 75 + 48 + 17 + 10 &&\text{add} \\
\text{Total} &= \mathbf{410}
\end{aligned}$$

$$\begin{aligned}
\text{Share of equipment} &= \frac{\text{equipment}}{\text{total}} \times 100 &&\text{put the values in} \\
\text{Share of equipment} &= \frac{260}{410} \times 100 &&\text{divide, then multiply} \\
\text{Share of equipment} &= \mathbf{63.4\%}
\end{aligned}$$

![A detailed bottom-up estimate totalling 410 million naira: equipment 260, installation 75, labour 48, utilities 17 and testing 10, each component costed separately and added up](images/ee-20-detailed.svg)

The total is **₦410 million**. And 63% of it is equipment, so that is the price to negotiate first.

## Old prices, new prices
<!-- bite: 89fec76d-5471-4f9c-a046-5df64219347c -->

All these techniques use costs from the past. But the past had other prices! In 2018, a bag of cement was much cheaper. So bring every old cost to today first:

$$C_{\text{new}} = C_{\text{old}} \times \frac{I_{\text{new}}}{I_{\text{old}}}$$

$I$ is the cost index of the year. The usual ones are the consumer price index (CPI) for what families buy, the producer price index (PPI) for what factories sell, and the construction cost index (CCI) for building work. For a bridge, use the construction index.

## Worked example 5: a 2018 bridge today
<!-- bite: 7ed026d1-fb88-499c-9cde-0c85a4ef7511 -->

**The question.** A bridge cost ₦80 million when the construction cost index was 150. The index is now 210. What would the same bridge cost today?

**The formula.** $C_{\text{new}} = C_{\text{old}} \times \dfrac{I_{\text{new}}}{I_{\text{old}}}$

**What we know:** $C_{\text{old}}$ = 80, $I_{\text{old}}$ = 150, $I_{\text{new}}$ = 210. **What we want:** $C_{\text{new}}$ = ?

$$\begin{aligned}
\text{New cost} &= \text{old cost} \times \frac{\text{new index}}{\text{old index}} &&\text{put the values in} \\
\text{New cost} &= 80 \times \frac{210}{150} &&\text{divide} \\
\text{New cost} &= 80 \times 1.4 &&\text{multiply} \\
\text{New cost} &= \mathbf{112}
\end{aligned}$$

![The same bridge cost 80 million naira when the index was 150 and costs 112 million now that it is 210](images/ees-20-bridge.svg)

About **₦112 million**. Same bridge, same size. Only the prices moved.

If you must change the size **and** the year, do both, one after the other.

## Common pitfalls
<!-- bite: 59081f13-77e0-4efa-a794-8c4a572e0a52 -->

1. **Multiplying by the exponent.** $16^{0.6}$ is 5.28. It's not 16 × 0.6.
2. **Multiplying before finding the power.** Power first, then multiply.
3. **Putting the old capacity on top.** It's always new over old.
4. **Using the simple comparison for a plant.** It says "twice the size, twice the cost", and it will scare your client.
5. **Turning the index upside down.** New over old again. If prices rose, your answer must be bigger.
6. **Using a formula far outside its data.** A formula made from tanks of 5 to 50 cubic metres knows nothing about a tank of 5,000.

## Limits: formulas only know the past
<!-- bite: bd441c00-7dd1-46de-bebb-2f16d786d4e0 -->

1. **The world must stay similar.** If a new technology comes, the old formula is wrong.
2. **The exponent changes the answer a lot.** Doubling a plant costs 1.41 times as much with $n$ = 0.5, and 1.74 times with $n$ = 0.8. So say which $n$ you used and where you got it.
3. **A detailed estimate at the idea stage is a lie with decimal places.** You can't price parts that nobody has designed.

## Check your understanding
<!-- bite: efd3cb37-d72f-48c1-ad62-24f05e741126 -->

Try each one before you open the answer.

1. <!-- q: exact id="b67854a9" answer="2442.54" sigfigs="4" tolerance="2" -->
   A firm's past data gives the cost equation C = 300X^0.7, where X is the tank volume in cubic metres. What is the estimated cost of a 20 cubic metre tank?

   <details><summary>Answer</summary>

   C = 300 × 20^0.7 = 300 × 8.1418 ≈ 2,442.5.

   </details>

2. <!-- q: exact id="950e5b95" answer="77.327" sigfigs="3" tolerance="0.1" accept="₦77.3B|77.3B" -->
   A 50 MW solar farm cost ₦40 billion. Using capacity factoring with n = 0.6, estimate the cost of a 150 MW farm, in billions of naira.

   <details><summary>Answer</summary>

   $C_2 = 40 \times (150/50)^{0.6} = 40 \times 3^{0.6} = 40 \times 1.9332 \approx$ ₦77.3 billion. Three times the capacity for under twice the cost: economies of scale.

   </details>

3. <!-- q: exact id="57a3ce7c" answer="75" accept="₦75M|75M|₦75 million|75 million" -->
   A bridge cost ₦50 million when the construction cost index was 180. The index is now 270. What would the same bridge cost today, in millions of naira?

   <details><summary>Answer</summary>

   $C_{\text{new}} = 50 \times 270/180 = 50 \times 1.5 =$ ₦75 million.

   </details>

4. <!-- q: mcq id="c8fcd475" -->
   Which estimation technique is the most accurate, but needs a detailed design and takes the most time?

   - [ ] Expert judgement
   - [ ] Parametric estimation
   - [ ] Capacity factoring
   - [x] Detailed (bottom-up) estimation

   <details><summary>Answer</summary>

   Detailed (bottom-up) estimation: break the project into components, cost each one and add them up.

   </details>

5. <!-- q: gap id="642a4ffb" answers="0.5;0.8" -->
   Fill in the gaps. In the capacity factoring model, the cost-capacity exponent n is usually between ___ and ___.

   <details><summary>Answer</summary>

   Between 0.5 and 0.8. Because it is below 1, cost grows more slowly than capacity.

   </details>

6. <!-- q: open id="a4a0a762" -->
   Using the capacity factoring model, explain what economies of scale means.

   <details><summary>Answer</summary>

   In $C_2 = C_1(Q_2/Q_1)^n$, the exponent $n$ is less than 1 (usually 0.5 to 0.8), so cost rises more slowly than capacity. Doubling a 100 MW plant to 200 MW with $n = 0.6$ multiplies the cost by only $2^{0.6} = 1.52$, not 2. So the cost per unit of capacity falls as plants get bigger, because many costs (control systems, staff, roads, design) don't grow in proportion to size. That is economies of scale.

   </details>

7. <!-- q: mcq id="b9027f6b" -->
   Fifty shoemakers now work on one street, so a leather seller opens a shop there and leather gets cheaper for all of them. One of the shoemakers still makes only 10 pairs a day, as before. What lowered that shoemaker's costs?

   - [ ] Internal economies of scale
   - [x] External economies of scale
   - [ ] A lower cost-capacity exponent
   - [ ] Nothing, because a small firm can't gain from scale

   <details><summary>Answer</summary>

   External economies of scale. The shoemaker's own firm did not grow. The area around it did, and every shoemaker there gains.

   </details>

8. <!-- q: open id="e75a5e27" -->
   Briefly distinguish between internal and external economies of scale, with an example of each. (4 marks)

   <details><summary>Answer</summary>

   **Internal economies** are falls in unit cost that come from the firm itself growing, and they belong to that firm alone. Example: a bakery that doubles its output buys flour by the truck at a lower price.

   **External economies** are falls in unit cost that come from the whole industry or area growing, and every firm there gains, even a small one. Example: many fish farms open in one town, so a feed supplier and a cold store open there too.

   </details>

## Check your understanding: worked problems
<!-- bite: e1f08e87-ce0a-498f-a264-f16171f840a4 -->

Take a pen, a paper and a calculator for these.

1. <!-- q: exact id="1b4f4b56" answer="2726.88" sigfigs="4" tolerance="2" -->
   A fitted cost equation is $C = 420X^{0.55}$, with $X$ the tank volume in cubic metres. What is the estimated cost of a $30$ cubic metre tank, in the equation's money units?

   <details><summary>Answer</summary>

   $C = 420 \times 30^{0.55} = 420 \times 6.4924 \approx \mathbf{2{,}726.88}$.

   </details>

2. <!-- q: exact id="b01decb5" answer="155.95" sigfigs="4" tolerance="0.5" -->
   An $80$ MW plant cost ₦96 billion. Using capacity factoring with $n = 0.7$, estimate the cost of a $160$ MW plant, in billions of naira.

   <details><summary>Answer</summary>

   $C_2 = 96 \times \left(\frac{160}{80}\right)^{0.7} = 96 \times 2^{0.7} = 96 \times 1.6245 \approx \mathbf{₦155.95}$B.

   </details>

3. <!-- q: exact id="81400b66" answer="91" accept="₦91M|91M|₦91 million|91 million" -->
   A project cost ₦65 million when the index was $140$. The index is now $196$. What would the same project cost today, in millions of naira?

   <details><summary>Answer</summary>

   $C_{\text{new}} = 65 \times \frac{196}{140} = 65 \times 1.4 = \mathbf{₦91M}$.

   </details>

4. <!-- q: exact id="e8daec53" answer="470" accept="₦470M|470M|₦470 million|470 million" -->
   A detailed estimate lists equipment ₦310M, installation ₦85M, labour ₦52M, utilities ₦14M and testing ₦9M. What is the total estimate, in millions of naira?

   <details><summary>Answer</summary>

   $310 + 85 + 52 + 14 + 9 = \mathbf{₦470M}$.

   </details>

## Before moving on
<!-- bite: a9b74229-d6af-41f9-ad89-dd38fa53304e -->

You can estimate from a formula, scale a plant up or down, add a detailed estimate, and bring old prices to today. If you can explain why the big pot is not twice the price, move on.

**Next:** [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]]. We've said that a bigger plant makes each unit cheaper. But the same workers in the same plant also make each unit cheaper, only by doing it again and again. How much cheaper?

## Related
<!-- bite: 46d1bdd9-18b9-4a0a-809e-ae696a7a34f6 -->

- [[engineering-economics/19-cost-estimation-1|Cost Estimation 1]]: experts, comparisons and time series.
- [[engineering-economics/09-inflation-1|Inflation 1]]: how price indexes work.
- [[engineering-economics/32-production-2|Production 2]]: what economies of scale do to the average cost curve.
- [[engineering-economics/index|Engineering Economics]]: all the lessons in order.

## About this lesson
<!-- bite: 63c9403b-8149-466b-8563-2768cefeaa7d -->

Part 2 of 3 on cost estimation.

**Level:** Beginner.

**Covers:** parametric estimation, capacity factoring, economies of scale (internal and external), detailed estimation and the cost index, with five worked examples.

**Source:** the author's own GEG 501 note, section 8. The amounts are made-up numbers.
