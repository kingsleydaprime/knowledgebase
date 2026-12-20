---
id: 3e384973-e35b-40a9-a246-3f49e2155300
---

# Inventory Costs

**Inventory carries four kinds of cost: ordering (or set-up), holding (carrying), shortage and purchase. Ordering cost falls and holding cost rises as order size grows, and the economic order quantity is the size where their total is least.**

## Before you start
<!-- bite: 4676d6bc-32ec-4325-8ff4-cc285c1106ef -->

You should have worked through [[production-planning-and-inventory-control/12-objectives-and-planning-levels|Objectives and Planning Levels]].

After this lesson you will be able to:

1. name and explain the four inventory costs;
2. write the annual cost of an ordering policy;
3. state the EOQ model and its assumptions;
4. compute the EOQ, the number of orders, the cycle time and the total cost, as the SSG 439 papers ask.

## What the costing types are
<!-- bite: d53a6b31-54b2-4cf7-b5a8-878d60fa4032 -->

- **Ordering cost** $S$ (or set-up cost, if you make the item yourself): the fixed cost of each order, whatever its size: paperwork, phone calls, transport, receiving and inspection; for a set-up, idle time of men and machines and scrap during set-up.
- **Holding (carrying) cost** $H$ per unit per year: the capital tied up, storage space, insurance, taxes, deterioration and obsolescence. Put simply, it is money tied down while the stock loses value. Often stated as a percentage $i$ of the unit price: $H = iC$.
- **Shortage (stock-out) cost**: lost sales, idle production, rush orders and lost goodwill.
- **Purchase (acquisition) cost**: the price of the goods, $D \times C$ a year; it matters when the price depends on order size.

## Think of it like this
<!-- bite: 84aacab4-990d-4145-a3ba-f4334b39d9ab -->

Think of buying fuel for a generator. Going to the filling station every day costs time and transport each trip (ordering cost). Buying a whole drum at once saves trips but ties up money and the fuel may be stolen or go stale (holding cost). Running out during a blackout is worse than either (shortage cost).

Where it stops matching: the factory buys thousands of items, and needs a rule it can compute for each one rather than a feeling.

## The annual cost of an order size
<!-- bite: 94d5fde3-1e31-4c44-a406-75a6190e8ceb -->

Suppose annual demand $D$ is steady, each order is for $Q$ units, and orders arrive all at once just as stock runs out. Stock falls from $Q$ to 0 each cycle, so the average stock is $Q/2$.

- Annual holding cost $= (Q/2) H$.
- Number of orders a year $= D/Q$, so annual ordering cost $= (D/Q) S$.
- Total $TC = (Q/2)H + (D/Q)S$, plus $DC$ if the purchase cost is included.

Holding cost rises with $Q$; ordering cost falls. Their sum is a U-shaped curve.

## The EOQ model and its assumptions
<!-- bite: 294c45e0-2bbe-49f3-856d-9a51abb3f522 -->

The **economic order quantity** is the $Q$ at the bottom of the U, where holding cost equals ordering cost:

$Q^* = \sqrt{2DS/H}$

Then the number of orders is $N = D/Q^*$, the cycle time is $T = Q^*/D$ (in years; multiply by working days), and the minimum total cost is $\sqrt{2DSH}$.

## The EOQ assumptions
<!-- bite: 9f77777b-b7b9-4937-a881-0d8dbccb3d3f -->

The EOQ formula is only as good as the picture behind it. The model assumes:

1. annual demand is known and constant;
2. lead time is known and constant (or zero);
3. the whole order arrives at once;
4. ordering cost per order is fixed;
5. holding cost per unit per year is fixed;
6. no shortages are allowed;
7. no quantity discounts;
8. a single item, over a long horizon.

## Seeing the cost curves
<!-- bite: d6a76fba-259f-43a0-8f5b-e7a1aa672a7f -->

![Annual costs against order quantity for D = 10,000, S = ₦50, H = ₦2: holding cost rises in a straight line, ordering cost falls, and the total is lowest at Q = 707 where the two are equal at ₦707 each](images/ssg439-eoq-costs.svg)

The bottom of the total curve is flat. Ordering 20 % more than the EOQ raises total cost by under 2 %, so EOQ is forgiving of rough cost estimates.

## Worked example 1: 2024/25 Q1c
<!-- bite: ddcdaf6a-5849-4759-bc12-00fec748c069 -->

Annual demand 10,000 units, ordering cost ₦50 an order, holding cost ₦2 a unit a year.

**(i) EOQ.** $Q^* = \sqrt{2 \times 10000 \times 50 / 2} = \sqrt{500000} = 707.1 \approx 707$ units.

**(ii) Orders a year.** $10000/707.1 = 14.1$, about 14 orders.

Check: holding $= (707.1/2)(2) = 707.1$; ordering $= 14.14 \times 50 = 707.1$. Equal, as they must be at the EOQ.

## Worked example 2: 2024/25 Q2b
<!-- bite: 702b35ee-cda9-4015-afd9-20c39cf74884 -->

A factory uses 5,000 units a year; ordering costs ₦40 an order and holding ₦5 a unit a year.

**(i) EOQ.** $Q^* = \sqrt{2 \times 5000 \times 40 / 5} = \sqrt{80000} = 282.8 \approx 283$ units.

**(ii) Total cost of inventory management.** $TC = (282.8/2)(5) + (5000/282.8)(40) = 707.1 + 707.1 = ₦1414.21$ a year. (Purchase cost is not included because no unit price is given.)

## Worked example 3: the tyre dealer
<!-- bite: 6d38684b-9d75-4c89-a998-e1b56c6ad8c6 -->

A dealer sells 9,600 tyres a year over 288 working days. Holding cost is ₦16 a tyre a year and ordering cost ₦75 an order.

- $Q^* = \sqrt{2 \times 9600 \times 75 / 16} = \sqrt{90000} = 300$ tyres.
- Orders a year: $9600/300 = 32$.
- Cycle: $288/32 = 9$ working days between orders.
- Total: $150 \times 16 + 32 \times 75 = 2400 + 2400 = 4800$ naira a year.

## Common pitfalls
<!-- bite: af372fca-b6da-45e9-a5af-8b09309a73d6 -->

- Using monthly demand with an annual holding cost. Put $D$ and $H$ on the same time base.
- Forgetting that $H$ given as a percentage must be multiplied by the unit price.
- Writing total cost as $Q \times H$ instead of $(Q/2)H$: the average stock is half the order.

## Check your understanding
<!-- bite: 27e1b3dd-9031-4c2e-b3fa-e03d6b5c69a9 -->

1. <!-- q: exact id="5c25b031-ebeb-43c3-9249-a1bccd871cff" answer="400" -->
   $D = 8000$ a year, $S = ₦100$, $H = ₦10$ a unit a year. What is the EOQ?

   <details><summary>Answer</summary>

   $\sqrt{2 \times 8000 \times 100 / 10} = \sqrt{160000} = 400$.

   </details>

2. <!-- q: mcq id="3693e01d-5b3c-49bb-b4b9-5d29ef3535f4" -->
   Which is part of holding cost?

   - [ ] The clerk's time to raise a purchase order
   - [x] Insurance on stock in the warehouse
   - [ ] Sales lost when stock runs out
   - [ ] The invoice price of the goods

   <details><summary>Answer</summary>

   Insurance on stored goods is a carrying cost. The others are ordering, shortage and purchase costs.

   </details>

3. <!-- q: open id="76163297-5851-44f9-ad1d-bbfe84cd3b6e" -->
   Give four assumptions of the basic EOQ model.

   <details><summary>Answer</summary>

   Any four of: constant known demand; constant lead time; whole order arrives at once; fixed ordering cost; fixed holding cost per unit; no shortages; no quantity discounts; one item.

   </details>

## Before moving on
<!-- bite: 5b4bcbf0-cac6-4358-827b-050117eb39d4 -->

You can name every inventory cost and find the order size that balances them. **Next:** [[production-planning-and-inventory-control/14-abc-analysis|14 — ABC Analysis]], deciding which items deserve this much care.

## Related
<!-- bite: e47e4c35-5bf7-414d-9262-6eeed8bf048b -->

- [[operations-research/18-inventory-models|Inventory Models]]: the EOQ derived and coded, and why it is so forgiving
- [[operations-research/18a-inventory-policies-by-hand|Inventory Policies by Hand]]: production lots, safety stock and random demand, with the SSG 439 examples

## About this lesson
<!-- bite: 84c536ff-713c-4a88-abc5-7e66d8327d98 -->

**Level:** Intermediate. **Covers:** ordering, holding, shortage and purchase costs; the annual cost of an order size; the EOQ and its assumptions; orders, cycle time and total cost (SSG 439 2024/25 Q1b, Q1c, Q2b). **Sources:** the SSG 439 inventory slides and Du's slides; every number checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
