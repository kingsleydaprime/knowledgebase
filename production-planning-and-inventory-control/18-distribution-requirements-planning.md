---
id: a1d78fca-b42d-4f5b-9e16-48c1e832bd6c
---

# Distribution Requirements Planning

**Distribution requirements planning (DRP) applies MRP's time-phased logic to a distribution network: each depot's forecast and stock give its planned orders, and those orders become the requirements of the warehouse and the factory that supply it.**

## Before you start
<!-- bite: 29be9cda-9a02-407c-9133-92a4bfa6ff8c -->

You should have worked through [[production-planning-and-inventory-control/16-material-requirements-planning|Material Requirements Planning]].

After this lesson you will be able to:

1. explain what DRP does and how it links distribution to production;
2. compute a depot's planned receipts and planned order releases;
3. roll depot orders up into a central warehouse's requirements;
4. explain echelon inventory;
5. choose a supply chain design for a product's demand and value.

## What DRP is
<!-- bite: 6e58fc21-262b-4b77-a040-fcb80f46afd8 -->

A distribution network has a **factory**, one or more **central warehouses**, and **depots** (or distribution centres) near customers. Customer demand at the depots is independent and must be forecast. But the demand on the central warehouse is **dependent**: it is exactly what the depots order from it.

**DRP** plans each depot period by period like an MRP record: forecast (gross requirement), stock on hand, safety stock, order quantity and transit lead time, giving **planned order releases**. Adding the planned orders of all depots gives the gross requirements of the warehouse above, and so on up to the factory's master schedule.

## Think of it like this
<!-- bite: 4b627a37-c321-477a-8cc0-4357f89ddfb2 -->

Think of a soft-drink company with depots in Lagos and Abuja. Each depot manager knows next month's likely sales and what is in the yard. Rather than the factory guessing national demand, each depot says "I will need a truckload in week 2 and week 4", and the factory adds up the trucks.

Where it stops matching: depots compete for scarce stock when the factory is short, so DRP also needs rules for sharing out a shortage fairly.

## The DRP record
<!-- bite: 8f9b1fcc-5a2f-4528-ae40-67bf00fb0607 -->

For each depot and period:

1. **Gross requirements** = forecast demand.
2. **Projected on hand** = last period's stock + planned receipts − gross requirements.
3. If projected stock would fall **below safety stock**, schedule a **planned receipt** of one order quantity in that period.
4. **Planned order release** = the receipt moved earlier by the **transit lead time**.

## Worked example: two depots
<!-- bite: 106c8c30-a482-45a9-a97a-08542379aede -->

**Lagos depot.** Forecast for weeks 1 to 6: 120, 120, 130, 130, 140, 140. On hand 300, safety stock 50, order quantity 300, transit lead time 1 week.

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Forecast | 120 | 120 | 130 | 130 | 140 | 140 |
| Planned receipts | | | 300 | | 300 | |
| Projected on hand (300) | 180 | 60 | 230 | 100 | 260 | 120 |
| Planned order releases | | 300 | | 300 | | |

In week 3, stock would fall to $60 - 130 = -70$, below 50, so 300 arrive in week 3, ordered in week 2.

## Worked example, continued: Abuja and the warehouse
<!-- bite: 17d5cc73-3633-4c64-bf0f-b778282b8022 -->

**Abuja depot.** Forecast 80, 80, 90, 90, 90, 100; on hand 200, safety stock 40, order quantity 250, lead time 2 weeks.

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Forecast | 80 | 80 | 90 | 90 | 90 | 100 |
| Planned receipts | | | 250 | | 250 | |
| Projected on hand (200) | 120 | 40 | 200 | 110 | 270 | 170 |
| Planned order releases | 250 | | 250 | | | |

In week 2 stock is exactly 40, the safety level, so no order is needed yet; week 3 would drop below it.

**Central warehouse gross requirements** = Lagos releases + Abuja releases: week 1: 250; week 2: 300; week 3: 250; week 4: 300.

## Seeing the network
<!-- bite: 1f3dfa6d-f93d-4558-9d62-90ad5b3a3bd1 -->

![Distribution requirements planning: the planned orders of the Lagos and Abuja depots add up to the gross requirements of the central warehouse (250, 300, 250, 300 in weeks 1 to 4), which in turn feed the factory master schedule](images/ssg439-drp.svg)

Requirements flow up the network; stock flows down. The warehouse then runs its own DRP record on these requirements, and its planned orders enter the factory's master production schedule.

## Echelon inventory
<!-- bite: 8b36d9ec-28cf-480d-b250-5f7f4bb620d1 -->

The **echelon inventory** of a stage is all the stock at that stage **and everywhere downstream of it**, including stock in transit. A warehouse's echelon inventory is its own stock plus the stock at the depots it supplies and in the trucks between. Planning on echelon stock stops each stage from ordering as if the stock just downstream did not exist, which is one cause of the **bullwhip effect** (orders swinging more wildly the further they are from the customer).

## Choosing a supply chain design
<!-- bite: 09bad341-9c69-4a52-91e2-f7249cb5a850 -->

A 2024/25 question: a new product has **high demand uncertainty**, a **high value-to-weight ratio**, a **short life cycle** and **high transport costs**. What supply chain suits it?

**Answer: a responsive (agile) supply chain.**

1. **Centralise inventory** at one hub, which pools uncertain demand and needs less safety stock than many depots.
2. **Ship fast (air) from the hub**: the high value-to-weight ratio makes fast transport affordable per unit of value, and it beats obsolescence over a short life cycle.
3. **Postponement**: keep a generic product and configure it close to the customer once demand is known.
4. **Flexible or multiple suppliers** and **small batches**.
5. **Share information** and sense demand from point-of-sale data; **build to order** where possible.

A low-value, heavy, steady product would suit the opposite, an **efficient** chain: decentralised stock near customers and cheap, slow transport.

## Common pitfalls
<!-- bite: dcf5b60d-2499-48c2-a52d-4e101a77733f -->

- Forecasting the central warehouse's demand separately. It is the sum of the depots' planned orders.
- Ordering when stock reaches exactly the safety level. The rule is to order when it would fall *below*.
- Recommending air freight for a cheap, heavy product.

## Check your understanding
<!-- bite: 28cbdcee-06ca-4075-bef5-c436f54fc700 -->

1. <!-- q: mcq id="94e54837-42ec-4154-b21a-8fbc018bb0c1" -->
   Where does a central warehouse's demand come from under DRP?

   - [ ] Its own forecast of national sales
   - [x] The planned order releases of the depots it supplies
   - [ ] The factory's master schedule
   - [ ] Last year's shipments

   <details><summary>Answer</summary>

   The depots' planned orders: dependent demand.

   </details>

2. <!-- q: exact id="030a4943-3e28-4abc-bffd-c7598a57a02a" answer="100" -->
   A depot starts a week with 150, expects to sell 90 and has a safety stock of 50. If it orders 40 to arrive this week, what is the projected closing stock?

   <details><summary>Answer</summary>

   $150 + 40 - 90 = 100$.

   </details>

3. <!-- q: open id="adc4e00a-caf0-4064-9f00-4ca8026b6851" -->
   Why does a product with a high value-to-weight ratio suit centralised stock with air freight?

   <details><summary>Answer</summary>

   Transport cost is small compared with the product's value, so fast shipping is affordable, while centralising pools uncertain demand and cuts the stock (and obsolescence) that many depots would need.

   </details>

## Before moving on
<!-- bite: 3524ff9a-073a-4c27-bed8-aedc87828fc9 -->

You can plan a distribution network from the customer end and design a chain for a product. **Next:** [[production-planning-and-inventory-control/19-warehouse-control|19 — Warehouse Control]].

## Related
<!-- bite: c5861142-eef7-4973-a181-4f78ee759daf -->

- [[production-planning-and-inventory-control/16-material-requirements-planning|Material Requirements Planning]]: the same logic inside the factory
- [[logistics-and-supply-chains/09-supply-chain-management|Supply Chain Management]]: supply chain strategy in depth

## About this lesson
<!-- bite: ac792594-99bc-461d-ab51-a6abafc1c750 -->

**Level:** Intermediate. **Covers:** DRP logic and records, rolling depot orders into warehouse requirements, echelon inventory and the bullwhip effect, choosing a responsive or efficient supply chain (SSG 439 2024/25 Q3a). **Sources:** Du's inventory slides (echelon inventory), the SSG 439 papers, and standard DRP practice; the two-depot example is added, and its numbers checked and picture drawn by `scripts/diagrams/ppc_ssg439.py`.
