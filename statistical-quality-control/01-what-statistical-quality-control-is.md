---
id: 9c2153ab-5a81-4502-a48b-8770b0dc8e4e
---

# What Statistical Quality Control Is

**Statistical quality control (SQC) is the set of statistical methods engineers use to decide, from samples rather than by checking every part, whether a process is running normally and whether its output meets the customer's needs.**

## Before you start
<!-- bite: 899529bb-8f4f-492d-aca9-7713fc9e02ac -->

You should have read [[statistical-quality-control/00-introduction|the introduction]]. It helps to know what a mean and a standard deviation are, from [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

After this lesson you will be able to:

1. give the three meanings of quality and Garvin's eight dimensions;
2. define SQC, its two branches, and its objectives and advantages;
3. tell specification limits from control limits, and explain why a process can be in control but not capable;
4. outline the history of quality control from Shewhart to Six Sigma.

## What quality means
<!-- bite: 5e58b90c-0631-47ab-bb6f-4979e22444ba -->

No two parts from a machine are exactly alike. So when is a part good enough? That depends on what quality means, and it has several definitions:

1. **Conformance to specifications** (Philip Crosby): the product meets its design.
2. **Fitness for use** (Joseph Juran): the product does what the user needs.
3. Later, customer-centred definitions: satisfying, then delighting, the customer.

## Think of it like this
<!-- bite: 6a8a5e77-6a6b-4bdf-b2c3-7fbd7fcccab6 -->

Think of a woman frying puff-puff at a roadside stall. No two balls come out exactly the same size, and she does not weigh every one. She glances at a few from each batch: if they are all about the usual size she carries on; if several come out flat, she checks the oil or the batter. That glance at a few, and the decision it leads to, is statistical quality control.

Where it stops matching: her judgement is by eye. SQC replaces the glance with measured samples and calculated limits, so two people looking at the same data reach the same decision.

## Three meanings of quality
<!-- bite: 4a2f7d90-2ec5-4114-b5ad-49a57a4a2224 -->

Quality also has three **meanings** in a firm:

1. **Quality of design:** the features designed in. A luxury car and an economy car differ in design quality.
2. **Quality of conformance:** how well production matches the design. This is what SQC controls.
3. **Quality of performance:** how well the product works in use: reliability and service.

## Garvin's eight dimensions of quality
<!-- bite: 0944f57f-9110-4ce5-b4e4-c48de27dc2b3 -->

| Dimension | Question it asks |
|---|---|
| Performance | does it do the job? |
| Reliability | how often does it fail? |
| Durability | how long does it last? |
| Serviceability | how easy is it to repair? |
| Aesthetics | how does it look, feel and sound? |
| Features | what does it do beyond the basics? |
| Perceived quality | what is the brand's reputation? |
| Conformance to standards | does it meet its design? |

A product can score high on some and low on others: a cheap phone can be reliable but have few features.

## What SQC is
<!-- bite: c2194c53-f4a0-4287-98d4-1d0e95e62754 -->

**Statistical quality control** is the set of statistical and engineering methods used to measure, monitor, control and improve quality. It has two branches:

1. **Process control:** watching the process while it runs, with **control charts** ([[statistical-quality-control/03-statistical-process-control|lesson 03]] to [[statistical-quality-control/06-control-charts-2|lesson 06]]).
2. **Product control:** deciding whether to accept a finished or incoming lot from a sample, by **acceptance sampling** ([[statistical-quality-control/08-acceptance-sampling|lesson 08]]).

Related terms: **quality control (QC)** is any activity that makes products meet standards; **statistical process control (SPC)** is the control-chart part of SQC; **total quality control (TQC)**, from Armand Feigenbaum, makes quality every department's job, not only inspection's.

## Objectives and advantages of SQC
<!-- bite: be4f4985-0c31-4243-8eb6-9714d3b83090 -->

Its **objectives** are to keep the process stable and predictable, detect special causes early, reduce scrap and rework, meet specifications at least cost, and give facts for decisions on specifications, production and inspection.

Its **advantages**:

1. it costs less than inspecting 100% of the output;
2. it detects faults early, before many bad parts are made;
3. it reduces waste and improves quality;
4. it builds quality consciousness in the workforce;
5. its decisions rest on data, not opinion;
6. it works where testing destroys the item (a fuse, a crash test);
7. it builds customer goodwill;
8. it settles arguments between operators and engineers with evidence;
9. it shows whether the process can meet its specification at all.

## Specification limits and control limits
<!-- bite: b9af92f6-ba75-41de-8d14-fbadcb1911bc -->

1. **Specification limits** (the **lower** and **upper specification limits**, LSL and USL) are set by the designer or customer. They say what is acceptable: they are the **voice of the customer**.
2. **Control limits** (LCL and UCL) are calculated from process data, usually the mean of the plotted statistic plus or minus three of its standard deviations. They say what the process normally does: they are the **voice of the process**.
3. The **target** is the ideal value, normally midway between the specification limits.

The two are not compared directly. Control limits are for **sample statistics** such as a mean of five parts; specification limits are for **individual parts**. A process can be **in control** (all points inside the control limits) and still **not capable**, if its natural spread is wider than the specification. [[statistical-quality-control/07-process-capability|Lesson 07]] measures that.

## Seeing the two kinds of limit
<!-- bite: 688943ac-ca8c-45ff-8b30-7150e6733f01 -->

![A control chart of sample means of a diameter. The centre line is at the 100 mm target; the control limits, from the process, sit at 97.5 and 102.5 mm; the specification limits, from the customer, sit further out at 95.5 and 104.5 mm.](images/sqc-01-limits.svg)

## A short history
<!-- bite: a7cbaef4-f1a5-4ef0-945c-1100ddf1343b -->

1. **1924:** Walter Shewhart, at Bell Telephone Laboratories, invents the control chart.
2. **1920s and 1930s:** Harold Dodge and Harry Romig develop acceptance sampling.
3. **1940s:** the Second World War spreads sampling standards through military purchasing.
4. **From 1950:** W. Edwards Deming and Joseph Juran teach statistical methods and quality management to Japanese industry, which goes on to lead the world in quality.
5. **1980s:** total quality management (TQM) and, from 1987, the ISO 9000 standards and the Baldrige award.
6. **1987:** Motorola launches Six Sigma; later it merges with lean into Lean Six Sigma.

## Seeing the history
<!-- bite: 2eb628cb-31d6-4487-b197-c26949218a61 -->

![A timeline: Shewhart's control chart in 1924, Dodge and Romig's sampling around 1930, wartime standards in the 1940s, Deming and Juran in Japan from 1950, TQM and ISO 9000 in the 1980s, and Motorola's Six Sigma in 1987. The emphasis moved from inspecting the product to controlling, then improving, the process.](images/sqc-01-history.svg)

## Common pitfalls
<!-- bite: 94ce3f26-6a6a-4c71-9c86-1f39b498ceb5 -->

1. **Treating control limits as specification limits.** One comes from the process, the other from the customer.
2. **Saying "in control" means "good".** It means stable and predictable; a stable process can still make defects.
3. **Plotting single parts against limits made for sample means.** Limits for means are narrower by a factor of $\sqrt{n}$.
4. **Thinking SQC means more inspection.** Its aim is less inspection, by controlling the process.

## Check your understanding
<!-- bite: ef57aab5-d78e-4853-8fe0-d2e610aa7ccf -->

Try each one before you open the answer.

1. <!-- q: mcq id="d84ff6f2-d387-4301-9eb3-1d541b1d8189" -->
   Who sets the specification limits?

   - [x] The designer or customer
   - [ ] The process, from its own data
   - [ ] The machine operator
   - [ ] The control chart software

   <details><summary>Answer</summary>

   Specification limits are the voice of the customer.

   </details>

2. <!-- q: mcq id="d7eed513-2164-4db5-8740-e65d031bafcf" -->
   Which branch of SQC decides whether to accept a delivered lot?

   - [ ] Process control
   - [x] Product control (acceptance sampling)
   - [ ] Quality of design
   - [ ] Total quality control

   <details><summary>Answer</summary>

   Product control, by acceptance sampling.

   </details>

3. <!-- q: mcq id="73b0e71a-a57c-419a-800e-b76f1a532c23" -->
   A phone rarely fails but is costly to repair. Which two of Garvin's dimensions does this describe?

   - [x] High reliability, low serviceability
   - [ ] High durability, low features
   - [ ] High performance, low aesthetics
   - [ ] High conformance, low perceived quality

   <details><summary>Answer</summary>

   Rare failure is reliability; ease of repair is serviceability.

   </details>

4. <!-- q: open id="d62190b3-ce37-412a-a42b-fa10fcd5cc32" -->
   Explain how a process can be in statistical control yet produce parts outside the specification.

   <details><summary>Answer</summary>

   Control means only common-cause variation is present, so the process is stable. If that natural spread (about six standard deviations) is wider than the specification, or the process is centred away from the target, a steady fraction of parts will still fall outside the specification limits. The process is in control but not capable.

   </details>

5. <!-- q: open id="dd3a27db-272c-40bc-b68e-3136cd8191ad" -->
   Name five advantages of SQC.

   <details><summary>Answer</summary>

   Any five: cheaper than 100% inspection; early detection of faults; less scrap and rework; quality consciousness; decisions based on facts; suits destructive testing; customer goodwill; settles operator–engineer disputes; shows whether the process can meet its specification.

   </details>

## Before moving on
<!-- bite: 8669787c-6371-459f-83f4-e6b2edab5ca9 -->

You can define quality and SQC, tell specification limits from control limits, and outline the history of the field. **Next:** [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]].

## Related
<!-- bite: f88e51e6-062d-408c-864a-d6396ef50bc6 -->

- [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]: past exam definitions and short notes.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: 5dbc7c3d-c1e1-491c-8b5b-3860c01cb315 -->

**Level:** Intermediate. **Covers:** meanings and dimensions of quality, SQC and its branches, objectives and advantages, specification against control limits, and the history of quality control. **Sources:** the SSG 432 (Statistical Quality Control) lecture notes and Unit 1 introduction, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 and 2023/24 papers.
