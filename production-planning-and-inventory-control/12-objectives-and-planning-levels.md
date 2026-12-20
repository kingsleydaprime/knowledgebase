---
id: 76cf22e1-a272-4b4a-9245-e716612f9611
---

# Objectives and Planning Levels

**Inventory management aims for good customer service at a reasonable inventory cost, measured by fill rate, backorders and stock turnover; and planning runs in levels, from long-range resource plans down to the day-to-day schedule, each working inside the one above.**

## Before you start
<!-- bite: 48f827a0-0aa5-4072-8cf9-79dfb3f1de09 -->

You should have worked through [[production-planning-and-inventory-control/11-inventory-in-manufacturing-and-distribution|Inventory in Manufacturing and Distribution]].

After this lesson you will be able to:

1. state the objective of inventory management and its central trade-off;
2. compute fill rate and inventory turnover;
3. describe the planning levels from long range to day to day, with the decisions at each.

## What the objectives are
<!-- bite: 450c5839-caf4-4e00-bd3a-7c0cae8ff893 -->

The objective of inventory management is **satisfactory customer service at a reasonable inventory cost**. Both halves are measured:

- **Customer service:** the **fill rate** (share of demand met straight from stock), the number of **backorders**, and delivery on time.
- **Inventory cost:** the money tied up, and how fast it turns over. The **inventory turnover ratio** $= \text{average cost of goods sold} / \text{average inventory investment}$.

The central trade-off is between **ordering cost** (frequent small orders) and **carrying cost** (infrequent large orders), with the cost of running short on the other side of service.

## Think of it like this
<!-- bite: ebeb7e72-a329-485b-9111-e807943b5736 -->

Think of a pharmacy. Customers want their drug on the shelf every time (service). The owner wants as little money as possible sitting in boxes that may expire (cost). A pharmacy with a 100 % fill rate and a warehouse of expired stock has failed as surely as one with an empty shelf.

Where it stops matching: a factory's "customers" include its own production line, which stops entirely if one part is missing.

## Measuring service and turnover
<!-- bite: 45560d74-a04f-45c2-b002-5287f2dfc094 -->

**Worked example.** A distributor received orders for 12,000 units in a quarter and shipped 11,400 from stock; the rest were backordered. Its cost of goods sold for the year was ₦48 million and its average inventory ₦8 million.

- Fill rate $= 11400/12000 = 95$ %.
- Turnover $= 48/8 = 6$ times a year: stock is replaced every two months on average.

Raising the fill rate to 99 % would need more safety stock, which lowers turnover. Managers choose the balance, not the maximum of either.

## Further objectives
<!-- bite: 4373582e-9ef0-4821-bba0-59739e4ee6ed -->

Inventory management also aims to:

1. keep production running smoothly, without stoppages for missing materials;
2. take advantage of quantity discounts and price trends;
3. minimise losses from deterioration, obsolescence and theft;
4. keep accurate records for planning and costing;
5. release working capital for other uses.

## The planning levels
<!-- bite: 2e7c7783-1f4e-40cb-b2b3-c4938bc6cc93 -->

Planning runs from broad and long to detailed and short:

| Level | Horizon | Decisions |
| :--- | :--- | :--- |
| **Long range** (strategic) | years | business plan, products and markets, new plants and major equipment, resource planning |
| **Medium range** (tactical) | 3 to 18 months | aggregate or sales-and-operations plan: output rates, workforce, inventory, subcontracting |
| **Short range** | weeks | master production schedule, material requirements, rough-cut capacity |
| **Day to day** (operational) | days, shifts | scheduling, loading, dispatching, follow-up and control |

## Seeing the planning levels
<!-- bite: 615c98fa-3057-4a31-a7ae-8422795b7db9 -->

![Planning levels from long range to day to day: business and resource planning over years, aggregate planning over months, the master production schedule and material plans over weeks, and shop-floor scheduling and control over days](images/ssg439-planning-levels.svg)

Each level works inside the limits set by the one above: the aggregate plan cannot use a plant the long-range plan did not build, and the shop schedule cannot make more than the master schedule released. Detail grows as the horizon shrinks.

## How the levels connect
<!-- bite: 02dc8d67-79ff-4577-b371-eff7a5bf5469 -->

Information flows both ways:

- **Down:** each plan becomes the target for the one below (the aggregate plan's monthly totals are split by product and week in the MPS).
- **Up:** each level checks feasibility and reports back (rough-cut capacity on the MPS; shop-floor progress through follow-up).

Inventory decisions appear at every level: how much warehouse space to build (long), seasonal stock (medium), safety stock and lot sizes (short), and which order to pick today (day to day).

## Common pitfalls
<!-- bite: b28496e8-799a-4da3-a5af-93cf14992566 -->

- Stating the objective as "minimum inventory". It is service at reasonable cost; zero stock with lost customers is a failure.
- Putting the MPS in the medium range. It is short range, by product and week.
- Giving the levels without the decisions made at each.

## Check your understanding
<!-- bite: 3c41053d-7647-435e-9085-314d037418af -->

1. <!-- q: exact id="289a3efe-0a2f-4881-954a-59cabe67a64f" answer="5" -->
   Cost of goods sold is ₦60 million a year and average inventory is ₦12 million. What is the inventory turnover ratio?

   <details><summary>Answer</summary>

   $60/12 = 5$ times a year.

   </details>

2. <!-- q: mcq id="f0d92158-8ea3-4de1-93ef-3957e7bb728b" -->
   At which planning level are workforce size and monthly output rates set?

   - [ ] Long range
   - [x] Medium range (aggregate planning)
   - [ ] Short range (MPS)
   - [ ] Day to day

   <details><summary>Answer</summary>

   Medium range: the aggregate plan.

   </details>

3. <!-- q: open id="fcfd59cb-f83c-447a-8481-7d794a154367" -->
   State the objective of inventory management in one sentence and name its central trade-off.

   <details><summary>Answer</summary>

   Satisfactory customer service at a reasonable inventory cost; the trade-off is ordering cost against carrying cost (with shortage cost behind service).

   </details>

## Before moving on
<!-- bite: 712d7224-f056-4f8d-9f9d-aaed78d06254 -->

You know what inventory management aims for and where each plan sits. **Next:** [[production-planning-and-inventory-control/13-inventory-costs|13 — Inventory Costs]], the costs that the trade-off weighs.

## Related
<!-- bite: 64be108f-ec3d-46c2-81a9-b9d8ff06bac5 -->

- [[production-planning-and-inventory-control/08-aggregate-planning|Aggregate Planning]]: the medium-range level in detail
- [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]: the short-range and day-to-day levels

## About this lesson
<!-- bite: f509289e-27e4-4e24-9568-e07146ff9524 -->

**Level:** Introductory. **Covers:** the objective of inventory management, fill rate, backorders and turnover, further objectives, the planning levels and how they connect. **Sources:** Du's inventory slides, the SSG 439 class notes and the IARE PPC notes (levels of production planning); picture drawn by `scripts/diagrams/ppc_ssg439.py`.
