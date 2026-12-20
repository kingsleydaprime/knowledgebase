---
id: 9c08f64c-5125-4293-ae85-2eb026f7cd0c
---

# Inventory Policies by Hand

**Beyond the basic EOQ, four models cover most exam and shop-floor cases: the production-lot model (EPQ) when stock arrives gradually, the reorder point with safety stock when demand or lead time is random, the newsvendor for a single chance to order, and the continuous- and periodic-review policies that combine them.**

## Before you start
<!-- bite: fd34acb9-c30e-4c21-95d7-1fc6b8fc2663 -->

You should have worked through [[operations-research/18-inventory-models|Inventory Models]] (EOQ, reorder points, the newsvendor) and, for the SSG 439 setting, [[production-planning-and-inventory-control/13-inventory-costs|Inventory Costs]].

After this lesson you will be able to:

1. compute the economic production quantity, peak stock, run time and cycle time;
2. compute a reorder point when demand, or demand and lead time, are random;
3. solve a newsvendor problem with normal or discrete demand;
4. set a continuous-review $(Q, R)$ policy and a periodic-review order-up-to level.

## What an inventory policy is
<!-- bite: 37a73893-e204-4dcd-a557-b2081f13ec81 -->

An **inventory policy** answers two questions for an item: **when** to order and **how much**. The models differ in what they assume:

| Model | Stock arrives | Demand | Orders |
| :--- | :--- | :--- | :--- |
| EOQ | all at once | constant | repeated |
| EPQ (production lot) | gradually, at the production rate | constant | repeated |
| Reorder point with safety stock | all at once | random in the lead time | repeated |
| Newsvendor | all at once | random | **once** |
| $(Q, R)$ continuous review | all at once | random | when position reaches $R$ |
| Periodic review | all at once | random | every $r$ periods, up to $S$ |

## Think of it like this
<!-- bite: 99bfa6e5-bf5e-496c-a841-779476a5dde7 -->

Think of filling a bucket from a tap while someone scoops water out. If you pour a full jug in at once, that is EOQ. If the tap runs slowly while the scooping goes on, the level rises more slowly and never reaches the full jug: that is EPQ. If the scooper's speed varies, you start refilling earlier to be safe: that is safety stock.

Where it stops matching: water is free and never goes stale; stock costs money every day it waits.

## The production-lot model (EPQ)
<!-- bite: 45a57b21-c90b-4cd3-9c21-32fd401a0f69 -->

When you make the item yourself, it arrives at the production rate $p$ while demand $d$ continues ($p > d$). During a run, stock rises at $p - d$, so the peak is below $Q$:

- maximum stock $I_{\max} = Q(1 - d/p)$, average $I_{\max}/2$;
- $TC = \frac{Q}{2}(1 - d/p)H + \frac{D}{Q}S$;
- $Q^* = \sqrt{2DS/H} \times \sqrt{p/(p - d)}$;
- run time $= Q/p$; cycle time $= Q/d$.

$S$ here is the **set-up cost**: idle time of men and machines during set-up, scrap while setting up, and paperwork.

## Worked example 1: toy wheels
<!-- bite: 3485e4a1-7107-4a02-b901-6cbb04a21895 -->

A toy firm uses 48,000 wheels a year over 240 days, so $d = 200$ a day. It can make 800 a day. Set-up costs $S = 45$ and holding $H = 1$ a wheel a year.

- $Q^* = \sqrt{2 \times 48000 \times 45 / 1} \times \sqrt{800/600} = 2078.5 \times 1.1547 = 2400$ wheels.
- $I_{\max} = 2400(1 - 200/800) = 1800$.
- $TC = (1800/2)(1) + (48000/2400)(45) = 900 + 900 = 1800$ a year.
- Run time $= 2400/800 = 3$ days; cycle $= 2400/200 = 12$ days.

## Seeing the production lot
<!-- bite: 57483495-d08d-4999-b88b-2fd1da8cd8b7 -->

![Stock under the production-lot model for the toy wheels: during each 3-day run stock rises at 800 - 200 = 600 a day to a peak of 1800, then falls at 200 a day for 9 days; the cycle is 12 days](images/ssg439-epq.svg)

The peak is 1800, not 2400: 600 wheels are used during the run itself. That is why EPQ allows a bigger lot than EOQ for the same costs.

## Reorder point with random demand
<!-- bite: 3c218bfc-ab30-4eaa-ad1f-fc6f8abec110 -->

When demand per period is random (mean $\mu_D$, standard deviation $\sigma_D$) and the lead time $L$ is fixed:

$ROP = \mu_D L + z\sigma_D\sqrt{L}$

When the lead time is random too (mean $\mu_L$, standard deviation $\sigma_L$):

$ROP = \mu_D\mu_L + z\sqrt{\mu_L\sigma_D^2 + \mu_D^2\sigma_L^2}$

The **service level** is the probability of no stock-out during a lead time; $z$ is its normal percentile; the **risk** is $1 -$ service level.

## Worked example 2: the restaurant sauce
<!-- bite: 6ea89c8b-b797-476b-92a2-c969b4602236 -->

A restaurant uses 50 jars of sauce a week, standard deviation 3. The lead time is 2 weeks. It accepts a 10 % risk of running out ($z = 1.28$).

$ROP = 50 \times 2 + 1.28 \times 3\sqrt{2} = 100 + 1.28\sqrt{18} = 100 + 5.43 = 105.43$, so reorder at **106 jars**.

**If the lead time varies** with mean 2 weeks and standard deviation 0.5 week: $ROP = 100 + 1.28\sqrt{2 \times 9 + 50^2 \times 0.25} = 100 + 1.28\sqrt{643} = 132.46$, so **133 jars**. Lead-time variability costs far more safety stock (32 jars) than demand variability (5 jars) here.

## The newsvendor with normal and discrete demand
<!-- bite: f6bda351-1531-4705-84fc-af0b15e2dbf1 -->

For a single order: underage cost $c_s =$ price $-$ cost; overage cost $c_e =$ cost $-$ salvage value. Order the smallest $Q$ with $F(Q) \ge SL = c_s/(c_s + c_e)$.

**Worked example 3: newspapers.** Bought at 30c, sold at 75c, unsold returned for 5c. So $c_s = 45$, $c_e = 25$, $SL = 45/70 = 0.643$.

- **Normal demand**, mean 300, standard deviation 20: $z = 0.36$, $Q = 300 + 0.36 \times 20 = 307.2$, so order **308**.
- **Discrete demand** 200, 220, 300, 320, 340 with cumulative probabilities 0.1, 0.3, 0.7, 0.9, 1.0: the first value with $F \ge 0.643$ is 300 ($F = 0.7$), so order **300**.

## The (Q, R) continuous-review policy
<!-- bite: fe4cae93-3593-4684-831e-f75ead228dd4 -->

Watch the inventory position continuously; when it falls to $R$, order $Q$:

- $Q = \sqrt{2\mu_D S / h}$ (the EOQ, with weekly demand and weekly holding cost);
- $R = \mu_D L + z\sigma_D\sqrt{L}$ (reorder point covering the lead time);
- the stock never rises above about $R + Q$ (the order-up-to level).

## Worked example 4: TV sets
<!-- bite: 0229df52-8d2c-4f43-bb9a-9fcae946b4b1 -->

A shop sells TVs: ordering cost 4,500, unit cost 250, holding 18 % a year. Weekly demand has mean 44.58 and standard deviation 32.05; lead time 2 weeks; service level 97 % ($z = 1.88$).

- Weekly holding $h = 0.18 \times 250/52 = 0.87$.
- $Q = \sqrt{2 \times 44.58 \times 4500 / 0.87} = 679$ sets.
- $R = 44.58 \times 2 + 1.88 \times 32.05\sqrt{2} = 89.16 + 85.21 = 174.37$, so reorder at **175**.
- Order-up-to level about $175 + 679 = 854$.

## Periodic review
<!-- bite: c404c458-0b20-435e-844f-96f13326cb7c -->

Review stock every $r$ periods and order up to a **base-stock level** $S$:

$S = (r + \mu_L)\mu_D + z\sqrt{(r + \mu_L)\sigma_D^2 + \mu_D^2\sigma_L^2}$

The protection must cover the review period *plus* the lead time, so periodic review needs **more safety stock** than continuous review. In return, it needs no constant watching and lets orders to one supplier be grouped.

**TV shop, reviewed every 4 weeks** (fixed 2-week lead time): $S = 6 \times 44.58 + 1.88 \times 32.05\sqrt{6} = 267.48 + 147.59 = 415.07$, so order up to **416** at each review.

## Common pitfalls
<!-- bite: 75127ba9-bde5-4191-ad19-33588fcb61dd -->

- Using the EOQ peak $Q$ instead of $Q(1 - d/p)$ in the EPQ holding cost.
- Multiplying $\sigma_D$ by $L$ instead of $\sqrt{L}$ for a fixed lead time.
- Rounding a reorder point or newsvendor quantity down; round up to keep the service level.
- Mixing yearly holding cost with weekly demand in $(Q, R)$.

## Check your understanding
<!-- bite: fed51f23-98ca-47b2-a238-2878559bf3fa -->

1. <!-- q: exact id="a4b4939f-4a1e-4607-9fc5-0ba81b232cf0" answer="1200" -->
   A part is made at 600 a day and used at 200 a day. The lot is 1800. What is the maximum stock?

   <details><summary>Answer</summary>

   $1800(1 - 200/600) = 1800 \times 2/3 = 1200$.

   </details>

2. <!-- q: mcq id="db3e280f-0ee9-45d8-9f8f-7e1e5f1b5cd8" -->
   Why does periodic review need more safety stock than continuous review?

   - [x] It must protect against demand over the review period plus the lead time
   - [ ] It orders larger quantities
   - [ ] It ignores the lead time
   - [ ] Its holding cost is higher

   <details><summary>Answer</summary>

   Between reviews nobody looks at the stock, so the safety stock must cover $r + L$, not just $L$.

   </details>

3. <!-- q: exact id="f24ceba0-a100-4ecb-81dc-347c76f8695f" answer="0.75" -->
   A newsvendor item costs 20, sells for 50, and unsold items are sold off for 10. What is the optimal service level?

   <details><summary>Answer</summary>

   $c_s = 50 - 20 = 30$, $c_e = 20 - 10 = 10$; $30/(30 + 10) = 0.75$.

   </details>

## Before moving on
<!-- bite: 09bc3e9a-e093-4dc2-a7a8-26efb1fdaf7c -->

You can set every common inventory policy by hand. **Next:** [[operations-research/19-simulation|Simulation]], for systems too messy for any formula.

## Related
<!-- bite: 35ba1128-9c95-4165-aab1-ba45601812aa -->

- [[operations-research/18-inventory-models|Inventory Models]]: the derivations and code
- [[production-planning-and-inventory-control/ssg-439-question-bank|SSG 439 question bank]]: the inventory questions from the papers

## About this lesson
<!-- bite: 7115d278-68e7-4584-9d3e-c38ae2b68bdf -->

**Level:** Intermediate. **Covers:** the EPQ model, reorder points with random demand and random lead time, the newsvendor with normal and discrete demand, $(Q, R)$ continuous review, periodic review with an order-up-to level. **Sources:** the SSG 439 inventory slides and Du's inventory management slides; every number checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`. An optional part beside lesson 18.
