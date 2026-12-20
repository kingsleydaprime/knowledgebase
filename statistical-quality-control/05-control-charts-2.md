---
id: 18fc851f-6116-4c6a-be7d-69d302721ac1
---

# Control Charts 2: Attributes

**Attributes control charts watch counts instead of measurements: the p and np charts for defective units, and the c and u charts for defects.**

## Before you start
<!-- bite: f70ed9a6-6dfc-49f8-9574-457280c9bca5 -->

You should have read [[statistical-quality-control/04-control-charts-1|04 — Control Charts 1: Variables]] and the binomial and Poisson models in [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]].

After this lesson you will be able to:

1. choose between the p, np, c and u charts;
2. compute their centre lines and limits, including varying sample sizes;
3. read the charts and handle a negative lower limit;
4. state the assumptions behind them and what overdispersion does.

## What attributes charts are
<!-- bite: 3b2a141a-9fef-41a5-8a07-3c460270ce92 -->

Many checks give a count, not a measurement: a part passes or fails, a bill has an error or not, a panel has some number of scratches. How do you chart a count?

A **defect** (nonconformity) is one flaw. A **defective** (nonconforming unit) is a unit that fails because of one or more defects. A panel with 3 scratches and a dent has 4 defects but is 1 defective.

| Chart | Plots | Model | Centre | Limits |
|---|---|---|---|---|
| p | fraction defective; $n$ may vary | binomial | $\bar p$ | $\bar p \pm 3\sqrt{\bar p(1-\bar p)/n}$ |
| np | number defective; $n$ constant | binomial | $n\bar p$ | $n\bar p \pm 3\sqrt{n\bar p(1-\bar p)}$ |
| c | defects per unit; same-sized units | Poisson | $\bar c$ | $\bar c \pm 3\sqrt{\bar c}$ |
| u | defects per unit; units of varying size | Poisson | $\bar u$ | $\bar u \pm 3\sqrt{\bar u/n}$ |

Here $\bar p$ = total defectives ÷ total inspected, and $\bar u$ = total defects ÷ total units. If a lower limit comes out negative, set it to **0**.

## Think of it like this
<!-- bite: cdf6ab79-2228-4352-9bff-d3f041fcb43e -->

Think of marking exam scripts. You can count how many students failed (each script is a pass or a fail), or count the mistakes on each script (one script can have many). The first is a count of defectives, the second a count of defects, and each needs its own chart.

Where it stops matching: scripts are all about the same size, but rolls of cloth and invoices are not, which is why the u chart divides by the size of each unit.

## Choosing an attributes chart
<!-- bite: 177320c3-3ab8-43dd-a80c-c5a1c7cd5e4c -->

**Use a p chart** for pass/fail data, especially when sample sizes change. **Use a c chart** for counts of defects on units of the same size (flaws per metre of cloth, blemishes per car).

## Worked example 1: a p chart
<!-- bite: 1e61a178-096a-4dd7-9d8e-03f878849e62 -->

**Formula.** $\bar p \pm 3\sqrt{\bar p(1 - \bar p)/n}$.

**What we know:** each day 200 units are inspected; defectives on ten days are 9, 12, 8, 14, 10, 7, 11, 25, 9, 15. **What we want:** the limits and the verdict.

**Put in the values:** $\bar p = 120/2000 = \mathbf{0.06}$. $\sqrt{0.06 \times 0.94/200} = 0.0168$. UCL $= 0.06 + 0.0504 = \mathbf{0.1104}$, LCL $= \mathbf{0.0096}$. Day 8 has $25/200 = 0.125$, above the UCL: **out of control**. If its cause is found, drop it: $\bar p = 95/1800 = 0.0528$ and the revised limits are 0.0053 to 0.1002, with the other nine days inside.

## Seeing worked example 1
<!-- bite: 9c6c04a7-42cd-4dd8-9a42-1ffc51e58ca8 -->

![Worked example 1: a p chart for ten days of 200 units. Centre 0.06, limits 0.0096 and 0.1104. Day 8, at 0.125, is above the upper limit.](images/sqc-05-p.svg)

## Worked example 2: a p chart with varying sample sizes
<!-- bite: 195475b0-8f7d-4b51-bdd0-320b2d24fbe0 -->

**Formula.** The limits change with each day's $n$: $\bar p \pm 3\sqrt{\bar p(1-\bar p)/n_i}$.

**What we know:** five days with $n$ = 80, 120, 100, 150, 50 and defectives 4, 9, 5, 6, 6. **What we want:** each day's limits and verdict.

**Put in the values:** $\bar p = 30/500 = \mathbf{0.06}$. Upper limits: $n = 80$: 0.140; 120: 0.125; 100: 0.131; 150: 0.118; 50: **0.161**. The day fractions are 0.050, 0.075, 0.050, 0.040 and 0.120. The last looks high, but its small sample gives it the widest limit, and 0.120 < 0.161: **in control**. Lower limits are 0 except for $n = 150$ (0.0018).

## Seeing worked example 2
<!-- bite: aa67d1ad-f7e2-43c9-81f6-72a57b71564d -->

![Worked example 2: a p chart whose upper limit steps with the sample size, from 0.118 on the 150-unit day to 0.161 on the 50-unit day. Every day's fraction is inside its own limit.](images/sqc-05-p-varying.svg)

## Worked example 3: an np chart
<!-- bite: bbd3b406-450c-4242-aff0-ccd5fd7333f3 -->

**Formula.** $n\bar p \pm 3\sqrt{n\bar p(1 - \bar p)}$.

**What we know:** eight samples of 50 give 3, 1, 4, 2, 5, 0, 3, 2 defectives. **What we want:** the limits.

**Put in the values:** $n\bar p = 20/8 = \mathbf{2.5}$, so $\bar p = 0.05$. $\sqrt{2.5 \times 0.95} = 1.541$. UCL $= 2.5 + 4.62 = \mathbf{7.12}$; LCL $= 2.5 - 4.62 < 0$, so **0**. All counts are inside: in control. The np chart is easier for operators, who plot a count rather than a fraction.

## Seeing worked example 3
<!-- bite: f6aa548d-61ea-4415-9a8f-2eb98960befc -->

![Worked example 3: an np chart for eight samples of 50, with centre 2.5 defectives, upper limit 7.12 and lower limit 0. All points are inside.](images/sqc-05-np.svg)

## Worked example 4: a c chart
<!-- bite: e3458531-ac46-4530-a5fc-23efd5dcea9e -->

**Formula.** $\bar c \pm 3\sqrt{\bar c}$.

**What we know:** scratches on ten painted panels: 4, 6, 3, 5, 8, 2, 4, 5, 13, 4. **What we want:** the limits and verdict.

**Put in the values:** $\bar c = 54/10 = \mathbf{5.4}$. UCL $= 5.4 + 3\sqrt{5.4} = 5.4 + 6.97 = \mathbf{12.37}$; LCL negative, so 0. Panel 9 (13 scratches) is above: **out of control**. Without it, $\bar c = 41/9 = 4.56$ and the UCL becomes 10.96.

## Seeing worked example 4
<!-- bite: a5b0bb6d-f080-4f71-947a-a15df7505adf -->

![Worked example 4: a c chart for scratches on ten panels, centre 5.4 and upper limit 12.37. Panel 9, with 13 scratches, is above the limit.](images/sqc-05-c.svg)

## Worked example 5: a u chart
<!-- bite: e88fad27-0a5a-4379-8f08-1ace528a1cd2 -->

**Formula.** $\bar u \pm 3\sqrt{\bar u/n_i}$, with $n_i$ the size of unit $i$ in standard units.

**What we know:** five rolls of cloth of 1.0, 1.5, 0.8, 1.2 and 1.0 hundred square metres have 6, 10, 3, 9 and 7 defects. **What we want:** each roll's limits and verdict.

**Put in the values:** $\bar u = 35/5.5 = \mathbf{6.364}$ defects per 100 m². Upper limits: 13.93, 12.54, 14.82, 13.27, 13.93; lower limits 0 except 0.18 for the 1.5 roll. Defects per 100 m²: 6.00, 6.67, 3.75, 7.50, 7.00. All inside: **in control**.

## Seeing worked example 5
<!-- bite: a526ed01-60bf-47eb-8448-bec40a29d5e1 -->

![Worked example 5: a u chart for five rolls of cloth of different sizes, centre 6.36 defects per 100 square metres, with upper limits between 12.54 and 14.82. All points are inside.](images/sqc-05-u.svg)

## Assumptions and overdispersion
<!-- bite: a504259c-23ec-425b-9f55-54da1d5cc31a -->

1. The p and np charts assume a **binomial** model: independent units with the same chance of being defective.
2. The c and u charts assume a **Poisson** model: defects occur independently at a steady rate.
3. **Overdispersion** is when the real variation is bigger than the model allows (defects come in clusters, or $p$ drifts between batches). The limits are then too narrow and the chart gives too many false alarms. Fixes: Laney's p′ and u′ charts, or an individuals chart on the rates.

## Your turn: a c chart
<!-- bite: e730ebd9-6ae4-405e-938c-9d2cfc668790 -->

Flaws on sheets of glass average $\bar c = 9$. Find the c chart limits.

<details><summary>Check</summary>

$9 \pm 3\sqrt 9 = 9 \pm 9$: UCL **18**, LCL **0**.

</details>

## Common pitfalls
<!-- bite: 4a03fd15-7801-4e76-984e-3b37328e3c02 -->

1. **Using a c chart for defectives, or a p chart for defects.** Defectives (units) use p or np; defects (flaws) use c or u.
2. **Using an np chart when $n$ changes.** Use a p chart then.
3. **Using one set of limits for every day when $n$ varies.** Each $n$ has its own limits.
4. **Reporting a negative LCL.** Counts cannot be negative: use 0.
5. **Forgetting to recalculate after removing an out-of-control point with a known cause.**

## Check your understanding
<!-- bite: dd417737-1d02-45b8-bd52-27b9552a1323 -->

Try each one before you open the answer.

1. <!-- q: exact id="a5fd7f32-2363-4135-8988-6ee5a1415e81" answer="0.0988" sigfigs="3" -->
   A p chart has $\bar p = 0.04$ and $n = 100$. What is its UCL?

   <details><summary>Answer</summary>

   $0.04 + 3\sqrt{0.04 \times 0.96/100} = 0.04 + 0.0588 = 0.0988$.

   </details>

2. <!-- q: mcq id="99d70db2-10fe-4001-a807-a5edc8b58b2d" -->
   Which chart suits the number of errors on invoices of varying length?

   - [ ] p chart
   - [ ] np chart
   - [ ] c chart
   - [x] u chart

   <details><summary>Answer</summary>

   Errors are defects, and the "unit" size varies, so a u chart.

   </details>

3. <!-- q: mcq id="ec857b02-8862-4cea-a5c6-93aedd17e794" -->
   A c chart's lower limit comes out as −1.6. What do you use?

   - [x] 0
   - [ ] −1.6
   - [ ] 1.6
   - [ ] There is no chart

   <details><summary>Answer</summary>

   A count cannot be negative, so the LCL is 0.

   </details>

4. <!-- q: exact id="893d93de-b690-41c1-9ea0-322585eca516" answer="7.12" sigfigs="3" -->
   An np chart uses $n = 50$ and $\bar p = 0.05$. What is its UCL?

   <details><summary>Answer</summary>

   $2.5 + 3\sqrt{2.5 \times 0.95} = 7.12$.

   </details>

5. <!-- q: open id="95c10e08-91ed-4327-b874-e3d642b9715b" -->
   When is it advisable to use a p chart and when a c chart?

   <details><summary>Answer</summary>

   A p chart when the data are the fraction of units that are defective (pass/fail), particularly with varying sample sizes. A c chart when counting the number of defects on units of a constant size, such as flaws per metre of cloth or blemishes per car.

   </details>

## Before moving on
<!-- bite: 06c79274-6f30-4f11-9d82-a017137b107b -->

You can choose and compute p, np, c and u charts, with fixed or varying sample sizes. **Next:** [[statistical-quality-control/06-process-capability|06 — Process Capability]].

## Related
<!-- bite: a22f7a80-7c45-40c2-900c-dac7a34d954a -->

- [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]: the 2021/22 billing-statements p chart.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: 9faad377-ab03-4e27-9352-3797b7a62ef5 -->

**Level:** Intermediate. **Covers:** defects and defectives, p charts with fixed and varying samples, np, c and u charts, negative lower limits, assumptions and overdispersion. **Sources:** the SSG 432 lecture notes on attributes charts, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 paper.
