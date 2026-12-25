---
id: 3ed60e48-f582-4e37-aeab-6c3503fb4c23
---

# Introduction to Statistical Quality Control

**Statistical quality control is using measurements and statistics to keep a process making good products, and to catch it the moment it starts to drift.**

## Before you start
<!-- bite: 34626c59-9ee1-4ab7-b909-431104633817 -->

The mathematics it leans on lives in another subject: [[mathematics/05-probability-statistics/index|probability and statistics]], especially describing data, distributions, and reasoning from samples. [[statistical-quality-control/02-modelling-process-quality|Lesson 02]] revises the distributions it needs, so a light refresh is enough.

By the end of this lesson you can:

1. say what statistical quality control is and give an everyday factory example;
2. describe the route through the subject in order;
3. say which other-subject mathematics to refresh before [[statistical-quality-control/01-what-statistical-quality-control-is|lesson 01]].

## What statistical quality control is
<!-- bite: 6e633d17-1329-4bb1-96b7-c84d9586ef42 -->

Quality in manufacturing is not a slogan; it is variation that stays within limits customers can accept. No process makes identical items every time. Statistical quality control uses measurements and statistics to describe that variation, watch a process while it runs, signal when it changes, judge whether it can meet its specification, decide whether a batch should be accepted, and remove the causes of unwanted variation.

The subject exists because inspecting finished products one by one is too slow, too costly, or impossible when testing destroys the product. Watching the process with statistics catches drift earlier and cheaper, and it turns arguments about quality into evidence.

## Think of it like this
<!-- bite: 872dc5dd-622c-4635-aa38-71a5797e4b53 -->

Think of a machine filling bottles. Checking only the last bottle tells you almost nothing about the next hundred. Instead, someone measures bottles regularly, writes the measurements in order, and watches the pattern. If the fill level slowly creeps upward, you adjust the machine before bottles start to spill or fall short. The measurements are a watch kept on the process, not just a judgement on single bottles.

**Where the analogy stops working.** Real factories make many products at once, measurements cost time and money, and some checks destroy the item measured. A chart that looks calm can still hide a problem that only certain kinds of defect would reveal. That is why the subject separates measured quantities from counts of defects, and watching a process from accepting or rejecting a finished batch.

## What you'll learn in this subject
<!-- bite: 37fbb3f2-ead0-48e4-8f20-857c688ed1c7 -->

1. **What SQC is:** quality, and specification against control limits.
2. **Modelling process quality:** causes of variation; normal, binomial, Poisson.
3. **Statistical process control**, then **3a, patterns and run tests**.
4. **Variables charts:** $\bar x$ and R, known $\sigma$, I-MR.
5. **Attributes charts:** p, np, c, u.
6. **Process capability:** Cp, Cpk, Cpm.
7. **Acceptance sampling:** OC curves, risks, AOQ.
8. **Process improvement**, then **8a, quality management systems**.
9. **Six Sigma:** DPMO, RTY, DMAIC, DFSS, Taguchi.

[[statistical-quality-control/12-multivariate-process-monitoring|Lesson 12]] is not written yet; past papers are in the [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]].

By the end of the subject you will describe a process's output, watch it with charts, judge capability against a specification, use sampling plans for batches, and improve a process by removing causes of variation.

Read in order; the route moves from describing process quality to watching a process, judging capability, sampling batches, and improving it.

## Check your understanding
<!-- bite: 01d1d803-20dd-450d-93f1-abd147171a75 -->

Try each one before you open the answer.

1. <!-- q: mcq id="06e07bb1" -->
   What is statistical quality control mainly trying to do?

   - [x] Use measurements to watch a process and catch drift early
   - [ ] Inspect every finished product instead of the process
   - [ ] Make every item in a process perfectly identical
   - [ ] Sell defective batches before anyone notices

   <details><summary>Answer</summary>

   Watch the process with measurements and statistics, so drift is caught while it can still be corrected. No process makes identical items; the goal is variation kept within acceptable limits.

   </details>

2. <!-- q: open id="fc48716b" -->
   In your own words, why watch a process over time instead of only judging finished products?

   <details><summary>Answer</summary>

   Model answer: a pattern of measurements can show drift before products fall outside what customers accept, which is earlier and cheaper than sorting finished items. Inspecting everything can also be too slow, too costly, or impossible when a test destroys the item.

   </details>

3. <!-- q: gap id="277726b0" answers="capability" -->
   Whether a stable process can meet its specification is called process ___.

   <details><summary>Answer</summary>

   Capability, measured by Cp and Cpk in [[statistical-quality-control/07-process-capability|lesson 07]].

   </details>

## Before moving on
<!-- bite: 5eb0694a-feec-4d88-94a6-2a502801c381 -->

Done when you can summarise this subject in your own words: what statistical quality control is, why watching a process beats only judging products, and the order from modelling quality to improvement.

**Next:** [[statistical-quality-control/01-what-statistical-quality-control-is|01 — What Statistical Quality Control Is]] — what quality means and how statistics controls it.

## Related
<!-- bite: d1deabe9-d1b7-4261-ac5d-301e46595cec -->

- [[statistical-quality-control/index|Statistical Quality Control]] — the subject index and route.
- [[statistical-quality-control/01-what-statistical-quality-control-is|01 — What Statistical Quality Control Is]] — where the route starts.

## About this lesson
<!-- bite: c47fc8f5-8b46-4512-a46d-a8f5451332ac -->

- **Level:** Beginner. It covers what statistical quality control is and the route through the subject.
- **Sources:** the [[statistical-quality-control/index|subject index]] and the SSG 432 course materials. Read this first.
