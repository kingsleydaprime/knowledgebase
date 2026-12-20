---
id: 5a98e572-1c56-4a0c-b94c-dc81351cfd52
---

# Routing, Loading and Scheduling

**Routing fixes the path a product takes through the plant, loading assigns the work to machines and people, and scheduling sets the date and time each operation starts and finishes, all before a single order is released.**

## Before you start
<!-- bite: b1453838-478c-46e2-abcc-7e8a63b08ce5 -->

You should have worked through [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

After this lesson you will be able to:

1. explain planning, routing, loading and scheduling as PPC techniques;
2. give the routing procedure and read a route sheet;
3. describe master, operation and detailed operation scheduling, and the master production schedule;
4. justify the need for scheduling and name its areas of application;
5. list the factors that affect scheduling.

## What routing, loading and scheduling are
<!-- bite: 3c099a42-c2c7-41f0-aa68-078273c8f60e -->

Three planning techniques answer three questions:

- **Routing**: *which way?* The exact path (sequence of operations and work centres) a product follows, chosen to be the best and cheapest.
- **Loading**: *on whom?* Assigning specific jobs to machines, people or work centres by priority and capacity, so none is overloaded and none sits idle, and bottlenecks are avoided.
- **Scheduling**: *when?* The date and time each operation is to start and be completed.

Before all three comes **planning** in the narrow sense: deciding in advance what is to be done. Every organisation has a planning unit; a university's academic planning unit, for instance, sets the calendar and the timetable. Plans are made for method, machines, manpower and materials, with charts, manuals and production budgets.

## Think of it like this
<!-- bite: 08fe9bee-b7ed-45d1-8227-c1538665ec54 -->

Think of a journey from Lagos to Abuja. Routing is choosing the road (or the cheapest train route). Loading is deciding which bus and which driver take this group. Scheduling is the departure and arrival times on the ticket.

Where it stops matching: a factory runs hundreds of "journeys" at once over the same few "roads", so a change to one schedule ripples into all the others.

## Routing
<!-- bite: fb356b17-3061-4711-93b8-43fcc936bbc0 -->

**The routing procedure:**

1. decide which parts to make and which to buy;
2. determine the materials required;
3. determine the manufacturing operations and their sequence;
4. determine lot sizes;
5. determine scrap factors (how many extra to start to finish with enough good parts);
6. analyse the cost of production;
7. prepare the production control forms.

The output is the **route sheet**: for each operation, the work centre, set-up time, run time per piece, and the tools, jigs and fixtures needed. Good routing gives the best sequence, efficient use of machines, smooth flow and lower cost.

## Seeing a route sheet
<!-- bite: faaafd84-6e98-4522-824f-f910828b89d6 -->

![A route sheet for a drive shaft: six operations in order, each with its work centre, set-up time, run time per piece in minutes, and the tools or fixtures needed](images/ssg439-route-sheet.svg)

From this sheet, a lot of 50 shafts needs set-ups of $10 + 30 + 25 + 15 + 20 + 0 = 100$ minutes and run time of $50 \times (2 + 6.5 + 4 + 3 + 5 + 1.5) = 50 \times 22 = 1100$ minutes.

## Loading
<!-- bite: f301d67e-bbfa-4365-bd02-9f0d7f681bc8 -->

Loading compares the work assigned to each work centre with the hours it has. A machine loaded beyond its hours becomes a **bottleneck**: everything behind it waits. A machine loaded far below its hours wastes capacity. Loading charts (a bar per machine, filled to the hours booked) show this at a glance. The whole-plant version, checking a plan against hours available, is capacity planning, covered later in the course.

## Three levels of scheduling
<!-- bite: a5ac9389-e1e2-402a-bfe0-1f09d660851b -->

**A. Master scheduling.** A summary-level schedule: the main deliverables, the work breakdown and the key milestones; the crucial element of overall production planning. The process: gather demand data, plan capacity, plan inventory, develop the schedule, monitor and adjust. Examples: a car maker planning how many cars of each model to build each month; a food firm planning bread, cereal and drinks.

**B. Operation scheduling.** The sequence and timing of individual operations within the process, to use resources well and meet demand. Elements: operation sequence, start and completion times, resource allocation. Examples: batch scheduling (grouping similar products to cut set-ups); continuous scheduling (a steady flow at constant output).

**C. Detailed operation scheduling.** Every step of the flow, with resources, task dependencies and process constraints. Elements: a breakdown of operations, resource allocation, task dependencies, constraints, and buffer time. Examples: supply chains; hospital patient flow and appointments.

## The master production schedule
<!-- bite: 96a02d98-e98c-4411-8a67-a19e82c22188 -->

The **master production schedule (MPS)** states which end products will be made, in what quantities, in each period (usually each week) of the planning horizon. For example:

| Week | 1 | 2 | 3 | 4 |
| :--- | ---: | ---: | ---: | ---: |
| Model A fans | 200 | 0 | 200 | 0 |
| Model B fans | 0 | 150 | 0 | 150 |

It sits between the aggregate plan (totals by month) and the detailed shop schedule, and it drives material requirements planning, which works out which parts to order for it.

## Why scheduling is needed
<!-- bite: 1ff9f439-350a-48e4-8f5d-57f28e9efb0a -->

Scheduling:

1. ensures delivery on time;
2. balances workload, preventing idle time and bottlenecks;
3. cuts work in progress and lead time;
4. improves machine and labour utilisation;
5. coordinates materials, tools and manpower so they meet at the right machine.

**Areas of application:** manufacturing shop floors; project management and construction; hospitals (theatres, clinics); transport (airline crews, bus timetables); education (timetables, exams); maintenance.

## Factors affecting scheduling
<!-- bite: 6b1a72a3-4da7-46f9-a73b-74a8ad073ff1 -->

- customer due dates and priorities;
- availability of materials;
- machine capacity and condition;
- manpower available and its skills;
- the process sequence and set-up times;
- lot sizes;
- plant layout and material handling;
- maintenance plans;
- quality requirements.

## Worked example: a master schedule from demand
<!-- bite: 5ab84f74-9fa4-423a-9dbe-ee2de9cf0d0a -->

A firm makes one product. Forecast demand for weeks 1 to 4 is 300, 250, 400, 350; it has 450 in stock and makes in lots of 500. When must lots finish?

**Solution.** Track stock: week 1 starts with 450, uses 300, leaves 150. Week 2 needs 250 but only 150 is left, so a lot of 500 must be ready in week 2: $150 + 500 - 250 = 400$. Week 3: $400 - 400 = 0$, enough. Week 4 needs 350, so another lot is due in week 4: $0 + 500 - 350 = 150$.

| Week | 1 | 2 | 3 | 4 |
| :--- | ---: | ---: | ---: | ---: |
| Demand | 300 | 250 | 400 | 350 |
| MPS (lots finished) | 0 | 500 | 0 | 500 |
| Closing stock | 150 | 400 | 0 | 150 |

## Common pitfalls
<!-- bite: 98d779f3-0fdb-4a5e-b372-f8321ec72ddf -->

- Mixing up loading and scheduling. Loading is *who* does the work; scheduling is *when*.
- Giving the MPS as a monthly total. It is by end product and by period (usually weeks).
- Listing areas of application with no "why". Pair each with what scheduling protects there (on-time flights, no clash in an exam timetable).

## Check your understanding
<!-- bite: a82f72ca-a132-4e88-b5c8-47b03fa09523 -->

1. <!-- q: mcq id="ed050163-5b3f-4e4c-a5d0-03a62426ba59" -->
   Which document shows the sequence of operations, work centres, set-up and run times and the tools for a part?

   - [x] The route sheet
   - [ ] The master production schedule
   - [ ] The purchase order
   - [ ] The bin card

   <details><summary>Answer</summary>

   The route sheet, the output of routing.

   </details>

2. <!-- q: mcq id="6070ea6f-6f93-4229-97c0-7f9c1aa3f8af" -->
   What does the master production schedule state?

   - [ ] The machine each operation runs on
   - [x] Which end products, how many, in each period
   - [ ] The total output for the year only
   - [ ] The order in which jobs wait at one machine

   <details><summary>Answer</summary>

   End products, quantities and periods; it then drives material requirements planning.

   </details>

3. <!-- q: open id="c32882ca-649c-46bc-8856-f4aa6acd991d" -->
   Give three reasons scheduling is needed in an engineering establishment.

   <details><summary>Answer</summary>

   Any three of: on-time delivery; balancing workload to avoid idle time and bottlenecks; lower work in progress and lead time; better machine and labour use; coordinating materials, tools and people.

   </details>

## Before moving on
<!-- bite: 00762954-0a3b-4f72-8d62-e8baa10a073e -->

You can plan the path, the machine and the time for each job. **Next:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|04 — Dispatching, Follow-up and Inspection]], which puts the plan into action and checks it.

## Related
<!-- bite: beb62777-586d-4180-aa8e-29b7722a2c68 -->

- [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]: where these techniques sit

## About this lesson
<!-- bite: 79fa2513-ba4f-4904-9944-38e897654359 -->

**Level:** Introductory. **Covers:** planning, routing and its procedure, the route sheet, loading, master, operation and detailed operation scheduling, the MPS, need and areas of scheduling, factors affecting scheduling (SSG 439 2023/24 Q1b, Q5d; 2024/25 Q4a; 2025/26 Q3a, Q4a). **Sources:** the SSG 439 class notes and slides; the route-sheet picture drawn by `scripts/diagrams/ppc_ssg439.py`.
