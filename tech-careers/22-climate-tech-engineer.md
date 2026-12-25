---
id: 2bdab5a7-978b-476f-9d33-f780192473e5
---

# Climate Tech Engineer

**A climate tech engineer builds the technology for the switch to clean energy: the software that forecasts solar and wind power, manages batteries, balances the grid, runs electric vehicles and chargers, and measures emissions.**

## Before you start
<!-- bite: 61e2598f-540c-460b-b846-db9de70dd203 -->

You've read [[tech-careers/17-embedded-and-mechatronics-engineer|Embedded and Mechatronics Engineer]].

After this lesson you will be able to:

- describe what climate tech engineers build, and their normal day;
- say what the numbers show about jobs in renewable energy;
- explain why the field depends on politics, and why data and machine learning skills matter most;
- list the route through the vault;
- explain why Nigeria's power problem makes this a local opportunity.

## What a climate tech engineer is
<!-- bite: a635f56f-d995-42f3-b3b2-452e1f01c421 -->

The world is switching to solar, wind, batteries and electric vehicles, and all of it runs on software. Who writes it, and how much does politics matter? Some build the hardware too: batteries, inverters, motors.

## The kinds of climate tech work
<!-- bite: 62c371af-6d4f-48ab-aec4-f3fd60c4e564 -->

It isn't one job; it's earlier lessons' jobs (software, data, embedded, ML) applied to energy:

1. **Forecasting**: predicting tomorrow's solar output from weather data, so the grid knows what's coming.
2. **Battery management**: deciding when to charge and discharge, to make batteries last.
3. **Grid software**: balancing supply and demand, minute by minute.
4. **Mini-grids and metering**: running small solar grids for communities and billing customers.
5. **Electric vehicles**: the software in the car and in the charging network.

## Think of it like this
<!-- bite: 34440b05-4a5c-409c-b351-3e020b858514 -->

Think of a market woman's stall when power comes only some of the time. She has to plan: charge the freezer when NEPA brings light, run the generator only when she must, and know which goods spoil first. Now picture that problem for a whole country, with sun and wind that come and go, and millions of customers: that's the grid problem climate tech software solves.

Where the picture stops working: a market woman plans for one stall from experience. A grid needs forecasts and automatic decisions every few seconds.

## Terms used in this lesson
<!-- bite: b6b31f77-ec04-43bc-afdb-e71f11eeb235 -->

1. **Renewable energy**: Renewable energy comes from sources that don't run out, like the sun, wind and water.
2. **The grid**: The grid is the network of power stations, lines and transformers that carries electricity to users.
3. **Mini-grid**: A mini-grid is a small, local power system, often solar with batteries, serving a community not well served by the main grid.
4. **Forecasting**: Forecasting is predicting a future value, like tomorrow's solar output, from past data and weather.
5. **Net zero**: Net zero means a country or company removes as much greenhouse gas as it puts out.

## 1. A normal day
<!-- bite: d02fe529-b117-4d91-919f-5e32f3b30095 -->

![One normal day for a climate tech software engineer: stand-up, forecasting tomorrow's solar output, fixing data from a mini-grid's meters, tuning battery charging, a call with field technicians](images/tc-climate-day.svg)

1. **9:00, stand-up.**
2. **9:30, forecast tomorrow's solar output** for 50 mini-grids, from weather data.
3. **11:30, fix meter data**: one site's meters stopped reporting overnight.
4. **13:00, tune battery charging**: batteries at hot sites wear out faster. Change the charging rules for them.
5. **15:00, call with field technicians**: what they see on site that the data doesn't show.

## 1. A normal day: what it tells you
<!-- bite: e606ea9a-1abe-466e-85b5-343ad847db3b -->

The skills are ones you've met: **data, machine learning, embedded systems and IoT**, applied to sun, wind and batteries. What's special is the physical world: hardware in the field, weather, and customers who depend on the power.

## 2. Where it's heading: millions of jobs, slower growth
<!-- bite: 5f477062-17af-4edd-9a63-63cf710bcc7c -->

![IRENA and ILO: 16.6 million people worked in renewable energy in 2024; solar PV employed 7.3 million, liquid biofuels 2.6 million, hydropower 2.3 million and wind 1.9 million](images/tc-irena-jobs.svg)

The International Renewable Energy Agency (IRENA) and the International Labour Organization (ILO) counted **16.6 million** renewable energy jobs worldwide in 2024. **Solar PV** is the biggest, with **7.3 million**. China alone has **44%** of all these jobs.

Two cautions: growth slowed to **2.3%** in 2024, and most of these are manufacturing, installation and construction jobs, not software. The software and data jobs are a smaller, well-paid slice.

## 2. Where it's heading: politics and the pay
<!-- bite: 01b882e1-a759-4a0b-8412-f20bbbad6ade -->

**It depends on politics.** Government targets, subsidies and laws drive much of the investment, and they change with elections. Funding can rise fast and fall fast.

**Data and ML skills pay best here**, because forecasting, battery optimisation and grid balancing are prediction and optimisation problems ([[tech-careers/06-data-scientist|lesson 06]] and [[tech-careers/08-machine-learning-engineer|lesson 08]]). An ML engineer who understands energy is rarer than one who doesn't.

**What makes it steadier**: solar and batteries have become cheap enough that people buy them to save money, not just for the climate, especially where the grid is unreliable.

## 3. What you need to know
<!-- bite: fe705299-ffe4-4a1d-bff7-4dd9ff78c4cf -->

![The route to climate tech: programming, data analysis and statistics, electricity and embedded systems, IoT, machine learning for forecasting, control and operations research, then energy systems (not in the vault yet)](images/tc-climate-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: e69905c5-ee6a-4773-9cc0-a1267e84ab1f -->

1. [[programming-fundamentals/index|Programming Fundamentals]], [[data-analysis/index|Data Analysis]] and statistics ([[data-analysis/06-time-series-analysis|time series]] especially).
2. [[hardware/01-electricity|Electricity]] and [[hardware/03-embedded-systems|embedded systems]]: meters and inverters ([[tech-careers/17-embedded-and-mechatronics-engineer|lesson 17]]).
3. [[hardware/08-iot-architecture|IoT architecture]] and [[data-engineering/index|Data Engineering]]: data from thousands of devices in the field.
4. [[machine-learning/index|Machine Learning]] for forecasting.
5. [[control-theory/index|Control Theory]] and [[operations-research/index|Operations Research]]: running batteries and grids well.
6. Energy systems themselves: solar, batteries, power systems. **Not in the vault yet.** [[engineering-materials-and-the-environment/index|Engineering Materials and the Environment]] covers some of the environmental side.

## 4. How people get in
<!-- bite: 6a04f978-57c9-4874-83e0-48aad6798e74 -->

**Through an existing skill, then into energy.** Software engineers, data scientists, ML engineers, embedded engineers and electrical engineers all move in. Electrical engineering is the most direct background for grid and power work.

**The proof project:** one energy problem solved with data:

1. a solar output forecast for a real location, from public weather and solar data, compared against a simple baseline;
2. or a battery charging plan that cuts generator use for a home or shop, simulated over a month;
3. or a small solar monitor: a microcontroller reporting battery voltage and power to a dashboard;
4. with the numbers: how much better than the simple approach, in naira or kWh;
5. and a write-up for a non-engineer: what it saves and why.

## 5. The Nigerian angle
<!-- bite: 733f785e-d5d5-40bc-a681-4be3be008a9d -->

**Nigeria's power problem is the opportunity.** Millions of homes and businesses run on generators because grid power is unreliable. Solar with batteries is now often cheaper than diesel, so solar companies, mini-grid developers and pay-as-you-go solar firms are growing.

**The local work**: mini-grid developers need software for metering, billing, remote monitoring and forecasting; solar installers need sizing tools; inverter makers need embedded engineers ([[tech-careers/17-embedded-and-mechatronics-engineer|lesson 17]]). The Rural Electrification Agency runs programmes that fund mini-grids for communities.

**Data from the field**: sites with weak networks, heat, dust and theft are everyday problems. Engineers who've solved them here have experience few others have.

We haven't found a reliable source for Nigerian climate tech salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: e692cba3-5617-4572-bc66-6ceca576a298 -->

1. **Thinking it's a separate skill set.** It's software, data, embedded or electrical skills, applied to energy. Build those first.
2. **Ignoring the physics.** Know enough about electricity, batteries and solar to spot when the data is lying.
3. **Ignoring politics.** Funding and subsidies change. Prefer companies whose product saves customers money on its own.
4. **Only global examples.** Nigeria's off-grid problem is world-class experience. Use it.

## Check your understanding
<!-- bite: d65b5197-211e-448c-854b-6d90d86d0017 -->

1. <!-- q: mcq id="74c9e719" -->
   A mini-grid company wants to know how much power its solar panels will produce tomorrow. What kind of problem is that?

   - [ ] a frontend problem
   - [x] a forecasting problem, using weather data and machine learning
   - [ ] a security problem
   - [ ] a game development problem

   <details><summary>Answer</summary>

   Forecasting: predicting tomorrow's output from weather data and past output, usually with statistics or machine learning.

   </details>

2. <!-- q: exact id="b1ff69d8" answer="7.3" accept="7.3 million,7,300,000,7300000" -->
   IRENA and the ILO counted renewable energy jobs worldwide in 2024: 16.6 million in total, including solar PV 7.3 million, liquid biofuels 2.6 million, hydropower 2.3 million and wind 1.9 million. How many million worked in solar PV?

   <details><summary>Answer</summary>

   7.3 million, the largest renewable energy industry by jobs.

   </details>

## Check your understanding: more questions
<!-- bite: f6483f91-a391-4baf-bb0d-9fd97d3ed0f4 -->

1. <!-- q: open id="34a4fda6" -->
   Why does this lesson say the climate tech field depends on politics, and what makes some of it steadier?

   <details><summary>Answer</summary>

   Government targets, subsidies and laws drive much of the investment, and they change with elections. It's steadier where the product saves customers money on its own, like solar with batteries replacing diesel generators.

   </details>

2. <!-- q: open id="7aeb9e45" -->
   Name two skills from earlier lessons that climate tech engineers use, and one task each.

   <details><summary>Answer</summary>

   Any two: machine learning (forecasting solar output); embedded systems (inverter and meter firmware); data engineering (collecting meter data from the field); operations research or control (scheduling battery charging); data analysis (measuring savings).

   </details>

3. <!-- q: open id="2afecc9b" -->
   Why is Nigeria's unreliable grid an opportunity for climate tech engineers?

   <details><summary>Answer</summary>

   Millions rely on expensive generators, and solar with batteries is often cheaper, so solar and mini-grid companies are growing and need software for metering, monitoring, forecasting and billing.

   </details>

## Before moving on
<!-- bite: 991528ce-e4c5-45a8-a8e9-fed56a71dcd1 -->

You can describe climate tech work and its day, read the jobs numbers and their cautions, explain the politics and why data skills pay, list the route through the vault, and explain the Nigerian opportunity.

**Next:** [[tech-careers/23-jobs-losing-ground|Jobs Losing Ground]]: the other side of the picture.

## About this lesson
<!-- bite: 0fb21fae-4830-4fe9-872d-cb8735ac73ea -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** IRENA and ILO, *Renewable Energy and Jobs: Annual Review 2025*, reported in the ILO's [news release](https://www.ilo.org/resource/news/new-report-calls-stronger-public-role-building-domestic-supply-chains-and), 11 January 2026 (16.6 million jobs in 2024, up 2.3%; solar PV 7.3 million; liquid biofuels 2.6 million; hydropower 2.3 million; wind 1.9 million; China 44% of the total). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. The share of renewable jobs that are software or data roles (no source gives it). Nigerian renewable job counts (the release gives none for Africa or Nigeria).
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
