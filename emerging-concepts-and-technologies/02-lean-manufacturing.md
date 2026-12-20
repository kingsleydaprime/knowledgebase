---
id: 8c3899ea-d8a2-41f8-93d7-61ce2bbc9e9a
---

# Lean Manufacturing

In a typical factory, a part spends a few minutes being worked on and days waiting in piles. Lean manufacturing is the discipline of finding that waiting and every other kind of waste, and removing it. This lesson covers the lean principles and wastes, push and pull, the main lean tools, and the four numbers lean engineers calculate: takt time, the bottleneck, lead time and kanban cards.

## Before you start
<!-- bite: bf2265c4-6a23-4e92-a637-21986bcf07af -->

You should have read [[emerging-concepts-and-technologies/01-the-history-of-technology|01 — The History of Technology]], which places lean in Industry 2.0 and 3.0 factories.

After this lesson you will be able to:

1. state the five lean principles and tell value-added from non-value-added work;
2. name the three Ms and the eight wastes (TIMWOOD plus skills);
3. compare push and pull production and explain kanban, JIT, 5S, kaizen and Lean Six Sigma;
4. calculate takt time, find the bottleneck, work out lead time and the value-added share from a value stream map, and size a kanban loop.

## What lean is
<!-- bite: a1a917b8-c668-4461-af08-f1d800d593da -->

**Lean manufacturing** comes from the **Toyota Production System (TPS)**, built by Taiichi Ohno and Shigeo Shingo after the Second World War. Its aim is to give the customer the most value with the least waste.

## The five lean principles
<!-- bite: 17ab1ee6-43d6-4d6d-a0fd-7f1533578753 -->

The **five lean principles**:

1. **Value:** decide what the customer will actually pay for.
2. **Value stream:** map every step from raw material to customer.
3. **Flow:** make the product move through the steps without stopping, using **just-in-time (JIT)** production, cells and standard work.
4. **Pull:** make only what the next step asks for.
5. **Perfection:** keep improving, for ever (**kaizen**).

Work is **value-added (VA)** when it changes the product, the customer will pay for it, and it is done right first time. Anything else is **non-value-added (NVA)**.

## The three Ms
<!-- bite: b591847e-b524-47fc-8dd5-2d1696ba881a -->

Lean names three kinds of waste, the **three Ms**:

1. **Muda:** non-value-added work.
2. **Mura:** unevenness, such as a busy Monday and an idle Friday.
3. **Muri:** overburden on people or machines.

## The eight wastes
<!-- bite: 55322ca4-ad94-4b34-a344-72e7d1fc9fbd -->

Muda is split into the **seven wastes**, remembered as **TIMWOOD**, plus an eighth:

1. **T**ransport: moving materials more than needed.
2. **I**nventory: more stock and work in progress (WIP) than needed.
3. **M**otion: people moving, reaching and searching more than needed.
4. **W**aiting: people or parts idle.
5. **O**ver-production: making more, or earlier, than needed. Ohno called it the worst waste, because it creates the others.
6. **O**ver-processing: more work than the customer requires, such as polishing a hidden surface.
7. **D**efects: scrap and rework.
8. **S**kills: unused talent, when workers' ideas are ignored.

## Push and pull
<!-- bite: 1fd894fc-c827-4be8-8086-184ba22a31c2 -->

1. **Push production** makes goods to a forecast or schedule and pushes them to the next step whether it is ready or not. It risks over-production, high inventory and hidden defects.
2. **Pull production** makes goods only when the next step (or the customer) signals that it has used some. It keeps WIP low and responds quickly to real demand.

Pull rests on producing to actual demand, small batches, continuous flow, takt time and visual control. **Just-in-time (JIT)** means the right part, in the right amount, at the right time.

**Kanban** ("signboard") is the signal that makes pull work: a card or empty container that authorises making or moving a fixed quantity. No card, no production, so kanban caps the WIP and links stations and suppliers.

## Lean tools
<!-- bite: 49e18d40-5fab-455b-b8b7-d490710b9d95 -->

1. **5S** organises a workplace: **Sort** (remove what isn't needed), **Set in order** (a place for everything), **Shine** (clean and inspect), **Standardise**, **Sustain**. It cuts motion, waiting, searching and defects.
2. **Kaizen**, "change for the better": many small improvements by everyone. A fixture that saves 20 s of reaching per part saves 2.5 hours a day at 450 parts a day.
3. **Poka-yoke:** mistake-proofing, such as a plug that only fits one way.
4. **SMED** (single-minute exchange of die): cut changeover times, so small batches become affordable.
5. **Visual management:** andon lights and boards that show problems at a glance.
6. **Root-cause analysis:** "5 whys" and fishbone diagrams.

## Lean, Six Sigma and Lean Six Sigma
<!-- bite: e07ea036-cca7-40f6-946a-a738137b456c -->

1. **Lean** removes waste and improves **flow and speed**.
2. **Six Sigma** removes **variation and defects**, using statistics and the DMAIC cycle (Define, Measure, Analyse, Improve, Control). It is taught in [[statistical-quality-control/09-six-sigma|Six Sigma]].
3. **Lean Six Sigma (LSS)** combines them: lean makes the process fast and simple, Six Sigma makes it consistent. A slow process with no defects, or a fast one full of defects, is still poor.

For a Nigerian car maker (Innoson, for example), LSS offers lower cost and fewer defects against imported cars, stronger local suppliers and export potential. The barriers are unreliable power and infrastructure, imported components and a thin supplier base, skills gaps, the culture change it needs from managers, funding, and weak data collection.

## Takt time and the bottleneck
<!-- bite: baaef227-b3c7-4053-9f2e-1740dfc81a34 -->

**Takt time** is the pace demand sets: how often one unit must be finished. It is the available working time per day divided by the customer demand per day: $\text{takt time} = \dfrac{\text{available time}}{\text{demand}}$.

1. Every step's **cycle time** (the time it takes to do its work on one unit) must be **at most the takt time**, or demand cannot be met.
2. The **bottleneck** is the step with the longest cycle time. It sets the capacity of the whole line: capacity = available time ÷ bottleneck cycle time.

## Worked example 1: takt time and the bottleneck
<!-- bite: 71f7f81b-59ab-47b9-9b77-7b42a8c8df41 -->

**Formula.** takt = available time ÷ demand; capacity = available time ÷ bottleneck cycle time.

**What we know:** a bracket line works an 8-hour shift with a 30-minute break, and the customer wants 450 brackets a day. The four steps take: cutting 42 s, drilling 55 s, bending 38 s, packing 30 s. **What we want:** the takt time, the bottleneck, the capacity, and whether the line can meet demand.

**Put in the values:** available time = 8 × 3600 − 30 × 60 = **27,000 s**. Takt = 27,000 ÷ 450 = **60 s**. The bottleneck is **drilling at 55 s**, so capacity = 27,000 ÷ 55 = **490 brackets a day**. Every step is under 60 s, so the line meets demand, with drilling the step to watch.

## Seeing worked example 1
<!-- bite: 489609f9-af64-4cc8-b706-3b00907e411d -->

![Worked example 1: bar chart of cycle times against the takt time of 60 seconds. Cutting 42 s, drilling 55 s (the bottleneck, in red), bending 38 s and packing 30 s: all four bars are below the takt line.](images/ec-02-takt.svg)

## Worked example 2: lead time from a value stream map
<!-- bite: 6772d6a1-347a-4c0a-b0ea-7dddf45f8ceb -->

**Formula.** waiting time of a pile = parts in the pile ÷ daily demand; lead time = total waiting time + total work time; value-added share = work time ÷ lead time.

**What we know:** the line of example 1 has piles of 300, 200 and 150 parts between its steps, and demand is 450 a day (27,000 s of working time). The work time is 42 + 55 + 38 + 30 = 165 s. **What we want:** the lead time and the value-added share.

**Put in the values:** waiting = 300/450 + 200/450 + 150/450 = 0.67 + 0.44 + 0.33 = **1.44 days** = 1.444 × 27,000 = **39,000 s**. Lead time = 39,000 + 165 = 39,165 s. Value-added share = 165 ÷ 39,165 = **0.42%**. A bracket is worked on for under half a percent of its time in the factory.

## Seeing worked example 2
<!-- bite: 561ea93d-042d-4b8c-ac77-daefcddbda03 -->

![Worked example 2: a value stream map. Four steps (cutting 42 s, drilling 55 s, bending 38 s, packing 30 s) separated by inventory triangles of 300, 200 and 150 parts. The timeline below adds 1.44 days of waiting against 165 seconds of work: a value-added share of 0.42 percent.](images/ec-02-vsm.svg)

## Worked example 3: how many stations?
<!-- bite: a5fc5e88-73b8-4368-a59b-c252286c8843 -->

**Formula.** minimum number of stations = total work time ÷ takt time, rounded **up**.

**What we know:** total work time 165 s, takt time 60 s. **What we want:** the fewest stations that could meet demand if the work were rebalanced.

**Put in the values:** 165 ÷ 60 = 2.75, which rounds up to **3 stations**, each with about 55 s of work. The four-station line above has slack: rebalancing could free one operator. This is what lean means by "system redesign beats local optimisation".

## Worked example 4: sizing a kanban loop
<!-- bite: 303aac9b-f38c-40a0-9b90-7b1109a3775d -->

**Formula.** number of kanban cards N = D × L × (1 + safety factor) ÷ C, rounded up, where D is demand per hour, L is the replenishment lead time in hours, and C is the parts per container.

**What we know:** a station uses 60 parts an hour, the supplier takes 2 hours to refill a container, containers hold 20 parts, and the safety factor is 10%. **What we want:** the number of cards.

**Put in the values:** N = 60 × 2 × 1.1 ÷ 20 = 6.6, which rounds up to **7 cards**. At most 7 containers, 140 parts, can ever be in the loop.

## Seeing worked example 4
<!-- bite: 745bbb8d-4ae5-455e-a566-141baa64a323 -->

![Worked example 4: a kanban loop. Full containers of 20 parts move from the upstream supplier to the downstream station; each empty container sends its card back upstream as the signal to make one more. N = 60 x 2 x 1.1 / 20 = 6.6, rounded up to 7 cards.](images/ec-02-kanban.svg)

## Your turn: a takt time
<!-- bite: 421d65cd-321a-4d73-99f1-caccfa56f535 -->

A plant works 7.5 hours a day with no breaks, and the customer orders 300 units a day. What is the takt time? Can a step with a 95 s cycle time keep up?

<details><summary>Check</summary>

Available time = 7.5 × 3600 = 27,000 s, so takt = 27,000 ÷ 300 = **90 s**. A 95 s step is slower than takt, so it cannot keep up: it is the bottleneck, and must be split or sped up.

</details>

## Common pitfalls
<!-- bite: c42767a4-f04e-49d4-9ef9-94d778c76f25 -->

1. **Mixing up takt time and cycle time.** Takt is set by the customer; cycle time is set by the process.
2. **Rounding stations or kanban cards down.** Always round up, or demand is not met.
3. **Speeding up a step that isn't the bottleneck.** It only builds a bigger pile in front of the bottleneck.
4. **Calling inventory an asset in lean terms.** Piles hide defects and lengthen lead time.
5. **Saying lean and Six Sigma are the same.** Lean attacks waste and delay; Six Sigma attacks variation.

## Check your understanding
<!-- bite: 071d387f-264b-42d2-91ab-4fd59bdeaca8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd3ae9a5-a222-45b5-8c19-c8ffad64c6b6" -->
   Which waste did Taiichi Ohno call the worst, because it creates the others?

   - [ ] Defects
   - [x] Over-production
   - [ ] Motion
   - [ ] Waiting

   <details><summary>Answer</summary>

   Over-production: it creates inventory, transport, waiting and hidden defects.

   </details>

2. <!-- q: exact id="b8490d1a-02cc-4499-b8c2-202f437adcb6" answer="60" -->
   A plant has 28,800 s of working time a day and demand of 480 units a day. What is the takt time, in seconds?

   <details><summary>Answer</summary>

   28,800 ÷ 480 = 60 s.

   </details>

3. <!-- q: exact id="7ee09eaf-21e6-4425-b4c3-04aa8425f04e" answer="6" -->
   A station uses 50 parts an hour, refilling takes 1 hour, containers hold 10 parts, and the safety factor is 20%. How many kanban cards are needed?

   <details><summary>Answer</summary>

   50 × 1 × 1.2 ÷ 10 = 6 cards.

   </details>

4. <!-- q: mcq id="1bc0c320-58e8-46e0-b970-c6ae57435876" -->
   What does pull production use to decide when to make more?

   - [ ] A monthly sales forecast
   - [x] A signal that the next step has used some, such as a kanban card
   - [ ] The fastest machine's speed
   - [ ] The size of the warehouse

   <details><summary>Answer</summary>

   Pull makes only on a signal of real use from downstream.

   </details>

5. <!-- q: open id="ba1f0255-06ad-41e4-be00-4ddd3497b3fc" -->
   Name the eight wastes and give a factory example of any two.

   <details><summary>Answer</summary>

   Transport, inventory, motion, waiting, over-production, over-processing, defects and unused skills. For example, waiting: an operator idle while a machine is changed over; motion: walking to a distant store for each fastener.

   </details>

## Before moving on
<!-- bite: 851fff78-3bb5-4019-85ec-5674f1fcc753 -->

You can name the lean principles and wastes, compare push and pull, and calculate takt time, the bottleneck, lead time, stations and kanban cards. **Next:** [[emerging-concepts-and-technologies/03-space-technology|03 — Space Technology]].

## Related
<!-- bite: cfd57dce-7d8d-4347-8dfe-e9ba566a56d6 -->

- [[statistical-quality-control/09-six-sigma|Six Sigma]]: the statistics side of Lean Six Sigma.
- [[emerging-concepts-and-technologies/ssg-437-question-bank|SSG 437 question bank]]: past exam questions on lean, push and pull, kanban and Lean Six Sigma.
- [[emerging-concepts-and-technologies/index|Emerging Concepts and Technologies]]

## About this lesson
<!-- bite: 9264dfb1-7ea2-4c3c-a8d3-cacd33b1ffe5 -->

**Level:** Beginner. **Covers:** the lean principles, the three Ms and eight wastes, push and pull, kanban and JIT, lean tools, Lean Six Sigma, takt time, the bottleneck, value stream lead time and kanban sizing. **Sources:** the SSG 437 lecture notes on the foundations of lean manufacturing and on lean tools, value stream mapping and takt time (whose bracket-factory example these numbers are adapted from), and the course's 2020/21 and 2023/24 papers.
