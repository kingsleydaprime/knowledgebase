---
id: fe2d919a-0a92-419b-afe3-179878f7b425
---

# Aggregate Planning

**Aggregate planning sets total output, workforce and inventory for the next 3 to 18 months, treating all products as one, so that forecast demand is met at least cost; the two pure strategies are a level plan (steady output, stock absorbs the swings) and a chase plan (output follows demand by hiring and firing).**

## Before you start
<!-- bite: 998eceee-b960-419c-800f-e1f0764fb59e -->

You should have worked through [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

After this lesson you will be able to:

1. say what aggregate planning decides, with its inputs and outputs;
2. name the demand (active) and capacity (passive) options;
3. compute a level production rate and the stock it leaves each month;
4. cost a level plan against a chase plan;
5. state the limitations of aggregate planning.

## What aggregate planning is
<!-- bite: 2efaec51-71c7-4ced-9eed-44535a832a79 -->

**Aggregate planning** is medium-range planning (about 3 to 18 months) of overall output, workforce and inventory to meet forecast demand at minimum cost. "Aggregate" means products are lumped into one measure: tonnes, standard units, or labour hours.

- **Inputs:** demand forecasts, capacity, costs (hiring, firing, overtime, holding, shortage, subcontracting) and company policies.
- **Outputs:** production rate per period, workforce size, inventory levels, and any overtime or subcontracting.

It sits between long-range plans (plant, products) and the master production schedule, which breaks it down by product and week.

## Think of it like this
<!-- bite: 3a8f732a-bcdd-4f08-a6d7-9d4bafe15445 -->

Think of a farmer feeding cattle through the year. Grass grows in the rains and not in the dry season. The farmer can store hay in the rains for the dry months (a level plan with inventory), or buy and sell cattle to match the grass (a chase plan), or a mix of both.

Where it stops matching: people are not cattle, and hiring and laying off workers carries costs in training, morale and law that the farmer's sums do not show.

## The options
<!-- bite: 60fe342e-8785-4489-85a9-f42bb9082bec -->

**Active (demand) options** change demand to fit capacity:

- pricing: discounts in slack months;
- promotion and advertising;
- backorders and advance orders;
- counter-cyclical products (a heater maker that also makes fans).

**Passive (capacity) options** change capacity to fit demand:

- hire and lay off workers;
- overtime or idle time;
- build or draw down inventory;
- subcontract;
- part-time or temporary workers;
- let a backlog build.

## Level, chase and mixed strategies
<!-- bite: 34f963b8-a396-4b4b-8f5d-bb72963e9837 -->

- **Level strategy:** constant output every period; inventory absorbs the difference. The workforce is stable, but stock (and holding cost) builds up.
- **Chase strategy:** output follows demand each period by hiring and firing. Stock stays low, but hiring and firing costs are high and morale suffers.
- **Mixed strategy:** a stable core workforce plus overtime, subcontracting and some inventory.

The level production rate is

$\text{level rate} = (\text{total demand} - \text{opening stock} + \text{closing stock}) / \text{periods}$

## Worked example 1: the level rate
<!-- bite: 325acd08-3923-40a0-8b52-7ab5e3965799 -->

Demand for six months is 1000, 1200, 1500, 1900, 1800 and 1600 (total 9000). Opening stock is 700 and the firm wants 100 in stock at the end. Each worker makes 50 units a month; there are now 20 workers.

**Level rate.** $(9000 - 700 + 100)/6 = 8400/6 = 1400$ units a month.

**Workforce.** $1400/50 = 28$ workers, so hire 8 at the start.

**Closing stock each month** (opening + 1400 − demand):

| Month | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Demand | 1000 | 1200 | 1500 | 1900 | 1800 | 1600 |
| Closing stock | 1100 | 1300 | 1200 | 700 | 300 | 100 |

No month runs short, and the plan ends at exactly 100.

## Seeing the level plan
<!-- bite: a8ff37af-8c05-4962-8f11-72de4aa0fa42 -->

![Level plan: production is 1400 every month (line) while demand rises from 1000 to 1900 (bars); stock built in months 1 and 2 is drawn down from month 3, ending at 100](images/ssg439-aggregate.svg)

Where the bars are below the line, stock builds; where they rise above it, the stock built earlier is drawn down.

## Worked example 2: level against chase
<!-- bite: eb181c03-4783-4a9a-ae6e-a709c5d89afe -->

Costs: hiring ₦300 a worker, laying off ₦500 a worker, holding ₦2 a unit a month on closing stock.

**Level plan.** Hire 8: $8 \times 300 = 2400$. Holding: $2 \times (1100 + 1300 + 1200 + 700 + 300 + 100) = 2 \times 4700 = 9400$. Total **₦11,800**.

**Chase plan.** Use the 700 in stock in month 1 and produce only what is needed after that, leaving 100 at the end: output 300, 1200, 1500, 1900, 1800, 1700 (total 8400, as before). Workers needed: 6, 24, 30, 38, 36, 34. From 20: lay off 14, hire 18, hire 6, hire 8, lay off 2, lay off 2. Hires $32 \times 300 = 9600$; lay-offs $18 \times 500 = 9000$; holding only the final 100: $200$. Total **₦18,800**.

The level plan is cheaper here because changing the workforce costs more than holding stock. With perishable goods or costly storage, the answer could flip.

## Limitations of aggregate planning
<!-- bite: b926fe4d-6241-42d7-9a3f-a46e4a0043de -->

1. Aggregation hides product detail: the total may fit while one product runs short.
2. A level plan risks overproduction if the forecast is high.
3. It depends on forecast quality and on cost estimates that are often rough or biased.
4. Labour availability and demand are uncertain.
5. Pure strategies ignore real constraints (union rules, storage space), so plans must be checked.

## Common pitfalls
<!-- bite: ae836432-1307-4e27-9a44-6c433340596f -->

- Forgetting the closing-stock target in the level rate.
- Rounding the workforce down: 27.4 workers means 28, or the plan falls short.
- Costing chase hiring and firing from month 2 only; the change from the current workforce in month 1 counts too.

## Check your understanding
<!-- bite: b905b7b8-e784-42ea-9270-efccd6240bf8 -->

1. <!-- q: exact id="8a026166-ae13-4bf7-be36-6a194c125d7b" answer="500" -->
   Demand over four months totals 2200, opening stock is 300 and the closing target is 100. What is the level monthly production rate?

   <details><summary>Answer</summary>

   $(2200 - 300 + 100)/4 = 2000/4 = 500$.

   </details>

2. <!-- q: mcq id="de60de98-618e-4762-b163-526a94abc485" -->
   Which strategy keeps inventory lowest but has the highest hiring and firing cost?

   - [ ] Level
   - [x] Chase
   - [ ] Subcontracting only
   - [ ] Backlogging

   <details><summary>Answer</summary>

   Chase: output follows demand, so stock stays low and the workforce keeps changing.

   </details>

3. <!-- q: open id="8f25cc45-56d8-43fc-8718-0fd4f2b37412" -->
   Name two active (demand) options and two passive (capacity) options in aggregate planning.

   <details><summary>Answer</summary>

   Active: pricing, promotion, backorders, counter-cyclical products. Passive: hire or lay off, overtime or idle time, inventory, subcontracting, part-time workers, backlog.

   </details>

## Before moving on
<!-- bite: 0d9ae98e-281a-4d8b-a39a-a275d74aebce -->

You can build and cost a level and a chase plan. **Next:** [[production-planning-and-inventory-control/09-capacity-planning|09 — Capacity Planning]], which checks a plan against the hours the plant really has.

## Related
<!-- bite: ae93940a-ca7e-4d13-a189-43533c7d72ca -->

- [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]: the master production schedule that comes after
- [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]]: aggregate plans can be optimised as linear programs

## About this lesson
<!-- bite: 2114564e-e067-4bf6-9a22-b4a4f041380d -->

**Level:** Intermediate. **Covers:** aggregate planning's purpose, inputs and outputs; active and passive options; level, chase and mixed strategies; the level rate; costing plans; limitations. **Sources:** the SSG 439 PPC notes (Unit on aggregate planning); the level-plan numbers are from the notes and the cost comparison is added; all checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
