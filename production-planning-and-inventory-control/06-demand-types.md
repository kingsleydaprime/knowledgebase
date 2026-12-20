---
id: 27da659e-ec7b-4040-9498-428d5910764e
---

# Demand Types

**Independent demand comes from customers and must be forecast; dependent demand comes from the plan for something else and can be calculated. Knowing which kind you face, and which patterns (trend, season, cycle, randomness) are in it, decides how you plan.**

## Before you start
<!-- bite: d30b3c7d-3118-4805-869f-be807e3e1e5a -->

You should have worked through [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]], where the master production schedule appears.

After this lesson you will be able to:

1. tell independent from dependent demand and say why it matters;
2. name the components of demand;
3. define a sales forecast, and forecasting as opposed to prediction;
4. describe short- and long-term forecasts and their purposes;
5. explain the importance and strategic role of forecasting, and its challenges for new technologies.

## What demand types are
<!-- bite: 5476cf0e-7a41-4bb7-81d4-a9d9abfe581f -->

**Independent demand** is demand for an item that does not depend on any other item: finished goods bought by customers, and spare parts sold directly. It is uncertain, so it must be **forecast**.

**Dependent demand** is demand for an item that comes from the demand for another item it goes into: wheels for bicycles, flour for bread, screws for a cabinet. Once you know how many bicycles you will build, you can **calculate** how many wheels you need: two each. No forecast is needed for the wheels.

The same item can be both: tyres are dependent demand in a car factory and independent demand in a tyre shop.

## Think of it like this
<!-- bite: c1e3c625-99ec-4843-8d3f-c6896afd62de -->

Think of a bakery. How many loaves customers will buy tomorrow is a guess based on past sales and the weather: independent demand. How much flour the baker needs is not a guess at all once the number of loaves is fixed: 500 g a loaf times the loaves planned. Dependent demand.

Where it stops matching: in a factory the chain is many levels deep (cars need engines, engines need pistons, pistons need rings), and calculating dependent demand through all levels is a job in its own right: material requirements planning, later in this subject.

## Why the difference matters
<!-- bite: e992f62f-44e8-48e2-befd-1768d1b69b90 -->

- **Independent demand** is planned with **forecasting** and **reorder-point** stock policies: keep enough on hand to cover uncertain demand.
- **Dependent demand** is planned with **material requirements planning (MRP)**: calculate exactly what is needed and when, from the master schedule and the bill of materials.

Using reorder points for dependent items wastes money: it holds safety stock against "uncertainty" that does not exist, and it orders smoothly when real dependent demand comes in lumps (all the wheels for a batch at once).

## Components of demand
<!-- bite: e1a60707-e351-449c-be0c-3e312afc87c3 -->

Plotted over time, demand usually mixes four patterns:

1. **Trend**: a steady long-run rise or fall (a growing town's demand for bread).
2. **Seasonal pattern**: a repeat within a year (school uniforms each September; soft drinks in the dry season).
3. **Cycle**: a slower wave over several years, often tied to the economy.
4. **Random variation**: what is left, with no pattern.

Real series may show **trend with a seasonal pattern** together.

## Seeing the components
<!-- bite: 13950e4f-b09a-4dfb-8f88-7eb72937e8fd -->

![Four components of demand drawn over time: a trend that rises steadily, a seasonal pattern that repeats every year, a cycle lasting several years, and random variation with no pattern](images/ssg439-demand-components.svg)

Forecasting methods are chosen to fit the pattern: a moving average for a flat series with noise; a trend line for a trend; seasonal indices for seasons. The random part can never be forecast, only allowed for.

## Sales forecast, forecasting and prediction
<!-- bite: 0c9083fa-9a11-4202-b39a-a1eb5d17a6c6 -->

A **sales forecast** is an estimate of the amount of sales expected for an item in a future period. The American Marketing Association: "an estimate of sales in money or physical units for a specified future period under a proposed marketing plan and an assumed set of economic and other forces."

Two words that sound alike mean different things:

- **Forecasting** estimates a future event by casting forward past data, combined systematically in a predetermined way.
- **Prediction** estimates a future event from subjective considerations other than past data, not combined in a predetermined way.

## Short-term and long-term forecasts
<!-- bite: 81cf03f3-1baf-4132-a531-b9560f1451fc -->

**Short-term** (a month to a year), used because markets fluctuate. Purposes: production policy, material requirements planning, purchasing, inventory control, equipment and manpower needs, and short-term finance.

**Long-term** (5 or 10 years, depending on the business). Purposes: planning new units or expansion, long-term finance, and training of personnel.

Texts also separate passive from active forecasts, and forecasts for non-durable consumer goods, durable goods, capital goods and new products.

## Importance and strategic role of forecasting
<!-- bite: 8d9b5c28-8f9a-47e8-b5a3-27d5442671be -->

**Importance in manufacturing:**

1. the basis for production planning and scheduling;
2. inventory and materials planning;
3. capacity and workforce planning;
4. financial budgeting and investment decisions (long-term forecasts decide investment proposals);
5. reduces uncertainty, stock-outs and overstock;
6. supports marketing and pricing, and the training of manpower.

**Strategic role in production planning:** in **supply chain management**, forecasts set supplier capacity and contracts; in **quality management**, they size inspection and service; in **strategic planning**, they decide new products, new facilities and capacity. A forecast is the first number every other plan uses.

## Challenges for emerging technologies
<!-- bite: ba59f842-6640-4b72-900a-2a5214b662fc -->

Forecasting is hardest where it is most needed, for new technologies:

1. little or no historical data;
2. rapid technological change and short life cycles;
3. uncertain adoption rates and customer behaviour;
4. regulatory and market uncertainty;
5. hype bias, with early enthusiasm overstating demand;
6. disruptive competitors who change the market overnight.

Qualitative methods (expert panels, surveys, test markets) and analogies with similar past products are used instead of time series.

## Worked example: classifying demand
<!-- bite: 8dc31e8e-0cd1-4f75-a5a6-40dabaafc2be -->

A furniture maker sells desks, and also sells spare desk legs to repair shops. Each desk uses 4 legs and 16 screws. Next month 300 desks are planned and repair shops usually buy about 50 legs. How many legs and screws are needed, and which demand is which?

**Solution.** Desks: independent (customers), forecast at 300. Legs for desks: dependent, $4 \times 300 = 1200$. Spare legs: independent, forecast at about 50. Total legs $1200 + 50 = 1250$: one item, two demand types. Screws: dependent, $16 \times 300 = 4800$.

## Common pitfalls
<!-- bite: 770dee88-2a2b-4b33-acf4-ac9cde731c04 -->

- Saying dependent demand "depends on the season". It depends on the demand for a parent item.
- Forecasting dependent items separately, which lets their numbers drift from the product plan.
- Giving "importance" with no link to a decision. Each point should name the plan the forecast feeds.

## Check your understanding
<!-- bite: ba56bd85-49b0-4229-8aec-c30764aa4dcf -->

1. <!-- q: mcq id="546916e9-653f-4f89-b373-4a3c4c3681d6" -->
   Which item has dependent demand in a bicycle factory?

   - [ ] Finished bicycles sold to shops
   - [x] Wheels fitted to the bicycles
   - [ ] Spare wheels sold to repairers
   - [ ] Bicycles bought by schools

   <details><summary>Answer</summary>

   The wheels fitted to the factory's own bicycles: their demand is calculated from the bicycle plan.

   </details>

2. <!-- q: mcq id="df912b4e-1ff5-4b95-b832-c7aa12512f01" -->
   Sales of school uniforms jump every September. Which component of demand is that?

   - [ ] Trend
   - [x] Seasonal
   - [ ] Cycle
   - [ ] Random

   <details><summary>Answer</summary>

   A pattern that repeats within each year is seasonal.

   </details>

3. <!-- q: open id="6a75b663-be2b-49f5-9186-c3c9453806a7" -->
   Give four challenges of forecasting demand for an emerging technology.

   <details><summary>Answer</summary>

   Any four of: little historical data; rapid change and short life cycles; uncertain adoption and behaviour; regulatory and market uncertainty; hype bias; disruptive competitors.

   </details>

## Before moving on
<!-- bite: 5104fe03-93e7-45e0-90ef-1fde0f8aca95 -->

You can tell what must be forecast from what can be calculated. **Next:** [[production-planning-and-inventory-control/07-forecasting|07 — Forecasting]], the methods and the process.

## Related
<!-- bite: 68ca3b5d-1b2a-4306-b2e4-23c81953e18d -->

- [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]: the master schedule that dependent demand is calculated from

## About this lesson
<!-- bite: 5b252b44-6126-497c-9757-c4cc98351804 -->

**Level:** Introductory. **Covers:** independent and dependent demand, components of demand, sales forecast, forecasting and prediction, short- and long-term forecasts, the importance and strategic role of forecasting, challenges in emerging technologies (SSG 439 2023/24 Q2a; 2025/26 Q1a, Q1c). **Sources:** the SSG 439 class notes and forecasting slides; picture drawn by `scripts/diagrams/ppc_ssg439.py`.
