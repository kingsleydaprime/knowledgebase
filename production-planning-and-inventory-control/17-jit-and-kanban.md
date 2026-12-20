---
id: 4e7de4c7-a245-4934-baa5-c968ff191132
---

# Just-in-Time and Kanban

**Just-in-time (JIT) produces and delivers the right items, in the right quantity, at the right time, pulling work through the plant only when the next stage needs it; kanban cards are the signals that authorise each step, so nothing is made that nobody has asked for.**

## Before you start
<!-- bite: d66805da-042d-4212-b31f-ba569dca24c3 -->

You should have worked through [[production-planning-and-inventory-control/16-material-requirements-planning|Material Requirements Planning]].

After this lesson you will be able to:

1. explain JIT as a pull system and as a philosophy, environment and control technique;
2. name the seven wastes and the elements of JIT;
3. give the advantages and disadvantages of JIT;
4. explain kanban and compute the number of kanbans;
5. redesign a plant with excess, spoiling stock around real demand.

## What JIT is
<!-- bite: 6cdde637-3a94-47fb-b1f7-df0c568f7476 -->

**Just-in-time**, born in the Toyota Production System, aims to make and deliver exactly what is needed, when it is needed, in the amount needed, by **eliminating waste**.

The key idea is **pull**. In a **push** system (MRP is one), work is released to the floor according to a forecast-driven schedule, and pushed from one stage to the next whether or not the next is ready. In a **pull** system, nothing moves until the stage downstream uses something and asks for more. Production is triggered by actual demand.

JIT is three things at once: a **philosophy** (eliminate waste, improve continuously); an **environment** (layout, suppliers, people organised for flow); and a **control technique** (kanban, pull).

## Think of it like this
<!-- bite: 722ded76-8208-450e-a0fb-93f77b1b0363 -->

Think of a supermarket shelf. Staff do not stack bread because a plan said so; they refill the gap a customer has just made. The gap is the signal. The bakery bakes what the shops have sold. Very little bread is ever stale.

Where it stops matching: a supermarket has huge, steady demand. A factory with lumpy orders or unreliable suppliers finds that pulling with almost no stock leaves it exposed.

## The seven wastes
<!-- bite: 3e039a58-2d63-491f-aad8-9901c94ff9ea -->

JIT targets:

1. **overproduction**: making more, or sooner, than needed (the worst, because it hides the others);
2. **waiting**: people and machines idle;
3. **transportation**: needless moving of material;
4. **over-processing**: doing more than the customer values;
5. **excess inventory**;
6. **unnecessary motion** of people;
7. **defects**: scrap and rework.

## Elements of JIT
<!-- bite: 73c81246-389e-46e1-860b-90fd03669fde -->

- reduced set-up times (single-minute exchange of dies, SMED), which make small lots economic;
- small lot sizes;
- the pull system and **kanban**;
- quality at the source and total quality management;
- preventive maintenance, since there is no buffer for breakdowns;
- multi-skilled workers;
- close supplier relationships: few, nearby suppliers with frequent small deliveries;
- level (uniform) scheduling;
- layout in cells;
- **continuous improvement (kaizen)**: "one less at a time": take a little inventory out, see what problem it was hiding, fix it, repeat.

## Advantages of JIT
<!-- bite: 01cd1729-40de-4d80-9b1f-d92be817ce87 -->

- less inventory and holding cost;
- less waste and space;
- better quality (problems show at once);
- shorter lead times;
- higher productivity and better supplier relations;
- faster response to changes in demand.

## Disadvantages of JIT
<!-- bite: 15607ba7-c5e6-4c9b-9d76-409dadd05227 -->

- vulnerable to supply disruptions, with no buffer;
- depends on reliable suppliers and transport;
- high set-up or change costs until set-ups are reduced;
- needs fairly stable demand and a disciplined workforce;
- risk of stock-outs and lost sales;
- costly to introduce, and needs a culture change.

## Kanban
<!-- bite: c90d6707-9675-480a-aede-b80a24fb0a23 -->

**Kanban** is Japanese for "card" or "signal". A kanban is attached to a standard container. When the downstream station empties a container, the card goes back upstream and authorises exactly one more container to be made (or withdrawn). No card, no production.

The number of kanbans needed is

$N = \dfrac{\text{demand during lead time} + \text{safety stock}}{\text{container size}} = \dfrac{d \times L \times (1 + \alpha)}{C}$

where $d$ is demand per period, $L$ the lead time to refill a container, $\alpha$ the safety factor and $C$ the container size.

## Seeing the kanban loop
<!-- bite: 5b5878bf-1483-48b4-adad-dcc9351be14d -->

![A two-bin pull loop: the downstream station uses a container, sends its empty container and card back upstream, and the card authorises the upstream station to make exactly one more container; nothing is made without a card](images/ssg439-kanban.svg)

The number of cards caps the work in progress: removing one card is "one less at a time" made physical.

## Worked example 1: the number of kanbans
<!-- bite: 792f7b8d-0452-4552-8107-e8a3314b35bc -->

A work centre uses 500 parts a day. Refilling a container takes half a day; the safety factor is 10 %; a container holds 25 parts.

$N = 500 \times 0.5 \times 1.10 / 25 = 275/25 = 11$ kanbans.

The loop holds at most $11 \times 25 = 275$ parts. To push improvement, management may later take out one card and see what breaks.

## Worked example 2: a food plant with too much stock (2024/25 Q2a)
<!-- bite: 15d50938-6da3-4726-b1f9-a44d6266967d -->

A food plant has excess finished goods and raw materials, high holding costs and spoilage. How would you redesign its planning to follow real demand?

**Model answer.**

1. **Demand-driven forecasting:** use point-of-sale and distributor data, not last year's sales alone.
2. **Pull/JIT production** with smaller batches, made possible by **shorter set-ups**.
3. **MRP** with accurate bills of materials and lead times, so raw materials arrive as needed.
## Worked example 2, continued: stock, suppliers and information
<!-- bite: db74c7f5-8790-4a9e-8a65-6e4964117122 -->

4. **FIFO/FEFO** stock rotation (first expired, first out) for perishables.
5. **ABC and shelf-life classification**, with tight control of costly and short-life items.
6. **Supplier collaboration:** vendor-managed inventory, frequent small deliveries.
7. **Sales and operations planning** meetings that link sales and production every month.
8. **Real-time inventory visibility** through ERP or a warehouse management system.

## Common pitfalls
<!-- bite: b4fa16f5-b5b3-437e-a4f5-260bdb9d3758 -->

- Saying JIT means "zero inventory". It means no *unneeded* inventory; the kanban loop still holds stock.
- Calling MRP a pull system. It pushes from a schedule.
- Listing advantages only. Examiners expect the risks: supply disruption above all.

## Check your understanding
<!-- bite: 4a2e0d15-fe67-4108-a00b-0c3206e8c1d0 -->

1. <!-- q: mcq id="8dc9524d-9b12-44db-ba10-2dcd55f51f43" -->
   Which waste is often called the worst, because it hides the others?

   - [x] Overproduction
   - [ ] Motion
   - [ ] Waiting
   - [ ] Transportation

   <details><summary>Answer</summary>

   Overproduction: extra stock covers up defects, breakdowns and imbalances.

   </details>

2. <!-- q: exact id="0375102c-01eb-454d-95bf-af112b8bdd8e" answer="8" -->
   Demand is 400 a day, refilling takes 0.25 day, there is no safety factor, and a container holds 12.5 parts. How many kanbans are needed?

   <details><summary>Answer</summary>

   $400 \times 0.25 / 12.5 = 100/12.5 = 8$.

   </details>

3. <!-- q: open id="7a769055-ca13-4fa5-b2cc-e7e3b002c00f" -->
   Give two advantages and two disadvantages of JIT.

   <details><summary>Answer</summary>

   Advantages: lower inventory and holding cost; less waste and space; better quality; shorter lead times; faster response. Disadvantages: exposure to supply disruptions; dependence on reliable suppliers; needs stable demand; risk of stock-outs; costly to introduce.

   </details>

## Before moving on
<!-- bite: 49c3ff2c-dc38-4634-9445-b8890927365e -->

You can explain pull production, size a kanban loop and redesign a plant around real demand. **Next:** [[production-planning-and-inventory-control/18-distribution-requirements-planning|18 — Distribution Requirements Planning]].

## Related
<!-- bite: 5e6adf16-ba22-436a-91d7-fb4ce0279e4d -->

- [[production-planning-and-inventory-control/16-material-requirements-planning|Material Requirements Planning]]: the push system JIT is compared with
- [[statistical-quality-control/index|Statistical Quality Control]]: quality at the source

## About this lesson
<!-- bite: 2737f3b9-7f0d-436c-a63d-4b71f13020b3 -->

**Level:** Intermediate. **Covers:** JIT and pull versus push, the seven wastes, the elements of JIT, advantages and disadvantages, kanban and the number of kanbans, redesigning a plant around demand (SSG 439 2024/25 Q1a, Q2a). **Sources:** the SSG 439 inventory slides and the PPC notes; the kanban example is added and checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
