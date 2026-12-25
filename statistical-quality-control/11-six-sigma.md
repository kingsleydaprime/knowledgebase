---
id: 47c3b2c2-2ecc-4032-ae94-9c4827dd529e
---

# Six Sigma

**Six Sigma is a method for reducing variation until a process makes no more than 3.4 defects per million opportunities, run through the DMAIC road map by a team of trained belts.**

## Before you start
<!-- bite: 839cdfbd-e7df-4a94-8cf3-201d96073a71 -->

You should have read [[statistical-quality-control/07-process-capability|07 — Process Capability]] and [[statistical-quality-control/09-process-improvement|09 — Process Improvement]].

After this lesson you will be able to:

1. explain where 3.4 defects per million comes from;
2. compute DPU, DPO, DPMO, the sigma level and rolled throughput yield;
3. describe CTQs, DMAIC with its tools, and DFSS, and compare them;
4. allocate tolerances, use the Taguchi loss function, and describe the Six Sigma organisation.

## What Six Sigma is
<!-- bite: bf311d26-ac33-4dd5-9adc-8e4be4ebd30f -->

Motorola set itself a target in 1987: no more than 3.4 defects per million opportunities. Where does that odd number come from?

A **Six Sigma** process has its specification limits **six standard deviations** from the target, so $C_p = 2$. Experience shows that a process mean drifts by up to about **1.5$\sigma$** over the long term. Even after that drift, the nearer limit is still $6 - 1.5 = 4.5\sigma$ away, and the tail beyond it is $1 - \Phi(4.5) = 0.0000034$: **3.4 defects per million opportunities (DPMO)**.

## Think of it like this
<!-- bite: 0f44e924-6c5b-4510-a623-76fc0f114dc7 -->

Think of a danfo driver keeping to the middle of a lane. If the lane is much wider than the bus, a little wobble never touches the line, and even if the driver drifts towards one side over a long day, the bus still almost never crosses it. Six Sigma makes the lane (the specification) wide compared with the wobble (the spread), so that even after a drift the process almost never crosses a limit.

Where it stops matching: a driver can see the line, but a process cannot, so its drift has to be caught with control charts.

## Seeing Six Sigma
<!-- bite: 4203b600-abf2-45a3-912c-3c88bb872351 -->

![A normal curve centred on the target (dashed) and the same curve drifted 1.5 sigma to the right (solid), between specification limits at plus and minus 6 sigma. After the drift, the upper limit is 4.5 sigma away, leaving 3.4 defects per million opportunities.](images/sqc-09-six-sigma.svg)

## Defect metrics
<!-- bite: fc53ec75-7b65-44d6-ac06-37daeda56b8c -->

An **opportunity** is a chance for a defect: each critical feature of a unit. Then:

1. **DPU** (defects per unit) = defects ÷ units.
2. **DPO** (defects per opportunity) = defects ÷ (units × opportunities per unit).
3. **DPMO** = DPO × 1,000,000.
4. **Sigma level** ≈ $z(1 - \text{DPO}) + 1.5$, where $z(q)$ is the normal value with $\Phi(z) = q$ and the 1.5 adds back the long-term drift.

**Rolled throughput yield (RTY)** is the chance a unit passes **every** step first time, with no rework: $\text{RTY} = Y_1 \times Y_2 \times \dots \times Y_k$. It is lower than the average yield, and it exposes the **hidden factory**: all the rework that final-yield figures hide.

## Worked example 1: DPMO and sigma level
<!-- bite: db4914c9-cb32-4b2a-9abd-7d5d33b565e2 -->

**Formula.** $\text{DPO} = D/(U \times O)$; $\text{DPMO} = 10^6\,\text{DPO}$; sigma ≈ $z(1 - \text{DPO}) + 1.5$.

**What we know:** 2,000 invoices, each with 5 fields that can be wrong; 120 errors found. **What we want:** DPU, DPMO and the sigma level.

**Put in the values:** $\text{DPU} = 120/2000 = \mathbf{0.06}$. $\text{DPO} = 120/10{,}000 = 0.012$, so $\text{DPMO} = \mathbf{12{,}000}$. $z(0.988) = 2.26$, so the sigma level is $2.26 + 1.5 = \mathbf{3.76}$: a long way from 6.

## Worked example 2: rolled throughput yield
<!-- bite: 4faaeae8-a3fa-4f07-b1b6-b8f487012642 -->

**Formula.** $\text{RTY} = Y_1 Y_2 \cdots Y_k$.

**What we know:** four steps have first-time yields 0.97, 0.94, 0.99 and 0.92. **What we want:** the RTY.

**Put in the values:** $0.97 \times 0.94 = 0.912$; $\times 0.99 = 0.903$; $\times 0.92 = \mathbf{0.830}$. Only 83% of units pass every step first time, though the average step yield is 95.5%; 17% need some rework.

## Seeing worked example 2
<!-- bite: 19c91220-af87-4381-bca8-2dad08ec6ca8 -->

![Worked example 2: bars for the four step yields 0.97, 0.94, 0.99 and 0.92, and a line for the running product falling 0.970, 0.912, 0.903 and 0.830.](images/sqc-09-rty.svg)

## Critical-to-quality characteristics
<!-- bite: a1aedf74-a772-43b8-ab6e-4d5c886b4272 -->

A **critical-to-quality (CTQ)** characteristic turns the voice of the customer into something measurable with a target and limits: "customers hate waiting" becomes "waiting time under 10 minutes". CTQs fix a project's scope, its measures and its control plan.

## DMAIC
<!-- bite: cc1482ce-3729-4f3a-8b11-2f5ced8a860b -->

**DMAIC** improves an **existing** process, with typical tools in each phase:

1. **Define:** project charter, SIPOC map (suppliers, inputs, process, outputs, customers), CTQ tree.
2. **Measure:** process map, data collection, gauge R&R (is the measurement system good enough?), baseline capability.
3. **Analyse:** fishbone, Pareto, hypothesis tests, regression, 5 whys.
4. **Improve:** designed experiments, brainstorming, failure mode and effects analysis (FMEA), pilot runs.
5. **Control:** control charts, a control plan and standard procedures, out-of-control action plans, poka-yoke.

## Seeing DMAIC
<!-- bite: 88151dd6-ddf9-49c4-b7ee-fa52e5188d26 -->

![DMAIC as five boxes in a row: Define (charter, SIPOC), Measure (gauge R and R, capability), Analyse (fishbone, tests), Improve (designed experiments, FMEA) and Control (charts, SOPs).](images/sqc-09-dmaic.svg)

## A DMAIC example: bank waiting time
<!-- bite: 446bd475-fc94-43cf-9de9-809e0ed69672 -->

1. **Define:** a charter with the CTQ "waiting time under 10 minutes".
2. **Measure:** time studies and a process map; baseline average wait.
3. **Analyse:** a Pareto of delay causes, a fishbone, queue analysis of arrival peaks.
4. **Improve:** flexible tellers at peaks, a queue-management system, online and self-service channels, tested by a pilot and checked with FMEA.
5. **Control:** an individuals chart of waiting time, standard procedures, staffing rules and a control plan.

## DFSS and DMAIC compared
<!-- bite: 472a6c77-f5ac-46a3-9592-936b44489b9b -->

**Design for Six Sigma (DFSS)** designs new products and processes to be capable from the start, often with the road map **DMADV**: Define, Measure (CTQs and benchmarks), Analyse (concepts), Design (details and tolerances), Verify (pilot and capability).

| | DMAIC | DFSS (DMADV) |
|---|---|---|
| Purpose | reactive: fix an existing process | proactive: design it right |
| Applies to | existing products and processes | new products and processes |
| Output | an improved, controlled process | a new design capable at Six Sigma |

DFSS is called **upstream** variation reduction because it removes variation at its source, the design, before production starts.

## Worked example 3: tolerance stack-up
<!-- bite: f931a82e-469e-4a6c-a504-af48c8cee0aa -->

**Formula.** Worst case: $T = \sum T_i$. Statistical (root sum of squares): $T = \sqrt{\sum T_i^2}$.

**What we know:** four parts, each $\pm 0.05$ mm, stack end to end. **What we want:** the assembly tolerance both ways, and the part tolerance needed to hold the assembly to $\pm 0.10$ mm.

**Put in the values:** worst case $4 \times 0.05 = \mathbf{\pm 0.20}$ mm. Root sum of squares $\sqrt{4 \times 0.05^2} = \mathbf{\pm 0.10}$ mm, because the parts rarely all err the same way. To hold the assembly to $\pm 0.10$ mm, worst case needs each part at $0.10/4 = \pm 0.025$ mm, while root sum of squares allows $0.10/\sqrt 4 = \pm 0.05$ mm, twice as wide and much cheaper. In **capability-based** allocation the tighter shares go to the more capable processes.

## Seeing worked example 3
<!-- bite: fe3ed951-c148-428a-b9a5-56c326935961 -->

![Worked example 3: four parts of plus or minus 0.05 mm placed end to end. The worst-case stack is plus or minus 0.20 mm; the root-sum-square estimate is plus or minus 0.10 mm.](images/sqc-09-stack.svg)

## Worked example 4: the Taguchi loss function
<!-- bite: d9e841a1-3bb2-4cd1-8971-c8845724a5e3 -->

**Formula.** $L(y) = k(y - T)^2$; average loss $= k\left[\sigma^2 + (\mu - T)^2\right]$.

**What we know:** a part at the specification limit, 0.5 mm from target, costs ₦800 to scrap. **What we want:** $k$, the loss at 0.2 mm off target, and the average loss for a process with $\sigma = 0.15$ mm and mean 0.1 mm off target.

**Put in the values:** $k = 800/0.5^2 = \mathbf{3200}$ ₦/mm². At 0.2 mm: $3200 \times 0.04 = \mathbf{₦128}$, though the part is "in spec". Average: $3200(0.0225 + 0.01) = \mathbf{₦104}$ per part; centring the process would cut it to ₦72. Any deviation from target costs money, so meeting the specification is not excellence: minimise variation about the target. Designing products to be insensitive to noise is **robust design**.

## Seeing worked example 4
<!-- bite: 20f54599-1476-4164-b1ba-d98eaf5fbbd9 -->

![Worked example 4: the Taguchi loss, a parabola rising from zero at the target to 800 naira at 0.5 mm off, passing 128 naira at 0.2 mm. A dashed goalpost line shows the traditional view: no loss inside the limits, full loss outside.](images/sqc-09-taguchi.svg)

## The Six Sigma organisation, and lean
<!-- bite: 8bce48aa-1275-4219-a3de-de557bcb4721 -->

Six Sigma is run as a structure, usually drawn as a pyramid:

1. **Executive leadership and champions:** choose projects and remove obstacles.
2. **Master black belts:** full-time experts who coach and train.
3. **Black belts:** full-time project leaders.
4. **Green belts:** part-time project members with their own jobs.
5. **Yellow belts and team members**, with the **process owner** and a **finance** representative who confirms the savings.

**Lean** removes waste and shortens lead time (speed); Six Sigma removes variation (accuracy). **Lean Six Sigma** combines them, with SPC as the control backbone. Lean itself is taught in [[emerging-concepts-and-technologies/02-lean-manufacturing|Lean Manufacturing]].

## Your turn: DPMO
<!-- bite: 70ac90b3-0580-4b50-8e0b-f575b8560717 -->

1,500 units, 3 opportunities each, show 45 defects. Find the DPMO and the sigma level.

<details><summary>Check</summary>

$\text{DPO} = 45/4500 = 0.01$, so $\text{DPMO} = \mathbf{10{,}000}$. $z(0.99) = 2.33$, so about **3.8 sigma**.

</details>

## Common pitfalls
<!-- bite: 21196577-77be-4978-bbc1-d20a03c74371 -->

1. **Forgetting the opportunities.** DPMO divides by units × opportunities, not by units.
2. **Averaging yields instead of multiplying.** RTY is a product.
3. **Leaving out the 1.5 shift.** Six Sigma's 3.4 DPMO assumes it.
4. **Using worst-case stacking when parts vary independently.** It is safe but wastefully tight.
5. **Treating "in specification" as zero loss.** The Taguchi loss grows from the target.

## Check your understanding
<!-- bite: df37a9e8-c260-4682-89e3-beaed02ab4fa -->

Try each one before you open the answer.

1. <!-- q: exact id="d2ac5ff3-429d-4e61-ba15-cde742342f20" answer="0.670" sigfigs="3" -->
   Four steps have yields 0.98, 0.95, 0.90 and 0.80. What is the rolled throughput yield?

   <details><summary>Answer</summary>

   $0.98 \times 0.95 \times 0.90 \times 0.80 = 0.670$.

   </details>

2. <!-- q: exact id="4d75f5ce-8b51-4ba0-af8f-42368d6c1bdb" answer="7813" sigfigs="3" -->
   25 defects are found in 800 units with 4 opportunities each. What is the DPMO?

   <details><summary>Answer</summary>

   $25/3200 \times 10^6 = 7813$.

   </details>

3. <!-- q: mcq id="421d0eeb-bfc7-44a8-a9d8-cb836e80821a" -->
   Which DMAIC phase uses gauge R&R?

   - [ ] Define
   - [x] Measure
   - [ ] Improve
   - [ ] Control

   <details><summary>Answer</summary>

   Measure checks the measurement system before collecting data.

   </details>

4. <!-- q: mcq id="9e1ed3e5-e777-4eae-b46d-da8e0213fe35" -->
   Why is DFSS called upstream variation reduction?

   - [ ] It is used only in the oil industry
   - [x] It removes variation at the design stage, before production
   - [ ] It inspects incoming material
   - [ ] It follows DMAIC

   <details><summary>Answer</summary>

   It designs variation out at the source.

   </details>

5. <!-- q: open id="a2bc4eb3-026e-49b7-b3be-b1804e516bbd" -->
   Explain why meeting the specification is not, by Taguchi's argument, excellence.

   <details><summary>Answer</summary>

   The Taguchi loss $L = k(y - T)^2$ is zero only at the target and grows with any deviation, even inside the limits, as performance, fit and life worsen. So a process that is merely in specification still loses money; excellence means minimising variance about the target.

   </details>

## Before moving on
<!-- bite: 92d67d55-2814-4a72-b945-302c4d36120c -->

You can compute DPMO, sigma level and RTY, describe DMAIC and DFSS, stack tolerances, use the Taguchi loss, and describe the Six Sigma organisation. **Next:** practise with the [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]. [[statistical-quality-control/12-multivariate-process-monitoring|Lesson 12]], on multivariate monitoring, is not written yet.

## Related
<!-- bite: 25fb939e-83fc-4a47-944e-d4421a7b947f -->

- [[emerging-concepts-and-technologies/02-lean-manufacturing|Lean Manufacturing]]: the lean half of Lean Six Sigma.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: ca703be7-8b38-4274-bd4e-cb0dd8580cbb -->

**Level:** Intermediate. **Covers:** the 3.4 DPMO target, DPU, DPO, DPMO and sigma level, rolled throughput yield, CTQs, DMAIC and DFSS, tolerance stack-up, the Taguchi loss function, the Six Sigma organisation and Lean Six Sigma. **Sources:** the SSG 432 lecture notes on Six Sigma, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 and 2023/24 papers.
