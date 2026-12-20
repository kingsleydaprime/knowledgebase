---
id: 23ca6949-dc5a-40b5-8529-629e4df76e72
---

# Purchasing

**Purchasing buys the right materials, of the right quality, in the right quantity, at the right time and price, from the right supplier; its main calculation is whether a quantity discount is worth ordering more than the EOQ.**

## Before you start
<!-- bite: 3fdec1c0-0ecc-468a-a9e9-fa9d71b899ea -->

You should have worked through [[production-planning-and-inventory-control/13-inventory-costs|Inventory Costs]] and [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]] (the material control cycle).

After this lesson you will be able to:

1. state the objectives of purchasing and its procedure;
2. evaluate suppliers on more than price;
3. explain lead time and its parts;
4. decide an order size under quantity discounts.

## What purchasing is
<!-- bite: 015999f3-56c9-4f75-bbd7-89ace0c8ad1b -->

**Purchasing** is the function that obtains materials, parts, supplies and services from outside suppliers. Its objectives are often stated as the "five rights": the right **quality**, **quantity**, **time**, **price** and **source**. It also aims to keep good supplier relations, avoid duplication and waste, and support the firm's other functions.

In a factory, purchased materials are often more than half the cost of the product, so a small saving in purchasing is a large saving in profit.

## Think of it like this
<!-- bite: c6914acf-918e-4b53-94eb-7add82b1386a -->

Think of buying for a market stall. You can buy from the wholesaler at the far market cheaply but with a long trip and only in bulk, or from the nearer shop at a higher price but whenever you need. The cheapest price per item is not always the cheapest way to run the stall.

Where it stops matching: a factory signs contracts, checks quality on arrival, and must document every step for audit.

## The purchasing procedure
<!-- bite: eda824ce-48b6-41b5-802f-cf4bd9163b10 -->

1. **Recognise the need:** a purchase requisition from stores (stock at re-order level) or from a user department.
2. **Describe it:** specification, quantity, delivery date.
3. **Select suppliers:** from approved lists, or by inviting quotations or tenders.
4. **Analyse quotations** and choose (price, quality, delivery, terms).
5. **Place the purchase order.**
6. **Follow up** to make sure delivery is on time.
7. **Receive and inspect** the goods; reject or return any that fail.
8. **Check the invoice** against the order and the receiving report, and pass it for payment.
9. **Keep records** for the next purchase.

## Choosing suppliers
<!-- bite: 76b369f1-466f-440b-9aab-eb80bea6f409 -->

Price is one factor among several:

- quality and its consistency;
- delivery reliability and lead time;
- capacity and financial stability;
- after-sales service and technical support;
- location (transport cost and lead time);
- payment terms.

A **weighted scoring** method rates each supplier on each factor and multiplies by the factor's weight. Modern practice prefers **few, reliable suppliers** in long-term partnerships to many suppliers chosen on price each time.

## Lead time
<!-- bite: 325ab39a-da29-4918-a8c2-f5b638e0b69f -->

**Lead time** is the time from deciding to order until the goods are available for use. It includes raising the requisition, processing the order, the supplier's time to make or pick it, transport, and receiving and inspection. Lead time sets the re-order level: the longer and less predictable it is, the more stock is needed to cover it.

## Quantity discounts
<!-- bite: db057bc0-28aa-4145-bd25-9f36ae025823 -->

Suppliers often charge a lower unit price for larger orders. Then the purchase cost changes with $Q$, and the total annual cost is

$TC(Q) = (Q/2)\,iC + (D/Q)S + DC$

where $C$ is the unit price in force for that $Q$ and $i$ the holding cost as a fraction of price.

**Procedure:**

1. compute the EOQ at the **lowest** price; if that quantity qualifies for the price, stop: it is optimal;
2. otherwise move to the next higher price and compute its EOQ, until one is feasible (lies in its price range);
3. compute $TC$ at that feasible EOQ, and at the **minimum quantity** of every lower price break;
4. choose the quantity with the lowest $TC$.

## Worked example: the tyre order
<!-- bite: eb41f170-4d97-438e-b7be-ac4c9a50faaa -->

A dealer needs 25,000 tyres a year; ordering cost is ₦100 an order and holding cost 30 % of the price a year. Prices: 1–499 tyres ₦21.60; 500–999 ₦20.95; 1000 or more ₦20.90.

**Step 1.** At ₦20.90: $Q = \sqrt{2 \times 25000 \times 100 / (0.30 \times 20.90)} = 893$. That is below 1000, so not feasible at this price.

**Step 2.** At ₦20.95: $Q = \sqrt{2 \times 25000 \times 100 / (0.30 \times 20.95)} = 891.9$, inside 500–999: feasible.

## Worked example, continued: comparing the costs
<!-- bite: e0be35be-268a-4d9d-8bea-53b4ab62cf02 -->

**Step 3.**

- At $Q = 892$ and ₦20.95: $TC = (891.9/2)(6.285) + (25000/891.9)(100) + 25000(20.95) = 2802.9 + 2802.9 + 523750 = 529{,}355.80$ naira.
- At $Q = 1000$ and ₦20.90: $TC = (500)(6.27) + 25(100) + 25000(20.90) = 3135 + 2500 + 522500 = 528{,}135$ naira.

**Step 4.** ₦528,135 is less than ₦529,355.80, so **order 1000 tyres**. The extra holding cost of the bigger order (₦3135 − ₦2803 = ₦332) is far less than the price saving (₦0.05 × 25,000 = ₦1250).

## Seeing the price breaks
<!-- bite: d28f2613-eaca-4a45-9ebd-f085af8c7022 -->

![Total cost of tyres against order quantity under three price breaks: each price has its own curve, valid only in its range; the lowest feasible point is at the 1000 break, below the ₦20.95 curve at its EOQ of 892](images/ssg439-discount.svg)

Each price has its own cost curve, valid only in its range. The best point is either the bottom of a feasible curve or the left end of a cheaper curve.

## Common pitfalls
<!-- bite: d8bdb2d8-c157-4dc8-ae61-8a752f4dec0b -->

- Stopping at the first EOQ without checking it lies in its price range.
- Forgetting the purchase cost $DC$ in the total; it is what makes the discount worth having.
- Using one holding cost for all prices when it is a percentage: $H = iC$ changes with the price.

## Check your understanding
<!-- bite: 7e7fdb9e-9905-4194-8b54-702beadbf10e -->

1. <!-- q: mcq id="f421db16-fd57-4736-8fa5-2b2d79a6dd07" -->
   The EOQ at the lowest price is above that price's minimum quantity. What should you do?

   - [x] Order that EOQ: it is optimal
   - [ ] Check the higher prices as well
   - [ ] Order the minimum quantity of the lowest price
   - [ ] Order the EOQ at the highest price

   <details><summary>Answer</summary>

   A feasible EOQ at the lowest price cannot be beaten: lowest price and lowest ordering-plus-holding cost together.

   </details>

2. <!-- q: mcq id="66edb5ab-a989-4df8-ac0f-9ce32de2d6c4" -->
   Which is the first step of the purchasing procedure?

   - [ ] Placing the purchase order
   - [x] Recognising the need through a purchase requisition
   - [ ] Inspecting the goods
   - [ ] Checking the invoice

   <details><summary>Answer</summary>

   Purchasing starts with the requisition that records the need.

   </details>

3. <!-- q: open id="4ad0fcb3-d172-4033-a22a-0d27cb439834" -->
   Give four factors, other than price, for choosing a supplier.

   <details><summary>Answer</summary>

   Any four of: quality and consistency; delivery reliability and lead time; capacity and financial stability; service and technical support; location; payment terms.

   </details>

## Before moving on
<!-- bite: 2d3f8171-4607-4dec-aff3-6497d2f77a18 -->

You can run a purchase and decide whether a discount pays. **Next:** [[production-planning-and-inventory-control/16-material-requirements-planning|16 — Material Requirements Planning]].

## Related
<!-- bite: d7654bfc-8675-46ad-91c5-78c9eaaca25e -->

- [[production-planning-and-inventory-control/13-inventory-costs|Inventory Costs]]: the EOQ the discount method starts from
- [[logistics-and-supply-chains/index|Logistics and Supply Chains]]: purchasing within the supply chain

## About this lesson
<!-- bite: 1dc5f5fc-50bd-44bd-883a-2afda27b0327 -->

**Level:** Intermediate. **Covers:** objectives and procedure of purchasing, supplier selection, lead time, quantity discounts. **Sources:** the SSG 439 inventory slides (quantity discount model) and industrial engineering text; every number checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
