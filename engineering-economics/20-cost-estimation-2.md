---
id: c4219872-a374-4f0c-b2d5-862a3267cba0
---

# Cost Estimation 2: Parametric, Capacity and Detailed Estimates

**Parametric and capacity estimates work out a cost from a formula built on past data, and a detailed estimate adds up the cost of every component.**

## Before you start
<!-- bite: 0b7f59b8-b63f-4030-ae50-9c2f82c1a994 -->

You should know what cost estimation is and the judgement-based techniques from [[engineering-economics/19-cost-estimation-1|Cost Estimation 1]], and inflation and price indices from [[engineering-economics/09-inflation-1|Inflation 1]].

After this lesson you will be able to:

1. use a parametric cost equation C = aX^b;
2. scale a plant's cost with the capacity factoring (power-sizing) model, and explain economies of scale, both internal and external;
3. build a detailed estimate, and adjust an old cost for inflation with a cost index.

## What the quantitative techniques are
<!-- bite: e1801e84-da85-4850-af9f-975388f8777c -->

If doubling a plant's size does not double its cost, how do you scale a price properly? Remember the two limits of the judgement methods: they're subjective, and analogy assumes cost rises in proportion to size? The quantitative techniques fix both. They use a statistical relationship found from many past projects, so the estimate is less about one person's feeling.

We take them from quickest to most accurate: parametric, capacity factoring, then detailed. Then one tool every technique needs: adjusting old costs for inflation.

## Think of it like this
<!-- bite: 1fe9cc59-f9d8-4dc6-9003-274233057555 -->

A painter who has priced fifty rooms knows paint needed grows with wall area — but not in a straight line she can read off one room. From all fifty jobs she fits a rule: cost $=$ constant $\times$ (area)$^{0.6}$, say. Parametric estimation is that rule, built from many past projects instead of one memory: measure the driver, raise it to a fitted power, multiply.

**Where the analogy stops working.** Her fifty rooms share paint, brushes and wage rates; past projects may span years of inflation and different technologies. The fitted constants quietly assume those conditions hold — which is why old costs must first be indexed to today (the last bite) before any formula is fitted.

## Terms used in quantitative estimation
<!-- bite: 8a4a0dd0-31e9-4d6f-a56a-0d5dda03f34b -->

1. **Parametric estimation**: This is estimating cost from a fitted statistical relationship $C = aX^{b}$ between cost and a key parameter $X$ such as size or capacity.
2. **Cost-driving parameter ($X$)**: This is the measured quantity that drives cost — tank volume, plant capacity, road length.
3. **Capacity factoring**: This is also called power-sizing: $C_2 = C_1\left(\frac{Q_2}{Q_1}\right)^{n}$, scaling a known plant's cost by the capacity ratio raised to the exponent $n$ (usually $0.5$ to $0.8$).
4. **Economies of scale**: This is cost growing more slowly than capacity because $n < 1$: doubling size multiplies cost by $2^{n}$, not by $2$.
5. **Detailed (bottom-up) estimation**: This is breaking the project into components, estimating each, and adding up — the most accurate and slowest technique.
6. **Cost index**: This is a price index (CPI, construction cost index CCI, or PPI) used to scale an old cost to today: $C_{\text{new}} = C_{\text{old}} \times \frac{I_{\text{new}}}{I_{\text{old}}}$.

## B1. Parametric estimation
<!-- bite: 45a7c0b1-a2b9-412b-996d-2369f101c4dd -->

Parametric estimation uses a statistical relationship between cost and a key parameter such as size, capacity or power. Cost is a constant times the parameter raised to a power:

$$C = aX^{b}$$

X is the cost-driving parameter. a and b are constants found from historical data.

**Worked example 1: parametric, plain case.** **Formula.** $C = aX^{b}$.

**Knowns:** $a = 500$, $b = 0.6$, $X = 16$. **Want:** $C = ?$

## Worked example 1 continued: the curve and a fresh equation
<!-- bite: f5cee1b2-25e1-420e-9919-774796978086 -->

**Put in the values:** $C = 500 \times 16^{0.6} = 500 \times 5.27803 = \mathbf{2{,}639}$ (in the equation's money units).

![Parametric cost curve C equals 500 X to the power 0.6: cost rises with the parameter X but ever more slowly, reaching 2,639 at X equals 16 and about 5,278 at X equals 32, because the exponent 0.6 is below 1](images/ee-20-param-curve.svg)

The curve bends over because $b = 0.6 < 1$: each extra unit of $X$ adds less cost than the last. A fresh fitted equation behaves identically — $C = 185X^{0.72}$ at $X = 25$ gives $185 \times 25^{0.72} = 185 \times 10.15065 = \mathbf{₦1{,}877.97}$ in its units — the arithmetic is the same, only the fitted constants change.

- **Advantages:** more objective, good for preliminary design.
- **Limits:** needs reliable historical data and assumes stable cost relationships.

## B2. Capacity factoring (power-sizing model)
<!-- bite: 3a7fa548-f1fa-43c4-89d8-eb6626e9aeb4 -->

Capacity factoring is used when cost scales with capacity. You take the cost of a plant you know, and scale it by the ratio of the capacities raised to a power n:

$$C_2 = C_1\left(\frac{Q_2}{Q_1}\right)^{n}$$

n is the cost-capacity exponent, usually between 0.5 and 0.8.

**Worked example 2: capacity factoring, scaling up — and down.** **Formula.** $C_2 = C_1\left(\frac{Q_2}{Q_1}\right)^{n}$.

**Knowns:** a $100$ MW plant costs $C_1 = ₦120$B; estimate $Q_2 = 200$ MW at $n = 0.6$. **Want:** $C_2 = ?$

## Worked example 2 continued: scaling up, then down
<!-- bite: a32a723e-bfc3-4b9e-861f-7b444d5821d0 -->

**Put in the values:** $C_2 = 120 \times \left(\frac{200}{100}\right)^{0.6} = 120 \times 2^{0.6} = 120 \times 1.51572 = \mathbf{₦181.89\text{B}}$ (about ₦182B).

![Capacity factoring with exponent 0.6: a 100 MW plant costs 120 billion naira and a 200 MW plant is estimated at 182 billion naira, so doubling capacity multiplies cost by only about 1.52, the economies-of-scale effect](images/ee-20-capacity-bars.svg)

The slip case runs the same formula *downhill*: a $300$ MW plant costing ₦450B scaled to $120$ MW at $n = 0.65$ gives $450 \times (120/300)^{0.65} = 450 \times 0.55124 = \mathbf{₦248.06}$B. Fractional capacities and exponents below 1 punish careless rounding of the ratio first — compute $(Q_2/Q_1)^n$ at full precision, then multiply.

- **Advantages:** widely used, captures economies of scale.
- **Limits:** sensitive to the exponent you choose.

## Economies of scale
<!-- bite: 4114c8c9-fdf8-4f06-bb76-34035466c11f -->

Look at that answer again. Doubling the size does not double the cost: twice the power for about 1.5 times the money. That is the idea of **economies of scale**.

Why? A plant twice as big doesn't need twice the control room, twice the engineers or twice the access road. Many costs grow more slowly than capacity. Because n is less than 1, the formula builds that in. (Analogy estimation in [[engineering-economics/19-cost-estimation-1|lesson 19]] assumes n = 1, which is why it overestimates big projects.)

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

## C. Detailed (bottom-up) estimation
<!-- bite: 6cf5b3db-00c0-4fa9-bd0c-dc43b02417d4 -->

Detailed estimation is the most accurate technique. Break the project into components, estimate the cost of each, and add them up.

| Item | Cost (₦ million) |
| --- | --- |
| Equipment | 120 |
| Installation | 40 |
| Labour | 30 |
| Utility | 10 |
| **Total** | **200** |

- **Advantages:** high accuracy and good for final budgeting.
- **Limits:** time-consuming and needs a detailed design.

So in practice a project starts with judgement or parametric estimates and moves to a detailed estimate once the design is done.

## Worked example 3: building a detailed estimate bottom-up
<!-- bite: e5193f6b-f076-4faa-8a57-84fbcf57bc00 -->

**Formula.** $\text{Total} = \sum \text{component costs}$ — estimate every component, then add.

**Knowns:** a detailed design prices out as equipment ₦260M, installation ₦75M, labour ₦48M, utilities ₦17M and testing ₦10M. **Want:** the total estimate $=?$

## Worked example 3 continued: adding the components
<!-- bite: 2da7de95-5f30-4d5a-89f1-87eff7c69494 -->

**Put in the values:** $\text{Total} = 260 + 75 + 48 + 17 + 10 = \mathbf{₦410M}$.

![A detailed bottom-up estimate totalling 410 million naira: equipment 260, installation 75, labour 48, utilities 17 and testing 10, each component costed separately and added up](images/ee-20-detailed.svg)

Same arithmetic as the table above (120+40+30+10 = 200) with fresh components — the method is the addition, the accuracy comes from the design behind each line, not from the summing.

## Adjusting old costs for inflation (cost index method)
<!-- bite: 89fec76d-5471-4f9c-a046-5df64219347c -->

All these techniques use historical cost data, but prices have changed since then, so you adjust with an index. The new cost is the old cost scaled by how much the index has risen:

$$C_{new} = C_{old} \times \frac{I_{new}}{I_{old}}$$

**Worked example 4: adjusting an old cost.** **Formula.** $C_{\text{new}} = C_{\text{old}} \times \frac{I_{\text{new}}}{I_{\text{old}}}$.

**Knowns:** a project cost ₦80M in 2018 when the index was $150$; in 2024 the index is $210$. **Want:** today's cost $=?$

## Worked example 4 continued: scaling by the index
<!-- bite: 7ed026d1-fb88-499c-9cde-0c85a4ef7511 -->

**Put in the values:** $C_{\text{new}} = 80 \times \frac{210}{150} = 80 \times 1.4 = \mathbf{₦112M}$.

## Seeing worked example 4
<!-- bite: 2ac16e8f-5520-4e3c-adf9-02f2f42849d0 -->

![Adjusting an old cost by a cost index: a project costing 240 million naira when the index was 175 costs 432 million naira when the index is 315, the old cost scaled by the ratio 315 over 175](images/ee-20-index.svg)

Fresh figures, identical step: ₦240M at index $175$, index now $315$: $240 \times \frac{315}{175} = 240 \times 1.8 = \mathbf{₦432M}$ — the picture's pair. Always divide new by old in that order; reversing the ratio deflates a cost that inflation has raised.

Common indexes: consumer price index (CPI), construction cost index (CCI) and producer price index (PPI). This connects to inflation in [[engineering-economics/09-inflation-1|lesson 09]].

Every technique so far assumes the cost per unit is fixed. But a factory gets faster at a job the more times it does it, so the 100th unit costs less than the 1st. That's the learning curve, in the next lesson.

## Common pitfalls
<!-- bite: 59081f13-77e0-4efa-a794-8c4a572e0a52 -->

1. **Confusing the exponent with the multiplier.** In $C = aX^{b}$ the fitted $b$ (often $0.5$–$0.8$) is not a percentage markup; $16^{0.6} \approx 5.28$, not $16 \times 0.6$.
2. **Scaling by capacity ratio alone (analogy, $n=1$) when the data says otherwise.** Doubling capacity at $n=0.6$ costs $\times1.52$, not $\times2$ — worked example 2. [[engineering-economics/19-cost-estimation-1|Lesson 19]]'s straight proportion is the $n=1$ special case.
3. **Rounding the ratio or the power early.** $(200/100)^{0.6}$ rounded to $1.5$ before multiplying moves the answer by percent-level amounts on billion-naira plants. Full precision until the final figure.
4. **Indexing in the wrong direction.** $C_{\text{new}} = C_{\text{old}} \times I_{\text{new}}/I_{\text{old}}$ — new over old. Reversed, an inflation-raised cost gets deflated.
5. **Mixing indices.** CPI, CCI and PPI measure different baskets. A construction estimate adjusted by CPI inherits consumer-goods inflation, not building-cost inflation.
6. **Calling a parametric fit "detailed".** A fitted curve is only as good as its historical data range. Extrapolating $C=aX^b$ far beyond the observed $X$ values is analogy in disguise.

## Limits: formulas fitted to the past
<!-- bite: bd441c00-7dd1-46de-bebb-2f16d786d4e0 -->

- **Parametric and capacity methods assume the past relationship holds.** Stable technology, similar sites, indexed prices. Break any of those and the fitted constants quietly expire.
- **The exponent is the sensitive choice.** Capacity factoring's answer moves with $n$: at $n=0.5$ doubling costs $\times1.41$, at $n=0.8$ it costs $\times1.74$. State the $n$ and where it came from, every time.
- **Detailed estimation buys accuracy with time and design.** It is the right tool at contract stage and an expensive pretence at idea stage, when there is nothing detailed to bottom-up yet.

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

Work each one out on paper first, then type your answer.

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

You can use a parametric equation, scale a plant's cost by capacity, tell internal economies of scale from external ones, build a detailed estimate and adjust an old cost with an index. **Next:** [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]]: the learning curve, and why estimates go wrong.

## Related
<!-- bite: 46d1bdd9-18b9-4a0a-809e-ae696a7a34f6 -->

- Previous: [[engineering-economics/19-cost-estimation-1|19 — Cost Estimation 1]] — judgement-based estimates that these formulas objectify.
- [[engineering-economics/index|Engineering economics map]]

## About this lesson
<!-- bite: 63c9403b-8149-466b-8563-2768cefeaa7d -->

**Level:** Beginner. **Covers:** parametric estimation, capacity factoring, economies of scale (internal and external), detailed (bottom-up) estimation, and the cost index method, in four formula-first worked examples (the fitted parametric curve, capacity scaling up and down, a fresh bottom-up build-up, and index adjustment), each pictured, with pitfalls and limits bites and a worked-problems quiz.

**Where it sits:** part 2 of 3 on cost estimation.

**Source:** the author's own GEG 501 note, section 8.
