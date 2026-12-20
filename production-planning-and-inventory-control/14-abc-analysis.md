---
id: 9d9c7630-0787-489d-b380-18943309c866
---

# ABC Analysis

**ABC analysis ranks stock items by annual usage value (demand × unit cost) so that a few high-value A items get tight control, B items moderate control and the many low-value C items simple control: "Always Better Control".**

## Before you start
<!-- bite: 1d10f828-2777-452e-93bb-5915ed6bbd7a -->

You should have worked through [[production-planning-and-inventory-control/13-inventory-costs|Inventory Costs]].

After this lesson you will be able to:

1. carry out an ABC analysis from demand and unit costs;
2. set the control policy for each class;
3. describe VED, FSN and HML analysis and when each is used.

## What ABC analysis is
<!-- bite: 4de0b633-a7d7-4b59-a0fa-b6a30bd5f195 -->

A store may hold thousands of items, and it cannot count, forecast and chase every one with the same care. ABC analysis is **selective control** based on the Pareto principle: a small share of items accounts for most of the money.

| Class | Share of items | Share of annual value | Control |
| :--- | :--- | :--- | :--- |
| A | about 10–20 % | about 50–80 % | tight: frequent review, accurate forecasts, small frequent orders, close supplier follow-up, senior attention |
| B | about 20–30 % | about 20–30 % | moderate: periodic review, standard rules |
| C | about 50–80 % | about 10–20 % | simple: large infrequent orders, two-bin system, generous safety stock |

The exact cut-offs vary between texts; what matters is the ranking.

## Think of it like this
<!-- bite: bedb0ee4-9767-4a19-a21d-b30347f30cbb -->

Think of your household spending. Rent and school fees are a few items that take most of the money, so you plan them carefully (A). Food and transport are in between (B). Matches, salt and pens are many small items you buy in bulk without a second thought (C).

Where it stops matching: a cheap item can still be critical. A ₦50 seal that stops a whole line is a C item by value but vital to production, which is why other classifications exist.

## The steps
<!-- bite: 9e47c2b0-70ac-4007-be07-830508bbbfec -->

1. For each item, compute **annual usage value** $=$ annual demand $\times$ unit cost.
2. Rank the items from highest value to lowest.
3. Compute each item's share of the total value, and the **cumulative** share down the list.
4. Draw the cut-offs: the top items up to about 70 % (or the stated split) are A, the next to about 90 % are B, the rest are C.
5. Set a control policy for each class.

## Worked example: ten items
<!-- bite: c1dc6c71-dad3-4157-b93e-3dc87ad274be -->

| Item | Annual demand | Unit cost (₦) | Annual value (₦) |
| :--- | ---: | ---: | ---: |
| P1 | 1,500 | 12 | 18,000 |
| P2 | 350 | 20 | 7,000 |
| P3 | 4,000 | 0.50 | 2,000 |
| P4 | 50 | 100 | 5,000 |
| P5 | 1,500 | 1 | 1,500 |
| P6 | 800 | 30 | 24,000 |
| P7 | 4,000 | 0.25 | 1,000 |
| P8 | 100 | 8 | 800 |
| P9 | 800 | 0.50 | 400 |
| P10 | 1,500 | 0.20 | 300 |

Total annual value: ₦60,000.

## Worked example, continued: ranking and classes
<!-- bite: 1fa7efcc-be08-4e26-80d8-6aeb2f4c412a -->

| Rank | Item | Value (₦) | % of value | Cumulative % | Class |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 1 | P6 | 24,000 | 40.0 | 40.0 | A |
| 2 | P1 | 18,000 | 30.0 | 70.0 | A |
| 3 | P2 | 7,000 | 11.7 | 81.7 | B |
| 4 | P4 | 5,000 | 8.3 | 90.0 | B |
| 5 | P3 | 2,000 | 3.3 | 93.3 | C |
| 6 | P5 | 1,500 | 2.5 | 95.8 | C |
| 7 | P7 | 1,000 | 1.7 | 97.5 | C |
| 8 | P8 | 800 | 1.3 | 98.8 | C |
| 9 | P9 | 400 | 0.7 | 99.5 | C |
| 10 | P10 | 300 | 0.5 | 100.0 | C |

## Reading the classes
<!-- bite: 01b17444-f96b-4cc5-b79c-f4c631db7c99 -->

**A:** P6, P1 (20 % of items, 70 % of value). **B:** P2, P4 (20 % of items, 20 %). **C:** the other six (60 % of items, 10 %).

Notice that P3 and P7 have the highest demand (4,000 each) yet are C items: usage *value*, not quantity, decides the class.

## Seeing the Pareto curve
<!-- bite: 374fb46e-2548-4add-91e3-f911605d8628 -->

![ABC analysis of ten items: two items (20 % of items) give 70 % of annual value (class A), the next two give 20 % (class B), and the last six (60 % of items) only 10 % (class C)](images/ssg439-abc.svg)

The curve rises steeply over the A items and flattens over the C items. The flatter the tail, the more the store can save by simplifying C control.

## Other selective controls
<!-- bite: dc2e8654-0740-402d-b24d-855e1049e2cc -->

- **VED** (vital, essential, desirable), by how critical the item is to production. Used for spare parts: a vital spare is stocked even if cheap and slow-moving.
- **FSN** (fast, slow, non-moving), by how often the item is issued. Picks out dead stock to clear.
- **HML** (high, medium, low), by unit price. Decides who may authorise a purchase.

They are often combined: an A item that is also vital gets the closest control of all; a C item that is non-moving is a candidate for disposal.

## Common pitfalls
<!-- bite: 3e0d3e2f-0c85-4d6b-99f2-7a5d9e2511ac -->

- Ranking by quantity or by unit price alone. Rank by annual value, the product of the two.
- Forgetting to show the cumulative percentage column; the classes are read from it.
- Treating C items as unimportant. They are cheap to control, not unimportant; VED catches critical ones.

## Check your understanding
<!-- bite: ad3d0096-b4b0-497a-8ad3-88a59a06aa7c -->

1. <!-- q: mcq id="77950668-d5cd-49d2-bc2a-3df02f09c9e2" -->
   Which item has the highest annual usage value?

   - [ ] 10,000 units a year at ₦1 each
   - [x] 500 units a year at ₦40 each
   - [ ] 2,000 units a year at ₦5 each
   - [ ] 50 units a year at ₦150 each

   <details><summary>Answer</summary>

   Values: ₦10,000; ₦20,000; ₦10,000; ₦7,500. The second is highest.

   </details>

2. <!-- q: mcq id="7b9220c3-1f9a-42a5-8775-ad1ceabf2e21" -->
   Which control suits a C item?

   - [ ] Weekly review by a senior buyer
   - [ ] Small, frequent orders
   - [x] Large infrequent orders with a simple two-bin system
   - [ ] Daily cycle counts

   <details><summary>Answer</summary>

   C items are cheap, so simple rules and bulk orders cost less than close control.

   </details>

3. <!-- q: open id="26a52ea2-3563-4512-be69-50da797808e2" -->
   A ₦200 sensor is a C item by value but its failure stops the line. Which classification flags it, and how should it be stocked?

   <details><summary>Answer</summary>

   VED: it is vital. Keep a protective safety stock of it despite its low value.

   </details>

## Before moving on
<!-- bite: 32963965-09b7-4508-909c-6f4d67a29cb0 -->

You can rank items and set the control for each class. **Next:** [[production-planning-and-inventory-control/15-purchasing|15 — Purchasing]].

## Related
<!-- bite: 3d2acd13-0d6e-4851-aa69-32829aec8e93 -->

- [[production-planning-and-inventory-control/11-inventory-in-manufacturing-and-distribution|Inventory in Manufacturing and Distribution]]: the other techniques of inventory control

## About this lesson
<!-- bite: 810537ff-9dda-4844-8afa-77eec54a9bc8 -->

**Level:** Introductory. **Covers:** ABC analysis (steps, classes, control policies), the Pareto curve, VED, FSN and HML analysis. **Sources:** the SSG 439 class notes and inventory slides; the ten-item example is added, and its numbers checked and picture drawn by `scripts/diagrams/ppc_ssg439.py`.
