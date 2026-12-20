---
id: 6e087b0c-3eb3-4fd0-88bc-a732837ce1f8
kind: reference
---

# SSG 432 Question Bank

The SSG 432 (Statistical Quality Control) 2021/22 and 2023/24 papers, and a practice set, in one place. Each question points to the lesson that teaches it. Calculation answers sit in a hidden "Check" block; essay answers list the points a full answer makes.

**How to use this:** attempt each question closed-book, on paper, as if in the exam. Then open the Check block, and if you're off, go to the linked lesson.

**Paper format:** 2 hours. Answer Question 1 and any two others. In 2021/22, Question 1 carries 30 marks and the rest 20 each.

---

## 2021/22 paper

### Question 1: definitions and control-chart theory (30 marks)

- **(a)** Briefly define: (i) quality control (QC); (ii) statistical quality control (SQC); (iii) process control (PC); (iv) statistical process control (SPC); (v) total quality control (TQC). → [[statistical-quality-control/01-what-statistical-quality-control-is|01 — What Statistical Quality Control Is]]

  <details><summary>Check</summary>

  QC: activities that make products meet specified standards (inspection, testing, correction). SQC: statistical methods (sampling, control charts, acceptance sampling) to monitor and control quality. PC: monitoring and adjusting a process to keep its output within desired limits. SPC: control charts and statistics on process data to detect special causes and keep the process stable. TQC (Feigenbaum): quality as every function's responsibility, not only inspection's.

  </details>

- **(b)** List and exhaustively explain the types of variation there are in a process. → [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]]

  <details><summary>Check</summary>

  Common (chance) causes: many small inherent sources, always present; the process is stable and predictable; reducing them needs a system change. Special (assignable) causes: identifiable events (worn tool, bad material, untrained operator, machine fault) that make the process unstable; find and remove them. Also within-piece, piece-to-piece and time-to-time variation.

  </details>

- **(c)** What is a control chart? **(d)** With the aid of a diagram, briefly describe the components of a control chart. → [[statistical-quality-control/03-statistical-process-control|03 — Statistical Process Control]]

  <details><summary>Check</summary>

  A time-ordered plot of a sample statistic with a centre line and control limits (usually ±3σ), used to tell common from special causes. Draw: sample number or time across, the statistic up, the centre line, UCL and LCL, optional ±2σ warning limits, and the points joined in order.

  </details>

- **(e)** An R chart was used to monitor a process. All the sample points fell within the control limits of the chart. Is it necessary and sufficient to say that the process is random? Justify your answer with suitable diagrams. → [[statistical-quality-control/03a-patterns-and-run-tests|03a — Patterns and Run Tests]]

  <details><summary>Check</summary>

  Necessary but not sufficient. Draw charts with all points inside the limits but showing a run, a trend, cycles or hugging: each signals special causes. Run rules or run tests are needed, and the $\bar x$ chart must also be in control.

  </details>

- **(f)** Discuss control charts for variables and control charts for attributes. → [[statistical-quality-control/03-statistical-process-control|03]]

  <details><summary>Check</summary>

  Variables ($\bar x$, R, s, I-MR): measurements, more information per sample, smaller samples. Attributes (p, np for defectives; c, u for defects): counts, cheaper, cover many characteristics, need larger samples.

  </details>

### Question 2: control-chart calculations (20 marks)

- **(a)** A quality control analyst took five samples, each of four observations, of the time for a mixture to solidify (minutes). From previous experience, the standard deviation of the process is 0.02 minutes. Use a suitable control chart to determine whether the process is in control. → [[statistical-quality-control/04-control-charts-1|04 — Control Charts 1: Variables]]

  | Observation | Sample 1 | Sample 2 | Sample 3 | Sample 4 | Sample 5 |
  |---|---|---|---|---|---|
  | 1 | 12.11 | 12.15 | 12.09 | 12.12 | 12.09 |
  | 2 | 12.10 | 12.12 | 12.09 | 12.10 | 12.14 |
  | 3 | 12.11 | 12.10 | 12.11 | 12.08 | 12.13 |
  | 4 | 12.08 | 12.11 | 12.15 | 12.10 | 12.12 |

  <details><summary>Check</summary>

  Known-σ $\bar x$ chart. Means 12.10, 12.12, 12.11, 12.10, 12.12; grand mean 12.11. $\sigma_{\bar x} = 0.02/2 = 0.01$. UCL = **12.14**, LCL = **12.08**. All means inside: in control.

  </details>

- **(b)** When is it advisable to use a p chart and a c chart? → [[statistical-quality-control/05-control-charts-2|05 — Control Charts 2: Attributes]]

  <details><summary>Check</summary>

  p chart: fraction of units defective (pass/fail), sample sizes may vary. c chart: number of defects per unit of constant size.

  </details>

- **(c)** An inspector counted the defective monthly billing statements of a telephone company in each of 20 samples of 100 statements. Construct a three-sigma control chart and state your finding. Defectives, samples 1 to 20: 4, 10, 12, 3, 9, 11, 10, 22, 13, 10, 8, 12, 9, 10, 21, 10, 8, 12, 10, 16. → [[statistical-quality-control/05-control-charts-2|05]]

  <details><summary>Check</summary>

  $\bar p = 220/2000 = 0.11$; $\sigma_p = \sqrt{0.11 \times 0.89/100} = 0.0313$. UCL = **0.204**, LCL = **0.016**. Samples 8 (0.22) and 15 (0.21) are above: **out of control**. Investigate, remove known causes and recompute.

  </details>

### Question 3: patterns and run tests (20 marks)

- **(a)** What are patterns? **(b)** List the different patterns that may be present in a process control chart. **(c)** For combined control charts, all sample points fell within the control limits. Can it be concluded that the process is random? → [[statistical-quality-control/03a-patterns-and-run-tests|03a]]

  <details><summary>Check</summary>

  Patterns are non-random arrangements of points. Types: trend, cycles, runs, sudden shift, hugging or stratification, mixtures, freaks and erratic fluctuation. In-limits is not proof of randomness: patterns inside the limits still show special causes.

  </details>

- **(d)** Twenty sample means are given below; assume the median is 11.0. Use the median and up-and-down run tests with $z = 2$ to decide whether assignable causes are present. Means 1 to 20: 10.0, 10.4, 10.2, 11.5, 10.8, 11.6, 11.1, 11.2, 10.6, 10.9, 10.7, 11.3, 10.8, 11.8, 11.2, 11.6, 11.2, 10.6, 10.7, 10.6. → [[statistical-quality-control/03a-patterns-and-run-tests|03a]]

  <details><summary>Check</summary>

  Median test: B B B A B A A A B B B A B A A A A B B B, so $r = 9$; $E = 11$, $\sigma = 2.18$, $z = -0.92$: random. Up-and-down: U D U D U D U D U D U D U D U D D U D, so $r = 18$; $E = 13$, $\sigma = 1.80$, $z = 2.78 > 2$: **too many runs, oscillation: assignable causes present.**

  </details>

### Question 4: capability, sampling, Six Sigma (20 marks)

- **(a)** What is process capability? **(b)** A quality control manager can use any one of three machines for a job, with standard deviations A 0.13 mm, B 0.08 mm and C 0.16 mm. Determine which machines are capable if the specification is 10.00 to 10.80 mm. → [[statistical-quality-control/06-process-capability|06 — Process Capability]]

  <details><summary>Check</summary>

  Capability: the ability of a stable process to stay within its specification; natural tolerance 6σ. Width 0.80: A $C_p = 0.80/0.78 = 1.03$ (barely capable); B $0.80/0.48 = 1.67$ (capable, best); C $0.80/0.96 = 0.83$ (**not capable**).

  </details>

- **(c)** Define acceptance sampling. **(d)** Briefly explain the term Six Sigma. → [[statistical-quality-control/07-acceptance-sampling|07]], [[statistical-quality-control/09-six-sigma|09]]

  <details><summary>Check</summary>

  Acceptance sampling: accept or reject a whole lot from a random sample (plans, OC curve, AQL, LTPD, risks). Six Sigma: a data-driven method (Motorola) to cut variation so the limits are 6σ from target, about 3.4 DPMO with the 1.5σ shift; DMAIC for existing processes, DMADV for new designs; champions and belts.

  </details>

---

## 2023/24 paper

The paper's data tables are not reproduced here; each question gives the summary figures from them.

### Question 1 (compulsory)

- **(a)** Short notes on critical-to-quality characteristics, the process flow diagram, and quality improvement. → [[statistical-quality-control/09-six-sigma|09]], [[statistical-quality-control/08-process-improvement|08]]
- **(b)** Luggage-handling times at a university guest house were sampled for 28 days, five a day. The table gives $\bar{\bar x} = 5.363$ and $\bar R = 3.729$ ($d_2 = 2.326$, $d_3 = 0.864$). Construct the $\bar x$ and R charts and comment. → [[statistical-quality-control/04-control-charts-1|04]]

  <details><summary>Check</summary>

  $A_2 = 3/(2.326\sqrt 5) = 0.577$. $\bar x$: CL 5.363, UCL **7.51**, LCL **3.21**. R: $D_4 = 2.114$, UCL **7.88**; $D_3 < 0$, so LCL 0. All 28 points in the table are inside: in control (the highest mean, about 7.34, is close to the UCL).

  </details>

- **(c)** Biscuit carton weights: $N = 27$, mean 26.30, standard deviation 10.85, LSL 20.5 and USL 32.5. Find Cp and Cpk and comment. → [[statistical-quality-control/06-process-capability|06]]

  <details><summary>Check</summary>

  $C_p = 12/(6 \times 10.85) = \mathbf{0.18}$; $C_{pk} = 5.8/32.55 = \mathbf{0.18}$. Far from capable: the spread is about five times the tolerance.

  </details>

### Question 2

DMAIC with tools for each phase; DMAIC against DFSS; the ISO 9001 clauses; Deming's 14 points. → [[statistical-quality-control/09-six-sigma|09]], [[statistical-quality-control/08a-quality-management-systems|08a]]

### Question 3

The Shewhart cycle; the moving range; the Six Sigma organisation; common and special causes. **(e)** A rice distributor's accounts receivable over 30 days give $\bar x = 21.68$ and $\overline{MR} = 7.603$. Construct the I and MR charts by the moving range method. → [[statistical-quality-control/04-control-charts-1|04]]

<details><summary>Check</summary>

$\hat\sigma = 7.603/1.128 = 6.74$. I chart: UCL **41.90**, LCL **1.46**. MR chart: UCL $3.267 \times 7.603 = $ **24.84**, LCL 0. No point in the table is outside: in control.

</details>

### Question 4

The seven QC tools; the three quality-management processes. **(c)** A process holds 1,500 units of work in progress and completes 100 a day: find the processing time. → [[statistical-quality-control/08-process-improvement|08]]

<details><summary>Check</summary>

By Little's law, $1500/100 = $ **15 days**.

</details>

### Question 5

Quality costs; Deming's seven deadly diseases; the dimensions of quality. **(c)** Four steps have yields 0.98, 0.95, 0.90 and 0.80: find the rolled throughput yield. → [[statistical-quality-control/09-six-sigma|09]], [[statistical-quality-control/08a-quality-management-systems|08a]]

<details><summary>Check</summary>

$0.98 \times 0.95 \times 0.90 \times 0.80 = $ **0.670** (67.0%).

</details>

---

## Practice set

Fresh numbers in the style of the course's practice questions.

1. A process has $\mu = 40$ and $\sigma = 0.6$; samples are of 9. Find the $\bar x$ chart limits. → [[statistical-quality-control/04-control-charts-1|04]]
   <details><summary>Check</summary>

   $40 \pm 3(0.6/3)$: **39.4 to 40.6**.

   </details>
2. Defects on six assemblies: 3, 5, 2, 6, 4, 4. Find the c chart limits. → [[statistical-quality-control/05-control-charts-2|05]]
   <details><summary>Check</summary>

   $\bar c = 4$; UCL $4 + 3 \times 2 = $ **10**, LCL 0.

   </details>
3. 3,000 units with 2 opportunities each show 90 defects. Find the DPMO and sigma level. → [[statistical-quality-control/09-six-sigma|09]]
   <details><summary>Check</summary>

   DPMO **15,000**; $z(0.985) + 1.5 = $ about **3.67**.

   </details>
4. LSL 30, USL 36, mean 34, $\sigma = 0.8$. Find Cp and Cpk. → [[statistical-quality-control/06-process-capability|06]]
   <details><summary>Check</summary>

   $C_p = 6/4.8 = $ **1.25**; $C_{pk} = 2/2.4 = $ **0.83**: re-centre.

   </details>
5. Three steps have yields 0.95, 0.90 and 0.97. Find the RTY. → [[statistical-quality-control/09-six-sigma|09]]
   <details><summary>Check</summary>

   **0.829**.

   </details>
6. Quality costs (₦ million): prevention 1, appraisal 4, internal failure 6, external failure 9. Find the total and the share from poor quality. → [[statistical-quality-control/08-process-improvement|08]]
   <details><summary>Check</summary>

   Total **₦20 million**; failures $15/20 = $ **75%**.

   </details>
7. A lot of 500 is sampled with $n = 40$, $c = 1$; the sample has 2 defectives. Accept or reject? → [[statistical-quality-control/07-acceptance-sampling|07]]
   <details><summary>Check</summary>

   $2 > 1$: **reject**.

   </details>
8. A process holds 630 jobs and completes 45 a day. Find the lead time. → [[statistical-quality-control/08-process-improvement|08]]
   <details><summary>Check</summary>

   **14 days**.

   </details>
9. 450 minutes are available each day and demand is 150 units. Find the takt time. → [[emerging-concepts-and-technologies/02-lean-manufacturing|Lean Manufacturing]]
   <details><summary>Check</summary>

   **3 minutes** per unit.

   </details>
10. Customers arrive at 20 an hour and are served at 25 an hour (M/M/1). Find the utilisation, the average number in the system, and the average time in the system and in the queue. → [[statistical-quality-control/08-process-improvement|08]]
    <details><summary>Check</summary>

    $\rho = 0.8$; $L = \rho/(1-\rho) = $ **4**; $W = 1/(\mu - \lambda) = $ **12 min**; $W_q = \rho/(\mu-\lambda) = $ **9.6 min**. Waits grow sharply as $\rho \to 1$.

    </details>

## Related

- [[statistical-quality-control/index|Statistical Quality Control]]
- [[old-unilag-systems-engineering/400l/ssg-432-statistical-quality-control|SSG 432 course page]]

## About this bank

The 2021/22 paper is transcribed in full. The 2023/24 questions are summarised from the paper, with the summary statistics of its data tables. The practice set uses fresh numbers in the style of the course's 110-question practice booklet.
