---
id: 3263cdbe-a6b8-449f-b8e7-cdb38e9d5607
---

# Production and Production Systems

**Production turns inputs (people, materials, machines, money, methods and management) into goods or services worth more than the inputs, and the way a plant is organised to do it (job, batch, mass or continuous) decides how hard it is to plan and control.**

## Before you start
<!-- bite: 07c5ccfa-6956-4400-8b45-4c42c5d49585 -->

No earlier lesson is needed. It helps to picture two very different workplaces: a tailor making one suit to measure, and a bottling line filling thousands of identical bottles an hour.

After this lesson you will be able to:

1. define production and name its inputs (the 6 Ms);
2. describe job, batch, mass and continuous production with their features and examples;
3. choose a production system from volume and variety;
4. tell a flow shop from a job shop and say why one is harder to schedule.

## What production is
<!-- bite: f5b35710-4ca8-4179-93c6-4d28e1ad7531 -->

**Production** is the transformation of inputs into outputs of greater value. Buffa calls it "a process by which goods and services are created". The inputs are often listed as the **6 Ms**: man (labour), material, machine, money, method and management.

Products are made in two broad ways:

- **by separation or extraction**: one input split into several outputs, such as crude oil into petrol, diesel and kerosene, or cane into sugar and molasses;
- **by assembly**: many parts joined into one product, such as a car or a television.

A service is production too: a hospital turns staff time, drugs and equipment into treated patients.

## Think of it like this
<!-- bite: ba284118-cc5d-4124-8a10-3a6699ecb954 -->

Think of feeding people. A home cook making a birthday cake to a customer's design works like a **job shop**: every order is different, the cook is skilled, the kitchen tools are general. A canteen that cooks rice for 500 every day works like **mass production**: one recipe, big pots, a fixed routine.

Where it stops matching: a factory has to decide all this in advance, for months, with machines that cost millions and cannot be swapped like pots. That is why the type of system shapes everything planning does later.

## The four production systems
<!-- bite: 890e1fe5-12e3-4f43-81db-ac2ec5f21f34 -->

| System | What it makes | Typical features | Examples |
| :--- | :--- | :--- | :--- |
| **Job (unit)** | one-off or small orders to the customer's specification | general-purpose machines grouped by function (a lathe section, a milling section); skilled workers; high work in progress; high unit cost; very flexible; hard to schedule | boilers to order, structural steel fabrication, tailoring, ship building |
| **Batch (intermittent)** | different products in lots on the same machines | partly to stock, partly to order; set-ups between batches; moderate flexibility | car components, printing, medicines, bakery lines |
| **Mass (flow)** | large volumes of a standard product, made to stock | special-purpose machines in line in the order of operations; conveyors; semi-skilled labour; low work in progress; very low unit cost; easy to plan; inflexible; high capital cost | cars, bottling, appliances |
| **Continuous (process)** | one material flowing non-stop through a fixed sequence | runs for days or months; automated; the plant is the process | refineries, cement, chemicals, sugar |

## Choosing a system: volume and variety
<!-- bite: d5736b54-ce0f-47a7-bfa5-31d7b83224cb -->

The choice depends mainly on **volume** (how many of each product) and **variety** (how many different products). Low volume and high variety point to job or batch production. High volume and low variety point to mass or continuous production. Plant capacity, lead time, the flexibility needed and cost also count.

## Seeing the volume–variety matrix
<!-- bite: 206155c4-6b85-48fe-8d38-5235f6e5285b -->

![The volume–variety matrix: job production at high variety and low volume, then batch, mass and continuous production as volume rises and variety falls](images/ssg439-volume-variety.svg)

Read it along the diagonal. Moving up and to the right, volume rises, variety falls, and unit cost and flexibility both drop. A plant that sits far off the diagonal (huge volume of custom products, say) usually struggles.

## Flow shop and job shop
<!-- bite: 59691b8c-442b-41d3-9c74-edeff102e486 -->

These two words describe how jobs move through machines, and they decide how hard scheduling is.

- In a **flow shop** every job follows the same machine sequence, such as M1 then M2 then M3. A bottling line or a car assembly line is a flow shop. Scheduling means choosing the order of jobs on a fixed route (Johnson's rule does this for two machines) and balancing the line.
- In a **job shop** each job has its own route through general-purpose work centres: a machine shop making custom parts, or a hospital where each patient visits different departments. Scheduling must handle different routings, a queue at every machine, and priority rules for which job goes next, so it is much more complex.

## Worked example: classifying plants
<!-- bite: 56ca63bd-ea53-4609-86a5-36cd9c229498 -->

Classify each plant and say whether it is a flow shop or a job shop.

1. A cement works running 24 hours a day.
2. A fabrication shop that makes steel gates and staircases to customers' drawings.
3. A pharmaceutical plant that makes 40 products, each in lots of 50,000 tablets.
4. A car assembly line making one model in three colours.

**Answers.**

1. Continuous: one material, a fixed sequence, non-stop. A flow shop.
2. Job production: every order differs. A job shop.
3. Batch production: different products in lots on shared machines, with set-ups between them. Usually a flow shop for each product, with changeovers.
4. Mass production: a standard product on a line; the colour changes are trivial. A flow shop.

## Your turn
<!-- bite: 375e746a-b143-449e-bc6e-0d2df576e2bd -->

A printing press prints school textbooks in runs of 20,000, then switches to wedding cards in runs of 300. Which system is this, and what cost does the switch add?

<details><summary>Answer</summary>

Batch (intermittent) production. Each switch needs a **set-up**: changing plates, paper and ink, and running test sheets. Set-up time and spoiled sheets are a cost paid once per batch, which is why batch plants care about batch sizes.

</details>

## Common pitfalls
<!-- bite: eba78b04-2af2-47a0-bf56-19f5ebd0d555 -->

- Calling batch production "mass production" because the batches are large. If the same machines make different products in turn, it is batch.
- Saying a job shop is "less efficient" without saying why: its machines are general, its workers skilled and its work in progress high, which buys flexibility.
- Forgetting that services are production too.

## Check your understanding
<!-- bite: 21bef46b-c3a0-41b0-86fb-f6698b52f66a -->

1. <!-- q: mcq id="d817bff9-3668-4760-9c9e-891e7b1e38fc" -->
   Which system has special-purpose machines laid out in the order of operations, low work in progress and very low unit cost?

   - [ ] Job production
   - [ ] Batch production
   - [x] Mass (flow) production
   - [ ] Project production

   <details><summary>Answer</summary>

   Mass (flow) production: a fixed sequence of special machines makes a standard product cheaply but inflexibly.

   </details>

2. <!-- q: mcq id="ee005bd8-d474-4869-b48b-6a87319b13a3" -->
   Why is a job shop harder to schedule than a flow shop?

   - [x] Each job has its own route, so there are queues at every work centre and priorities to set
   - [ ] Job shops have fewer machines
   - [ ] Flow shops never need sequencing
   - [ ] Job shops make only one product

   <details><summary>Answer</summary>

   Different routings mean every work centre has its own queue, and the planner must decide which job goes next at each one.

   </details>

3. <!-- q: open id="b5ef92a8-622f-405a-a437-09afc30312aa" -->
   Name the 6 Ms of production.

   <details><summary>Answer</summary>

   Man (labour), material, machine, money, method and management.

   </details>

## Before moving on
<!-- bite: cc6d10d0-f516-4c34-b459-1f70d9f80389 -->

You can say what production is and recognise the four systems. **Next:** [[production-planning-and-inventory-control/02-production-planning-and-control|02 — Production Planning and Control]], which plans and steers production in any of these systems.

## Related
<!-- bite: 687be072-6dd9-4eb5-a34d-1fa68eb8d22a -->

- [[production-planning-and-inventory-control/index|Production Planning and Inventory Control]]: the subject map
- [[manufacturing-systems-automation/index|Manufacturing Systems and Automation]]: how these systems are equipped and automated

## About this lesson
<!-- bite: c6569eb2-bb1b-4ce9-8344-c91d5c333a2b -->

**Level:** Introductory. **Covers:** production and its inputs, job, batch, mass and continuous production, the volume–variety choice, flow shop and job shop (SSG 439 2025/26 Q3b). **Sources:** the SSG 439 class notes and the Industrial Engineering and Organisation Management text; picture drawn by `scripts/diagrams/ppc_ssg439.py`.
