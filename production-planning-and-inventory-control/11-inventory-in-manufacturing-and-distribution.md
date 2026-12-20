---
id: d66878c6-3e7b-4de7-8093-5550ca04b363
---

# Inventory in Manufacturing and Distribution

**Inventory is stock kept for future use or sale: raw materials, work in progress, finished goods and goods in transit. Firms hold it for the same reasons people hold cash (transactions, precaution, speculation), and they control it by setting re-order, minimum, maximum and danger levels.**

## Before you start
<!-- bite: 854ff18d-5251-41f1-ae90-f4d622bfdb9f -->

You should have worked through [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

After this lesson you will be able to:

1. name the types of inventory in a factory and a distribution network;
2. give the three motives for holding inventory;
3. tell inventory level from inventory position;
4. compute re-order, maximum, minimum, average and danger levels;
5. list the techniques of inventory control.

## What inventory is
<!-- bite: 7c9a437c-ba27-459e-a54e-78d94b901bc9 -->

**Inventory** is a stock of goods kept for future use or sale. In manufacturing and distribution it comes in these types:

- **raw materials and purchased parts**, waiting to be used;
- **work in progress (WIP)**, partly made;
- **finished goods**, waiting to be sold;
- **goods in transit (GIT)**, moving between plant, warehouses and customers;
- **MRO supplies** (maintenance, repair and operating items) and tools.

The factory and the distribution network depend on each other: the plant's finished goods are the warehouses' raw material for selling, and a shortage at one end shows up quickly at the other.

## Think of it like this
<!-- bite: 29f8403d-669a-4b94-a664-2e73b86ad726 -->

Think of the water tank on a house. The tank lets you shower when the public supply is off (precaution), lets the pump fill it in one go instead of all day (transaction), and you might fill it fully before an announced shortage (speculation). Too small a tank and you run dry; too big and you have paid for a tank of stale water.

Where it stops matching: water is cheap and does not go out of fashion. Stock ties up money, takes space, and can spoil or become obsolete.

## Why firms hold inventory
<!-- bite: 73096ff6-f54f-4ab9-a381-2a26eb6294c3 -->

Like cash, inventory has three motives:

1. **Transaction**: economies of scale. Ordering or setting up in big lots spreads the fixed cost per order.
2. **Precautionary**: a hedge against uncertainty in demand and supply (late suppliers, sudden orders).
3. **Speculative**: a hedge against price rises: buying ahead of an expected increase.

Inventory also **decouples** stages, so one machine's breakdown does not stop the next at once, and lets a firm meet seasonal demand from steady production.

## Inventory level and inventory position
<!-- bite: 861c4f36-1729-4c3f-8e5b-c76e71fa1118 -->

- **Inventory level (IL)** = stock on hand.
- **Inventory position (IP)** = on hand + on order − backorders.

Reorder decisions use the **position**, not the level. If 40 are on the shelf but 200 are already on order, you should not order again just because the shelf looks low.

## Stock levels
<!-- bite: 9657c8fa-0ba9-4c27-be7f-5b5d3d756af9 -->

Stores set four levels for each item:

- **Re-order level** $=$ maximum consumption rate $\times$ maximum lead time.
- **Maximum level** $=$ re-order level $+$ re-order quantity $-$ (minimum consumption $\times$ minimum lead time).
- **Minimum level** $=$ re-order level $-$ (normal consumption $\times$ normal lead time).
- **Danger level** $=$ average consumption $\times$ emergency supply time.

**Average stock** $= \frac{1}{2}(\text{minimum} + \text{maximum})$; another convention uses minimum $+ \frac{1}{2}$ re-order quantity. State which you use.

## Worked example: setting the levels
<!-- bite: 20d1a335-4c9b-415c-ba88-5c76c8c82f75 -->

An item is used at 30 units a day at least, 50 normally and 70 at most. Lead time is 10 to 15 days, normally 12. The re-order quantity is 1000, and in an emergency supply takes 4 days.

- **Re-order level** $= 70 \times 15 = 1050$.
- **Maximum** $= 1050 + 1000 - 30 \times 10 = 1750$.
- **Minimum** $= 1050 - 50 \times 12 = 450$.
- **Average** $= \frac{1}{2}(450 + 1750) = 1100$ (or $450 + 500 = 950$ by the other convention).
- **Danger level** $= 50 \times 4 = 200$: below this, emergency buying starts.

## Seeing the levels
<!-- bite: b978b593-6a93-47ab-aeb1-e8722ab32fea -->

![Stock over time as a saw-tooth: it falls with use, and an order placed at the re-order level 1050 arrives a lead time later; the maximum (1750), re-order (1050), minimum (450) and danger (200) levels are drawn across](images/ssg439-stock-levels.svg)

At normal use the stock falls 50 a day. It crosses 1050, an order goes out, and 12 days later stock is down at 450 (the minimum) when the 1000 arrive. The re-order level is set for the worst case, so in a normal cycle stock never touches the danger line.

## Techniques of inventory control
<!-- bite: 864c5c56-fae6-4ba8-97c3-5800bec19319 -->

1. **Setting stock levels**, as above.
2. **Inventory budgets**.
3. **Perpetual inventory system**: continuous stock-taking with bin cards and a stores ledger, so the records always show what is on hand.
4. **Proper purchase procedures**, through the material control cycle.
5. **Inventory turnover ratio**, which picks out slow-moving and obsolete items.
6. **Selective control**: ABC, VED, FSN and HML analysis (in a later lesson).

**Top strategies to reduce inventory:** improve forecasts, cut lead times, cut batch sizes and set-up times, clear obsolete stock, partner with suppliers, review stock levels periodically, and focus effort on the high-value items.

## Common pitfalls
<!-- bite: a48037a1-40c9-42c6-a53b-947a04d88c9b -->

- Using normal use and normal lead time for the re-order level. It uses the maximums, so a bad cycle does not run out.
- Re-ordering on the shelf count instead of the inventory position.
- Treating all stock as waste. Each motive is a real reason; the aim is the right amount, not zero.

## Check your understanding
<!-- bite: 4f3c65cc-b5a4-46c7-a1f8-df8a8ca4473d -->

1. <!-- q: exact id="aa01c10c-9780-42a6-ad2f-1d147020e193" answer="600" -->
   Maximum usage is 40 units a day and maximum lead time is 15 days. What is the re-order level?

   <details><summary>Answer</summary>

   $40 \times 15 = 600$.

   </details>

2. <!-- q: mcq id="c14cab5c-01e0-4415-b3e4-25f78491597f" -->
   A firm buys extra copper before an announced price rise. Which motive is this?

   - [ ] Transaction
   - [ ] Precautionary
   - [x] Speculative
   - [ ] Decoupling

   <details><summary>Answer</summary>

   Buying ahead of a price increase is the speculative motive.

   </details>

3. <!-- q: exact id="46aa4bec-46b6-4ca3-82df-3a10971ba899" answer="230" -->
   On hand 80, on order 200, backorders 50. What is the inventory position?

   <details><summary>Answer</summary>

   $80 + 200 - 50 = 230$.

   </details>

## Before moving on
<!-- bite: 87a6c8c9-db79-4e04-b0d8-3d733daab0f9 -->

You know what inventory is, why it is held and how stores set its levels. **Next:** [[production-planning-and-inventory-control/12-objectives-and-planning-levels|12 — Objectives and Planning Levels]].

## Related
<!-- bite: 4bb5102a-fb17-4617-9788-6c30a164c0f8 -->

- [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]: the material control cycle
- [[operations-research/18-inventory-models|Inventory Models]]: the mathematical models of when and how much to order

## About this lesson
<!-- bite: ca6dbfb2-e560-4a03-b39b-34a2ebaf95e2 -->

**Level:** Introductory. **Covers:** types of inventory, the three motives, inventory level and position, stock levels (re-order, maximum, minimum, average, danger), techniques of inventory control, inventory-reduction strategies. **Sources:** the SSG 439 class notes, Du's inventory slides and the industrial engineering text; every number checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
