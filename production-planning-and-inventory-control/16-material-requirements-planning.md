---
id: 579ca038-b49c-41b3-b958-700f6a1ef9dd
---

# Material Requirements Planning

**Material requirements planning (MRP) turns the master production schedule into a time-phased plan of what components and materials to order, how many and when, by exploding the bill of materials level by level, netting off stock, and offsetting by lead times.**

## Before you start
<!-- bite: 80ad3dc5-8d0d-4129-93b8-604eeda96f6a -->

You should have worked through [[production-planning-and-inventory-control/06-demand-types|Demand Types]] (dependent demand), [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]] (the MPS) and [[production-planning-and-inventory-control/13-inventory-costs|Inventory Costs]].

After this lesson you will be able to:

1. name MRP's inputs, process and outputs;
2. read a bill of materials;
3. compute gross requirements, net requirements and planned order releases;
4. compare lot-sizing methods (lot-for-lot, EOQ, least total cost);
5. state the conditions for MRP's success, its benefits, and how ERP extends it.

## What MRP is
<!-- bite: 6c539b3d-78b1-420e-a3b3-30c3c61c5248 -->

**MRP** is a computer-based system that converts the master production schedule into time-phased requirements for components and raw materials. It is the tool for **dependent demand**: once the plan for the product is fixed, the needs of its parts can be calculated rather than forecast.

- **Inputs:** the master production schedule; the **bill of materials (BOM)**, a product structure tree showing sub-assemblies, components and the quantity of each per parent; the **inventory status file** (on hand, on order, lead times).
- **Outputs:** planned order releases; reschedule and cancellation notices; inventory status; exception and performance reports.

## Think of it like this
<!-- bite: b5b76ecc-5d49-484f-bade-9a56ff076448 -->

Think of cooking for a wedding on Saturday. The menu and guest count (the MPS) say 200 plates of jollof. The recipe (the BOM) says each plate needs 150 g of rice and so on. Your pantry (inventory status) already has 10 kg of rice. The rice must be bought by Thursday because the market is a day away (lead time). Working backward from Saturday through every ingredient is MRP.

Where it stops matching: a car has thousands of parts in many levels, and each level's order date depends on the level above, so the working backward is done by computer.

## The MRP logic
<!-- bite: 38bd3732-77e8-445b-8082-31fc6a1d7dbe -->

For each item, period by period:

1. **Gross requirements**: from the MPS (for end items) or from the planned order releases of the parent times the quantity per parent.
2. **Net requirements** $=$ gross requirements $-$ on hand $-$ scheduled receipts (never below zero).
3. **Planned order receipts**: the net requirement, adjusted by the lot-sizing rule.
4. **Planned order releases**: the receipts moved earlier by the item's **lead time** (lead-time offset).

Then move down one level of the BOM and repeat. This is **explosion**.

## Seeing the bill of materials
<!-- bite: d48a1788-e3a0-4063-8c02-9431524eeff6 -->

![Bill of materials for product X: level 0 is X (lead time 1 week); level 1 is 2 of part A (lead time 2) and 1 of part B (lead time 1); level 2 is 3 of part C for each A (lead time 1)](images/ssg439-bom.svg)

Level 0 is the end product. Each line down shows what goes into the item above, and how many.

## Worked example 1: exploding the BOM
<!-- bite: 536671bb-e14b-4a1e-93c2-b570110ee155 -->

50 units of X are due in week 6. On hand: 20 of A and 30 of C; nothing else, and no scheduled receipts. Lot-for-lot ordering.

- **X:** gross 50 in week 6; net 50; lead time 1, so **release 50 X in week 5**.
- **A:** gross $2 \times 50 = 100$ in week 5 (when X is released); net $100 - 20 = 80$; lead time 2, so **release 80 A in week 3**.
- **B:** gross $1 \times 50 = 50$ in week 5; net 50; lead time 1, so **release 50 B in week 4**.
- **C:** gross $3 \times 80 = 240$ in week 3 (when A is released); net $240 - 30 = 210$; lead time 1, so **release 210 C in week 2**.

Note that C's gross requirement comes from A's *net* order (80), not from 100: the 20 A in stock need no new C.

## The MRP record
<!-- bite: fb9baf63-1670-4201-a1a7-ccb18073c33e -->

The working is set out as one grid per item. For A:

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gross requirements | | | | | 100 | |
| On hand (20 at start) | 20 | 20 | 20 | 20 | 0 | 0 |
| Net requirements | | | | | 80 | |
| Planned order receipts | | | | | 80 | |
| Planned order releases | | | 80 | | | |

## Lot sizing
<!-- bite: 9aa1844c-69f6-4e79-99b5-a77122a7b00b -->

The net requirements of an item can be ordered in different lot sizes:

- **Lot-for-lot (LFL):** order exactly each period's net requirement. No carrying cost; most orders.
- **EOQ:** order a fixed EOQ whenever needed, computed from average demand.
- **Least total cost (LTC):** let each order cover more periods as long as the extra carrying cost stays below the ordering cost.
- **Least unit cost (LUC):** choose the number of periods that gives the lowest cost per unit.

## Worked example 2: comparing lot sizes
<!-- bite: b7effe2c-9443-48b6-8f3e-f07004a098e9 -->

Net requirements for six weeks: 80, 100, 90, 60, 110, 90. Ordering cost Rs 50 an order; carrying cost Rs 0.10 a unit a week, charged on stock left at the end of each week.

**Lot-for-lot:** 6 orders, no carrying: Rs 300.

**EOQ:** average demand $530/6 = 88.3$ a week, so $Q = \sqrt{2 \times 88.3 \times 50 / 0.10} = 297$. Order 297 in week 1 (lasts to week 3, leaving 27) and 297 in week 4. End stocks 217, 117, 27, 264, 154, 64 carry $0.10 \times 843 = 84.3$. Total $100 + 84.3 =$ Rs 184.3.

**Least total cost:** from week 1, covering 2 weeks carries $0.10 \times 100 = 10$; 3 weeks adds $0.10 \times 90 \times 2 = 18$ (28); 4 weeks adds $0.10 \times 60 \times 3 = 18$ (46); 5 weeks would add 44 (90), above the Rs 50 order cost. So order 330 for weeks 1–4, then 200 for weeks 5–6 (carrying 9). Total $100 + 46 + 9 =$ Rs 155. The cheapest here.

## Conditions, benefits and limits
<!-- bite: 90074dbc-e412-4d94-a86f-0c6ebfaf5fc3 -->

**Conditions for success:** computer support; an accurate BOM and accurate inventory records; a valid, realistic MPS; file integrity; management commitment. MRP is most valuable for assembly operations and least for simple fabrication.

**Benefits:** lower inventory; better customer service; fewer stock-outs; better scheduling and use of capacity; faster response to changes.

**Limits:** it assumes infinite capacity (a capacity check must follow); it is only as good as its data; and frequent replanning can cause "nervousness", with orders changing every run.

## ERP and BPR
<!-- bite: a0b9ef0b-e8cf-4d1e-a549-fdd59e9c980d -->

**Enterprise resource planning (ERP)** extends MRP to the whole firm: production, finance, human resources, sales, purchasing and inventory on one software platform and one database. It gives real-time information, removes duplicate data entry and closes information gaps between departments.

Implementing ERP raises issues: cost; whether to **customise** the software or change the business to fit it; training; change management; and vendor selection. Changing the business usually means **business process re-engineering (BPR)**: the radical redesign of processes for dramatic improvement, such as cutting delivery time by 80–90 %, rather than small steps.

## Common pitfalls
<!-- bite: ca8d24ce-ee91-42d9-a87c-d2b94b83a668 -->

- Exploding the parent's *gross* requirement instead of its planned order release.
- Forgetting the lead-time offset, so orders are released in the week they are needed.
- Netting on-hand stock at every level twice: each item's stock is netted once, at its own level.

## Check your understanding
<!-- bite: ea88730e-41bf-4f9a-bdf8-79be0824f43d -->

1. <!-- q: mcq id="fb31e2b3-0fbc-4283-ba8a-f9f4a8a48840" -->
   Which is NOT an input to MRP?

   - [ ] Master production schedule
   - [ ] Bill of materials
   - [ ] Inventory status file
   - [x] Planned order releases

   <details><summary>Answer</summary>

   Planned order releases are MRP's output.

   </details>

2. <!-- q: exact id="26606f79-8c93-4831-8924-5d2713990126" answer="4" -->
   A part is needed in week 7 and has a lead time of 3 weeks. In which week is the order released?

   <details><summary>Answer</summary>

   $7 - 3 = 4$.

   </details>

3. <!-- q: exact id="4f4e1c27-6804-4688-967b-1d77b7080ee4" answer="150" -->
   A product needs 3 of part P. 60 products are planned and there are 30 P in stock. What is the net requirement for P?

   <details><summary>Answer</summary>

   Gross $3 \times 60 = 180$; net $180 - 30 = 150$.

   </details>

## Before moving on
<!-- bite: f6a29866-0bc2-4ca5-a416-4b8ef6206886 -->

You can explode a bill of materials into a time-phased order plan and choose lot sizes. **Next:** [[production-planning-and-inventory-control/17-jit-and-kanban|17 — Just-in-Time and Kanban]], the pull alternative.

## Related
<!-- bite: 117c52b2-a316-4850-8421-71c3aa5e4d5d -->

- [[production-planning-and-inventory-control/09-capacity-planning|Capacity Planning]]: the capacity check MRP needs
- [[production-planning-and-inventory-control/06-demand-types|Demand Types]]: why dependent demand is calculated

## About this lesson
<!-- bite: 1bc142aa-05f7-4624-bea1-54e7862e86c1 -->

**Level:** Intermediate. **Covers:** MRP inputs, logic and outputs; the BOM and explosion; the MRP record; lot-for-lot, EOQ, least total cost and least unit cost lot sizing; conditions, benefits and limits; ERP and BPR. **Sources:** the SSG 439 PPC notes and the Jaipur National University operations text. The lot-sizing example uses the notes' requirements and costs; the notes' totals (Rs 178.4 and Rs 151) assume a different carrying convention, so the totals here are recomputed with the stated one. All numbers are checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
