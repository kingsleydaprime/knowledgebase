---
id: e58f3a66-74ba-45f2-95d8-04e729ff2bd6
---

# Process Improvement

**Process improvement is the set of tools for finding the cause of a quality problem and removing it: Ishikawa's seven QC tools, the cost of quality, the PDCA cycle, mistake-proofing and 5S.**

## Before you start
<!-- bite: 71a6bc67-64ae-484a-986f-c70dd9011e99 -->

You should have read [[statistical-quality-control/03-statistical-process-control|03 — Statistical Process Control]] and [[statistical-quality-control/07-process-capability|07 — Process Capability]].

After this lesson you will be able to:

1. name the seven QC tools and say when to use each;
2. build and read a Pareto chart and a cause-and-effect diagram;
3. classify quality costs and show why prevention lowers the total;
4. explain the PDCA cycle, poka-yoke and 5S, and use Little's law.

## What process improvement uses
<!-- bite: 4b24720f-e36a-41de-bd87-3bc4cc75f853 -->

Control charts tell you that something is wrong; they do not tell you what. How do you find the cause? Start with Kaoru Ishikawa's **seven basic tools**, which solve most quality problems:

1. **Check sheet:** a form for collecting data where it happens, such as tallies of defect types.
2. **Histogram:** the shape and spread of a set of measurements. It ignores time order.
3. **Pareto chart:** causes ranked by frequency, with a cumulative line. Usually a "vital few" causes give most of the problem (the 80/20 rule), so fix those first.
## Think of it like this
<!-- bite: e74981eb-d386-42e7-bd15-ae98b3d226d5 -->

Think of a doctor with a patient who has a fever. The thermometer, like a control chart, says something is wrong but not what. The doctor asks questions, orders tests and rules causes out one by one until the real one is found, then treats it and checks that the fever has gone. The QC tools are the questions and tests; the PDCA cycle below is the treat-and-check loop.

Where it stops matching: a doctor treats one patient, but a process fix changes the system, so every part made afterwards benefits.

## More QC tools: causes, relations and flow
<!-- bite: 03987941-5cdc-4f66-88c8-d138c3b4e11b -->

4. **Cause-and-effect diagram** (fishbone or Ishikawa diagram): the problem at the head, possible causes on the bones, grouped as the **6 Ms**: man, machine, material, method, measurement and mother nature (environment). Ask "why?" repeatedly (the **5 whys**) to reach root causes.
5. **Scatter diagram:** whether two variables move together. Correlation is not causation.
6. **Control chart:** whether the process is stable over time.
7. **Flowchart or stratification:** a map of the process steps, or data split by source (machine, shift, supplier) to see where problems come from.

A **run chart** is a time plot with no limits; a **process flow diagram** shows steps, decisions and flows, and helps spot where defects can arise and which steps add no value.

## Worked example 1: a Pareto analysis
<!-- bite: f5b294c2-4e4a-42e5-ba1c-030c884af440 -->

**Formula.** Sort causes by count; cumulative % = running total ÷ grand total × 100.

**What we know:** a check sheet on a labelling line records 100 defects: misaligned labels 48, scratches 30, dents 12, wrong colour 6, missing parts 4. **What we want:** the cumulative percentages, and which causes to attack first.

**Put in the values:** cumulative counts 48, 78, 90, 96, 100, so **48%, 78%, 90%, 96%, 100%**. Two of the five causes, misaligned labels and scratches, give **78%** of the defects. Attack those first; the fishbone below starts on the largest.

## Seeing worked example 1
<!-- bite: 92ffc3e8-a6cb-4d50-94d2-eaa89edf7ee0 -->

![Worked example 1: a Pareto chart of 100 defects, with bars for misaligned labels (48), scratches (30), dents (12), wrong colour (6) and missing parts (4), and a cumulative line rising through 48, 78, 90, 96 and 100 percent.](images/sqc-08-pareto.svg)

## Seeing a cause-and-effect diagram
<!-- bite: 57afb48b-62a0-46b1-87f5-96227cda2c8b -->

![A fishbone diagram for the effect "misaligned labels". Its six bones are man (an untrained operator), machine (a worn guide roller), material (curled label stock), method (no set-up check), measurement (a gauge not calibrated) and mother nature (a humid store).](images/sqc-08-fishbone.svg)

## The cost of quality
<!-- bite: 2ad9f8ab-9a7f-49b8-beea-7b2055631e5e -->

| Category | Kind | Examples |
|---|---|---|
| Prevention | cost of conformance | training, quality planning, process design, supplier evaluation, preventive maintenance |
| Appraisal | cost of conformance | incoming, in-process and final inspection, audits, test equipment, calibration |
| Internal failure | cost of non-conformance | scrap, rework, re-inspection, downtime, downgrading |
| External failure | cost of non-conformance | warranty, returns, complaints, legal claims, penalties, lost customers |

Spending a little more on **prevention** removes much more **failure** cost, so the **total cost of quality falls**: Juran's "gold in the mine". An inspection-heavy strategy fails for the opposite reason: appraisal finds defects after they are made, costs money, and does not change the process.

## Worked example 2: investing in prevention
<!-- bite: 90a263e1-02a7-4079-a70c-f04a6c591969 -->

**Formula.** Total cost of quality = prevention + appraisal + internal failure + external failure.

**What we know:** a plant spends (₦ million a year) prevention 3, appraisal 5, internal failure 9, external failure 13. A ₦2 million training programme is expected to cut both failure costs by 40%. **What we want:** the share of poor quality now, and the total after.

**Put in the values:** total now $= 3 + 5 + 9 + 13 = \mathbf{30}$; failures are $22/30 = \mathbf{73.3\%}$. After: failures $22 \times 0.6 = 13.2$, so total $= 5 + 5 + 13.2 = \mathbf{23.2}$. Spending ₦2 million saves ₦6.8 million a year.

## Seeing worked example 2
<!-- bite: 88ad7836-255d-419f-9e7e-0659dcfbca47 -->

![Worked example 2: two stacked bars of cost of quality. Before: prevention 3, appraisal 5, internal failure 9, external failure 13, total 30 million naira. After 2 million more on prevention: 5, 5, 5.4 and 7.8, total 23.2 million.](images/sqc-08-coq.svg)

## The PDCA cycle
<!-- bite: 4f432d64-e3a0-4bc3-a121-3a3803fc9879 -->

The **Shewhart cycle**, popularised by Deming (and so also called the Deming cycle), is the basic loop of improvement:

1. **Plan:** find the problem, its causes, and a change to try.
2. **Do:** try the change on a small scale.
3. **Check** (or Study): measure the results against the plan.
4. **Act:** if it worked, standardise it; if not, learn and go round again.

Six Sigma's DMAIC ([[statistical-quality-control/11-six-sigma|lesson 11]]) is a more rigorous, statistical version: Define, Measure and Analyse match Plan; Improve matches Do and Check; Control matches Act.

## Seeing the PDCA cycle
<!-- bite: 6077ae16-5cd3-49b4-91e4-a122a61002e5 -->

![The PDCA cycle as a wheel of four quarters, turning clockwise: Plan (find the problem, plan a change), Do (try it small), Check (measure the result), Act (standardise, or repeat).](images/sqc-08-pdca.svg)

## Poka-yoke and 5S
<!-- bite: abfab8aa-feb5-4326-92d0-866f40694206 -->

**Poka-yoke** (Shigeo Shingo) means **mistake-proofing**: designing the process so that an error is impossible or is caught at once. Examples: a USB plug that fits only one way, a car that will not start unless in Park, a fixture pin that rejects a reversed part, a kit tray with one hole per part. Benefits: fewer defects, better safety and instant feedback.

**5S** organises the workplace: **Sort** (seiri), **Set in order** (seiton), **Shine** (seiso), **Standardise** (seiketsu), **Sustain** (shitsuke). Benefits: less searching, better safety and morale, and abnormalities become visible.

## Little's law
<!-- bite: 26615a56-6035-41da-ad46-e3f96e3a9a07 -->

For any stable process, the average amount of work in it (WIP), the throughput and the average time each item spends inside are linked: $\text{WIP} = \text{throughput} \times \text{lead time}$. So lead time = WIP ÷ throughput. Cutting work in progress, with the same throughput, cuts lead time in proportion; this is one reason lean ([[statistical-quality-control/11-six-sigma|lesson 11]]) attacks inventory.

## Worked example 3: claims processing time
<!-- bite: 86283297-882f-4d93-ae11-c1e3d48e97a3 -->

**Formula.** Lead time = WIP ÷ throughput.

**What we know:** an insurer has 900 claims in progress and completes 75 a day. **What we want:** the average processing time.

**Put in the values:** $900/75 = \mathbf{12}$ days. Halving the backlog to 450 at the same rate would halve the time to 6 days.

## Your turn: Little's law
<!-- bite: aae14e19-62d4-4a41-b7be-17e1fdb6c03b -->

A workshop holds 240 jobs and finishes 40 a day. How long does a job spend in the workshop on average?

<details><summary>Check</summary>

$240/40 = \mathbf{6}$ days.

</details>

## Common pitfalls
<!-- bite: 5766127b-428a-41d0-a7cd-33b8dc7eae65 -->

1. **Fixing the most annoying cause instead of the biggest.** Let the Pareto chart decide.
2. **Listing symptoms as causes on the fishbone.** Keep asking why until you reach something you can change.
3. **Cutting prevention to save money.** Failure costs rise by more.
4. **Skipping Check in PDCA.** Without measuring, a change is a guess.

## Check your understanding
<!-- bite: 224734e2-54a9-4be9-b150-ec8f71a55c68 -->

Try each one before you open the answer.

1. <!-- q: mcq id="af7ca3fe-271a-4cba-bcd3-ae4aae18edb1" -->
   Which tool ranks causes by frequency to find the vital few?

   - [ ] Histogram
   - [x] Pareto chart
   - [ ] Scatter diagram
   - [ ] Check sheet

   <details><summary>Answer</summary>

   The Pareto chart.

   </details>

2. <!-- q: mcq id="f7f523d9-d416-42ef-b4ec-3c7b4f8e808a" -->
   Calibrating test equipment is which kind of quality cost?

   - [ ] Prevention
   - [x] Appraisal
   - [ ] Internal failure
   - [ ] External failure

   <details><summary>Answer</summary>

   It supports inspection, so it is appraisal.

   </details>

3. <!-- q: exact id="4efe004b-07c2-491a-a4bb-2112a0002000" answer="15" -->
   A process holds 1,500 units of work in progress and completes 100 a day. What is the average processing time, in days?

   <details><summary>Answer</summary>

   $1500/100 = 15$ days.

   </details>

4. <!-- q: mcq id="53558a50-7f08-4cc2-9090-84c269bf888a" -->
   A car will not start unless the gear lever is in Park. This is an example of:

   - [ ] 5S
   - [ ] Kaizen
   - [x] Poka-yoke
   - [ ] A check sheet

   <details><summary>Answer</summary>

   Mistake-proofing: the error cannot happen.

   </details>

5. <!-- q: open id="3c911488-573d-44b0-b683-2b77ac56bc32" -->
   Explain the Shewhart (PDCA) cycle.

   <details><summary>Answer</summary>

   Plan: identify the problem and its causes and plan a change. Do: try the change on a small scale. Check: measure the results against the plan. Act: standardise the change if it worked, or learn and repeat the cycle. It is the basic loop of continuous improvement.

   </details>

## Before moving on
<!-- bite: f48f46cc-69d1-4b61-abc8-de800bcb9d43 -->

You can use the seven QC tools, the cost of quality, PDCA, poka-yoke, 5S and Little's law. **Next:** [[statistical-quality-control/10-quality-management-systems|10 — Quality Management Systems]].

## Related
<!-- bite: 2feacc6e-4202-4783-a9f8-bf9839c09dff -->

- [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]: the exam's QC-tools, cost-of-quality and Little's law questions.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: 3edcb53d-023e-4c70-a7bc-7d91286943df -->

**Level:** Intermediate. **Covers:** the seven QC tools, Pareto and cause-and-effect analysis, the cost of quality, the PDCA cycle, poka-yoke, 5S and Little's law. **Sources:** the SSG 432 lecture notes on quality management, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2023/24 paper.
