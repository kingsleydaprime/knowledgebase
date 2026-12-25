---
id: 200ff1a9-c411-47fb-819c-11e1b3cdb575
---

# Introduction to Production Planning and Inventory Control

**Production planning and inventory control is deciding what to make, when, and how much stock to hold, so customers are served without tying up money in shelves of unused parts.**

## Before you start
<!-- bite: f3bbcd7b-57e3-4d43-a7ed-3107719b514b -->

The preparation is modest: picture a small workshop and ask what must be made, what must be bought in, and what full shelves cost. The forecasting lessons use averages and a least-squares line, so it helps to be comfortable with sums and square roots. If you have spent time with [[operations-research/index|Operations Research]], that neighbour subject may help, but it is not required here.

By the end of this lesson you can:

- say what this subject decides, in one plain sentence;
- name its central tension, serving customers versus tying up money in shelves;
- describe the route, from production systems and PPC through forecasting and plans to inventory, materials and the warehouse.

## What production planning and inventory control is
<!-- bite: f3649b46-ceca-4925-b952-779c292b4609 -->

A factory must decide, again and again, what to make, how much, on which machines, in what order, and with which materials bought in when. **Production planning and control (PPC)** makes those decisions and then checks that the shop floor follows them. **Inventory control** decides how much stock of every material, part and product to hold, and when to reorder.

The two meet everywhere: a schedule is useless without the materials, and stock is wasted if the schedule does not use it. Both rest on a forecast of what customers will want.

## Think of it like this
<!-- bite: 5bc5339e-a8f7-4893-b5e4-21714f23a88b -->

Think of cooking for friends you have invited but not yet told you the menu. Cook too little and guests go hungry. Cook far too much and money, fridge space and food are wasted on dishes nobody eats. A sensible cook plans quantities from who is coming, what each dish needs, and what spoils if kept.

Where the analogy stops working is that a factory plans over weeks and months, buys parts from suppliers with waiting times, and must check that its machines have enough hours for the plan. Guessing appetite becomes forecasting demand, and recipes become bills of materials. This subject makes that planning systematic, from the factory's objectives down to the warehouse shelf.

## What you'll learn in this subject
<!-- bite: 0e5eb9d0-0689-482f-973a-01a29fcd9f46 -->

The route has three parts.

**Production planning and control (01 to 05).** Production systems (job, batch, mass, continuous); what PPC is, its objectives, limitations and issues; routing, loading and scheduling, with the master production schedule; dispatching, follow-up, inspection and the material control cycle; sequencing rules, Johnson's rule and Gantt charts.

**Forecasting and medium-range plans (06 to 10).** Demand types; forecasting methods, moving averages, exponential smoothing and error measures; least-squares regression and correlation; aggregate planning; capacity planning; assembly line balancing.

**Inventory and materials (11 to 19).** Types and motives of inventory and stock levels; objectives and planning levels; inventory costs and the EOQ; ABC analysis; purchasing and quantity discounts; material requirements planning; just-in-time and kanban; distribution requirements planning; warehouse control.

The [[production-planning-and-inventory-control/ssg-439-question-bank|SSG 439 question bank]] holds the past papers with worked answers. Forecasting calculations come up more than anything else, so [[production-planning-and-inventory-control/07-forecasting|lesson 07]] and [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|lesson 08]] repay the most practice.

## Check your understanding
<!-- bite: b1705f86-8c3d-4d8b-81fc-54d1a2aeb8f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3cac5ca7" -->
   A planner holds enough stock to serve customers, but not so much that money sits unused on shelves. Which subject's aim is that?

   - [x] Production planning and inventory control, because it balances serving customers against tying up money in stock
   - [ ] Facility layout, because it arranges machines and paths inside a building
   - [ ] Reliability, because it predicts how long a system works before it fails

   <details><summary>Answer</summary>

   Production planning and inventory control, as defined in the first option.

   </details>

2. <!-- q: gap id="f4f97963" answers="dependent|independent" -->
   Demand comes in two kinds: independent demand, which must be forecast, and ___ demand, which can be calculated from the plan for another item.

   <details><summary>Answer</summary>

   Dependent. The demand types lesson covers independent and dependent demand, and why the difference matters.

   </details>

3. <!-- q: open id="d5958bbd" -->
   In your own words, why does the route put forecasting before the inventory lessons?

   <details><summary>Answer</summary>

   Model answer: every plan and every stock decision starts from an estimate of demand. Without a forecast there is nothing to schedule, no requirement to order for, and no basis for safety stock.

   </details>

## Before moving on
<!-- bite: d54ec226-84dd-489a-8c58-5800a612f0f3 -->

Done when you can summarise, in your own words, what this subject decides and name its three parts in order.

**Next:** [[production-planning-and-inventory-control/01-production-and-production-systems|01 — Production and Production Systems]], because the kind of production system decides how hard everything after it is to plan and control.

## Related
<!-- bite: e80577ae-0ab2-4bf2-8776-952be95afa21 -->

- [[production-planning-and-inventory-control/index|Production Planning and Inventory Control]]: the subject map with the route.
- [[production-planning-and-inventory-control/01-production-and-production-systems|01 — Production and Production Systems]]: the first lesson after this introduction.

## About this lesson
<!-- bite: 7cf85690-1d10-4968-9b1e-339cafaf5999 -->

**Level:** Beginner. **Covers:** what this subject decides, its three-part route, and where the past papers are. **Sources:** the Production Planning and Inventory Control subject index, rewritten on 2026-12-20 when the SSG 439 lessons were written from the course notes and papers.
