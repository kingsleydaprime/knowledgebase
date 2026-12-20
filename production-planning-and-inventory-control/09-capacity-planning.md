---
id: 45c9a13c-9629-4a8c-88b6-8763c94d9863
---

# Capacity Planning

**Capacity is the most a plant can produce in a period; capacity planning checks every plan against it, at the long-range, rough-cut and detailed levels, and decides what to do when the load is more than the hours available.**

## Before you start
<!-- bite: ba4356c9-c163-4c69-b61a-1f3ad01b20ea -->

You should have worked through [[production-planning-and-inventory-control/08-aggregate-planning|Aggregate Planning]].

After this lesson you will be able to:

1. distinguish design, effective and actual capacity, and compute utilisation and efficiency;
2. describe resource planning, rough-cut capacity planning and capacity requirements planning;
3. compute available hours and compare them with a load profile;
4. choose a response to overload or underload, and a lead, lag or match strategy.

## What capacity is
<!-- bite: 406d984d-a224-4cda-8327-427a685a4d92 -->

**Capacity** is the maximum output a system can produce in a period. Three versions:

- **design capacity**: the most possible under ideal conditions;
- **effective capacity**: what is possible allowing for planned losses (maintenance, set-ups, breaks, product mix);
- **actual output**: what is really produced, after unplanned losses (breakdowns, absenteeism, shortages).

From these, **utilisation** $= \text{actual}/\text{design}$ and **efficiency** $= \text{actual}/\text{effective}$.

## Think of it like this
<!-- bite: 099cc733-18fb-46da-b76c-d554c8d40dbe -->

Think of a lecture hall with 300 seats (design capacity). Fire rules and aisles allow 270 (effective capacity). On a rainy Monday, 240 turn up (actual). The hall is 80 % utilised but 89 % efficient against what it can really hold.

Where it stops matching: a factory's "seats" are machine hours, and every product uses them differently, so capacity depends on the mix being made.

## Worked example 1: utilisation and efficiency
<!-- bite: 2b7382f6-5b0b-4a20-9a4e-1f180f797f04 -->

A bottling line is designed for 100 crates an hour. Allowing for cleaning and changeovers, its effective capacity is 80. Last week it averaged 72.

- Utilisation $= 72/100 = 72$ %.
- Efficiency $= 72/80 = 90$ %.

The line is running well against what it can realistically do; the gap from 100 is in the planned losses, so the way to gain output is faster changeovers, not harder work.

## Levels of capacity planning
<!-- bite: 0d9455a3-e098-4256-bbe4-6cd99da15069 -->

Each planning level has its capacity check:

| Plan | Capacity check | Horizon |
| :--- | :--- | :--- |
| Business and aggregate plans | **Resource planning**: plants, major equipment, workforce | years, months |
| Master production schedule | **Rough-cut capacity planning (RCCP)**: key work centres only, using bills of labour | weeks |
| Material requirements plan | **Capacity requirements planning (CRP)**: every work centre, from planned orders and routings | weeks, days |
| Shop-floor schedule | **Input/output control**: actual against planned load | days |

A plan that fails its capacity check must change before it is released.

## Available hours
<!-- bite: 24638284-9abb-4e50-b849-431dbd254d7d -->

Available capacity in hours is

$\text{machines} \times \text{shifts} \times \text{hours per shift} \times \text{days} \times \text{utilisation} \times \text{efficiency}$

(texts differ in whether they apply one factor or both; say which).

## Worked example 2: a load profile
<!-- bite: ba6fab21-1901-418f-b3e3-ba9bdfb0e881 -->

A machining centre has 3 machines, 2 shifts of 8 hours, 5 days a week, and runs at 85 % of scheduled time. The planned load for the next four weeks is 180, 230, 195 and 250 machine hours.

**Available.** $3 \times 2 \times 8 \times 5 \times 0.85 = 204$ hours a week.

**Compare.** Weeks 1 and 3 fit (180 and 195). Weeks 2 and 4 are overloaded by 26 and 46 hours.

**Total.** The load is $855$ hours against $4 \times 204 = 816$: even moving work between weeks cannot fix it; 39 extra hours are needed in total.

## Seeing the load profile
<!-- bite: 78ccb7f6-cdb9-4bc6-8e63-986206cf49d0 -->

![Load profile for four weeks against available capacity of 204 hours: weeks 2 and 4 are overloaded (230 and 250 hours), weeks 1 and 3 fit](images/ssg439-capacity-load.svg)

The dashed line is what the centre can do; each bar is what the plan asks.

## Responding to overload and underload
<!-- bite: 9bfc5603-e20d-4117-a485-419b16b121a0 -->

**Overload (load above capacity):**

- add capacity: overtime, an extra shift, temporary workers, subcontracting, alternate routings to other machines;
- reduce load: move work to earlier or later periods with spare hours (levelling), split lots, renegotiate due dates.

**Underload:** pull work forward, do preventive maintenance and training, reduce shifts, bring subcontracted work back in-house.

For worked example 2: pull 24 hours of week-2 work forward into week 1 (its spare hours), leaving week 2 only 2 hours over; pull 9 hours of week-4 work into week 3, leaving week 4 37 hours over. That 39 hours is the true shortfall. A weekend overtime shift on all 3 machines gives $3 \times 8 \times 0.85 = 20.4$ hours, so week 4 needs two such shifts (40.8 hours) and week 2 a couple of hours of evening overtime.

## Long-term capacity strategies
<!-- bite: d39f6d09-d71e-423f-a938-56b0da2a1a3d -->

- **Lead:** add capacity before demand grows. Never short, but pays for idle capacity.
- **Lag:** add capacity only after demand has grown. Cheap, but loses sales while short.
- **Match (track):** add in small steps alongside demand; a compromise.

Capacity decisions also weigh economies of scale, the lumpiness of equipment (you cannot buy half a furnace) and the cost of being short against the cost of being idle.

## Common pitfalls
<!-- bite: 13b78d34-b35f-426d-9704-442e84df9a4a -->

- Using design capacity in a load check. Use what the plant can really deliver.
- Fixing an overload week without checking the total: levelling only works if total load fits total capacity.
- Mixing up utilisation (against design) and efficiency (against effective).

## Check your understanding
<!-- bite: 872dd3fd-1d0f-4b6f-8698-0f82dd5e6dfb -->

1. <!-- q: exact id="a35acaf1-8cce-4278-b28d-c83c951a06fc" answer="75" -->
   Design capacity is 200 units a day, effective capacity 160, and actual output 120. What is the efficiency, in percent?

   <details><summary>Answer</summary>

   $120/160 = 75$ %. (Utilisation is $120/200 = 60$ %.)

   </details>

2. <!-- q: mcq id="f16a471b-078f-405c-8063-2b0b0baa6f39" -->
   Which capacity check is applied to the master production schedule, using key work centres only?

   - [ ] Resource planning
   - [x] Rough-cut capacity planning
   - [ ] Capacity requirements planning
   - [ ] Input/output control

   <details><summary>Answer</summary>

   Rough-cut capacity planning checks the MPS against the critical work centres.

   </details>

3. <!-- q: open id="c205a35d-59ec-4d32-a682-0acaccfdca81" -->
   Give three ways to deal with a week in which load exceeds capacity.

   <details><summary>Answer</summary>

   Any three of: overtime or an extra shift; temporary workers; subcontracting; alternate routings; moving work to a week with spare hours; splitting lots; renegotiating due dates.

   </details>

## Before moving on
<!-- bite: 2d3ee348-a126-4ecc-8b4f-82b593e89334 -->

You can measure capacity, check a plan against it and fix the mismatch. **Next:** [[production-planning-and-inventory-control/10-assembly-line-balancing|10 — Assembly Line Balancing]], capacity planning inside one production line.

## Related
<!-- bite: 3c407941-ec96-4b03-ad94-c69f2f3a8239 -->

- [[production-planning-and-inventory-control/08-aggregate-planning|Aggregate Planning]]: the plan being checked
- [[facility-planning/index|Facility Planning]]: long-range capacity and plant design

## About this lesson
<!-- bite: 19449312-0f63-4841-bbe3-9938b9dc50b4 -->

**Level:** Intermediate. **Covers:** design, effective and actual capacity; utilisation and efficiency; resource planning, RCCP, CRP and input/output control; available hours and load profiles; responses to overload; lead, lag and match strategies. **Sources:** standard production-planning texts, as SSG 439 lists capacity planning on its outline without worked numbers in the notes; every number checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`.
