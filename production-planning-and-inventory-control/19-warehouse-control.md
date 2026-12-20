---
id: 4d9e04bf-4e7d-42bc-bcc1-bddb9a89bd7e
---

# Warehouse Control

**Warehouse control is receiving, storing, picking, packing, shipping and counting stock accurately and cheaply; it rests on six principles of warehousing, the right handling equipment and storage systems, and a warehouse management system (WMS) that records every move.**

## Before you start
<!-- bite: 3123fbb5-6ae3-4540-bf7b-acbafd9142f2 -->

You should have worked through [[production-planning-and-inventory-control/18-distribution-requirements-planning|Distribution Requirements Planning]].

After this lesson you will be able to:

1. discuss the six basic principles of warehousing;
2. trace the flow of goods through a warehouse;
3. explain the importance of handling equipment and storage systems;
4. describe a WMS and its managerial functions;
5. explain stock counting and rotation.

## What warehouse control is
<!-- bite: f95032bd-1670-4370-b7e9-775e26cd345f -->

A **warehouse** holds goods between production and use: raw materials before the plant, finished goods before customers, stock at depots in a distribution network. **Warehouse control** makes sure that what the records say is there, is there; that goods are found and moved quickly; and that space, labour and equipment are used well.

## Think of it like this
<!-- bite: 422a7bdb-285e-4f2f-8a58-f7d464ca915c -->

Think of a university library. Books arrive and are catalogued (receiving), shelved in a set place (put-away and storage), fetched when requested (picking), and checked out (shipping). The catalogue is the WMS. A misplaced book is as good as lost, however many copies the records claim.

Where it stops matching: a warehouse moves thousands of items a day, many on pallets weighing a tonne, so the equipment, layout and speed matter far more.

## The six principles of warehousing
<!-- bite: 0a2727ab-0461-42dd-9b13-203ac8603afa -->

1. **Planning:** layout, capacity and flow planned before goods arrive, with room to grow.
2. **Flexibility:** able to adapt to changes in volume and product range.
3. **Space utilisation:** use the full cube, including height; keep aisles no wider than the equipment needs.
4. **Material handling efficiency:** fewer and shorter moves; mechanise where volumes justify it.
5. **Security and safety:** protect goods and staff: access control, fire safety, safe stacking.
6. **Accuracy and control:** reliable records, regular stock counts, correct rotation, an information system.

Some texts list them as order, accessibility, space utilisation, safety, cleanliness and record keeping. The ideas overlap; either list, explained, answers the question.

## The flow of goods
<!-- bite: a4bf7a53-3b20-4e70-aeb9-f4aea6121a88 -->

1. **Receiving:** check goods against the purchase order and delivery note, inspect, label.
2. **Put-away:** move to an assigned storage location.
3. **Storage:** in racks, shelves or bins, with fast movers nearest the picking area (**slotting**).
4. **Picking:** collect items for each order (by order, by batch, or by zone).
5. **Packing:** check and pack.
6. **Shipping:** load and dispatch, with documents.

## Seeing the flow
<!-- bite: 3f3dd4c7-8dab-4286-9e87-0bed8d4d2d20 -->

![Flow through a warehouse: receiving, put-away, storage, picking, packing and shipping, with the warehouse management system recording every step by barcode or RFID and cycle counting checking the stored stock](images/ssg439-warehouse-flow.svg)

Every arrow is a move that costs time and can go wrong; the WMS band underneath records each one.

## Handling equipment and storage systems
<!-- bite: 9acbe3eb-4943-41bb-9f93-cc4dd1a78884 -->

**Equipment:** forklifts, pallet jacks, conveyors, cranes and hoists, automated guided vehicles (AGVs). **Storage systems:** pallet racks, shelving, bins, mezzanine floors, cold rooms, and automated storage and retrieval systems (AS/RS).

Their importance:

1. faster movement and order picking;
2. better use of space, especially height;
3. fewer damaged goods and injuries;
4. lower labour cost;
5. higher throughput and accuracy.

The choice depends on the load (pallets, cartons, single items), the volume, the height of the building and the budget.

## The warehouse management system
<!-- bite: f7049132-0eaa-446a-b4da-fb3f0a5e4f59 -->

A **WMS** is software that controls and records warehouse operations: receiving, put-away, location and slotting, inventory tracking by **barcode or RFID**, picking, packing, shipping, cycle counting and reporting. It tells each worker or vehicle what to do next and records that it was done.

**Managerial functions of a WMS:**

1. **Planning:** space, labour and slotting, from forecast volumes.
2. **Organising:** locations and workflows.
3. **Directing:** assigning tasks to workers and equipment.
4. **Controlling:** real-time stock accuracy and performance measures (picks per hour, order accuracy, dock-to-stock time).
5. **Reporting and decision support.**
6. **Integration** with ERP and transport systems, so stock figures are shared across the firm.

## Counting and rotating stock
<!-- bite: de050ee1-4f6c-4dc0-a713-64eed70d20e8 -->

**Stock counting:**

- a **periodic (annual) stock-take** counts everything at once, usually with the warehouse closed;
- **cycle counting** counts a few locations every day, so every item is counted several times a year without closing. A items are counted most often (by ABC class).

Differences between count and record are investigated, not just corrected: they point to errors in receiving, picking or theft.

**Rotation:** **FIFO** (first in, first out) issues the oldest stock first; **FEFO** (first expired, first out) issues the stock that expires soonest, essential for food and drugs.

## Worked example: a cycle-count plan
<!-- bite: c2d7dcf5-72d7-4fa9-bcb2-dc044763863a -->

A warehouse has 400 A items, 1,200 B items and 3,400 C items, and wants to count A items monthly, B quarterly and C twice a year, over 240 working days. How many counts a day?

**Solution.** Counts a year: A $400 \times 12 = 4800$; B $1200 \times 4 = 4800$; C $3400 \times 2 = 6800$. Total 16,400. Per day $16400/240 = 68.3$, about 69 locations a day.

## Common pitfalls
<!-- bite: 841389e5-774d-41a1-8fca-edb6a8437634 -->

- Listing principles without explaining them. Each needs a sentence on what it means in practice.
- Describing a WMS only as "software". Name what it records and controls.
- Correcting count differences without finding their cause.

## Check your understanding
<!-- bite: be5ccfe0-7c54-4e73-84a9-4a08fcd910c6 -->

1. <!-- q: mcq id="b680833a-b903-4520-8420-da4c048e071e" -->
   Which rotation rule suits a pharmacy warehouse?

   - [ ] LIFO
   - [ ] FIFO only
   - [x] FEFO
   - [ ] Random

   <details><summary>Answer</summary>

   First expired, first out: the drug that expires soonest goes first, even if it arrived later.

   </details>

2. <!-- q: mcq id="1c8548ba-5e90-4072-8e06-1e008e01402f" -->
   Which WMS function assigns the next pick to a particular forklift driver?

   - [ ] Planning
   - [ ] Reporting
   - [x] Directing
   - [ ] Integration

   <details><summary>Answer</summary>

   Directing: giving tasks to workers and equipment.

   </details>

3. <!-- q: open id="a3fb7ca8-a50a-4cb7-89cf-0e86cdea2792" -->
   Give three reasons handling equipment and storage systems matter in warehouse logistics.

   <details><summary>Answer</summary>

   Any three of: faster movement and picking; better use of space; fewer damages and injuries; lower labour cost; higher throughput and accuracy.

   </details>

## Before moving on
<!-- bite: cb483046-2eff-4b42-8dcd-4449029e1379 -->

You have reached the end of the route, from production systems to the warehouse shelf. Test yourself on the past papers in the [[production-planning-and-inventory-control/ssg-439-question-bank|SSG 439 question bank]]. **Next:** [[production-planning-and-inventory-control/index|back to the subject map]].

## Related
<!-- bite: a9240aee-90b9-4084-9125-5fd06dbe74b4 -->

- [[production-planning-and-inventory-control/14-abc-analysis|ABC Analysis]]: deciding how often to count
- [[facility-planning/index|Facility Planning]]: warehouse layout and design

## About this lesson
<!-- bite: 7ee5fb58-e30c-4002-bafd-9c506ceee820 -->

**Level:** Introductory. **Covers:** the six principles of warehousing, the warehouse flow, handling equipment and storage systems, the WMS and its managerial functions, stock counting and rotation (SSG 439 2023/24 Q3). **Sources:** the SSG 439 notes and standard warehousing texts, as the course slides give warehousing only in outline; picture drawn by `scripts/diagrams/ppc_ssg439.py`.
