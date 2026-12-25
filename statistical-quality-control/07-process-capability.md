---
id: b290064b-7e14-406a-9b5e-cdf78cadb630
---

# Process Capability

**Process capability is the ability of a stable process to make its output inside the specification limits, measured by indices such as Cp and Cpk.**

## Before you start
<!-- bite: 09058d32-19a7-4d2c-b711-0aed16826fdf -->

You should have read [[statistical-quality-control/05-control-charts-1|05 — Control Charts 1: Variables]] (estimating $\sigma$ from $\bar R/d_2$) and the fraction out of specification in [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]].

After this lesson you will be able to:

1. define process capability and the natural tolerance;
2. compute and interpret Cp, Cpk and Cpm, and the parts per million out of specification;
3. compare machines and find the spread a process needs;
4. tell short-term from long-term indices, and say what to do with a stable but incapable process.

## What process capability is
<!-- bite: 479c469b-cb96-4c98-bf83-5e4015f2046f -->

A control chart says whether a process is stable. Is a stable process therefore good enough? Not always: it can be steady and still too wide for its specification. A stable normal process puts almost all its output (99.73%) within $\mu \pm 3\sigma$, so $6\sigma$ is called its **natural tolerance**.

Capability only makes sense for a process in statistical control: if it is not stable, its future spread cannot be predicted. So check the control charts first, then capability.

## Think of it like this
<!-- bite: 9a0c803d-0cb9-4f4a-acc0-e216c053a501 -->

Think of parking a car in a garage. The doorway is the specification; the car's width plus your wobble on the way in is the process spread. A small car driven steadily fits easily: capable. A wide car fits only if you drive dead centre: its Cp is fine, but its Cpk depends on centring. A lorry never fits, however well you steer: Cp below 1.

Where it stops matching: a car's width is fixed, but a process's spread can be reduced with better machines and methods.

## Cp and Cpk
<!-- bite: 34536d18-3fbd-40b3-9162-03ba221d3357 -->

$C_p = \dfrac{\text{USL} - \text{LSL}}{6\sigma}$ and $C_{pk} = \dfrac{\min(\text{USL} - \mu,\ \mu - \text{LSL})}{3\sigma}$.

1. **Cp** compares the specification width with the natural tolerance. It ignores where the process is centred: it is the **potential** capability.
2. **Cpk** measures the distance from the mean to the **nearer** limit. It is the **actual** capability, and $C_{pk} \le C_p$, with equality only when the process is centred.

| Cp or Cpk | Verdict |
|---|---|
| below 1 | not capable: defects are certain |
| 1 to 1.33 | marginal |
| 1.33 or more | capable (a common customer requirement) |
| 2 | Six Sigma |

If Cp is high but Cpk is low, the spread is fine but the process is **off-centre**: re-centre it. Worked examples 1 and 2, pictured after each, show the two cases.

## Worked example 1: a centred process
<!-- bite: a04b78a5-dc22-4cb9-b12e-2bb144f4865f -->

**Formula.** $C_p = (\text{USL} - \text{LSL})/6\sigma$; $C_{pk} = \min(\text{USL} - \mu, \mu - \text{LSL})/3\sigma$.

**What we know:** shafts have LSL = 9.90 mm and USL = 10.10 mm; the process mean is 10.00 mm and $\sigma = 0.025$ mm. **What we want:** Cp, Cpk and the fraction out of specification.

**Put in the values:** $C_p = 0.20/0.15 = \mathbf{1.33}$. Both distances are 0.10, so $C_{pk} = 0.10/0.075 = \mathbf{1.33}$. Each limit is $0.10/0.025 = 4\sigma$ away, so the fraction out is $2\Phi(-4) = 0.000063$, about **63 parts per million**. Capable.

## Seeing worked example 1
<!-- bite: c29dbb36-fdeb-408a-a65b-ff4d354cfeaa -->

![Worked example 1: a normal curve centred at 10.00 mm with standard deviation 0.025 mm between specification limits 9.90 and 10.10 mm, each 4 sigma away. Cp = Cpk = 1.33, about 63 parts per million out.](images/sqc-06-centred.svg)

## Worked example 2: the same process off-centre
<!-- bite: 7d62b3a7-2684-4251-91af-719880f47cd0 -->

**Formula.** As in worked example 1.

**What we know:** the same limits and $\sigma$, but the mean has moved to 10.04 mm. **What we want:** Cp, Cpk and the parts per million out.

**Put in the values:** $C_p$ is still **1.33**. $C_{pk} = \min(0.06, 0.14)/0.075 = \mathbf{0.80}$: not capable. The upper limit is $0.06/0.025 = 2.4\sigma$ away, so $1 - \Phi(2.4) = 0.0082$ falls above it: about **8,200 ppm**, 130 times as many as before. Re-centring alone fixes it.

## Seeing worked example 2
<!-- bite: cf7013c9-5e11-4df9-a5cc-332ef5c18cd2 -->

![Worked example 2: the same curve shifted to a mean of 10.04 mm. Cp is still 1.33 but Cpk is 0.80, and about 8,200 parts per million fall above the upper limit.](images/sqc-06-offcentre.svg)

## Worked example 3: choosing a machine
<!-- bite: 21af3b60-c7a3-44f6-85c4-b2185f073a3a -->

**Formula.** $C_p = (\text{USL} - \text{LSL})/6\sigma$.

**What we know:** a part needs 50.0 ± 0.5 mm (width 1.0 mm). Machines A, B and C have $\sigma$ = 0.20, 0.15 and 0.12 mm and can all be centred. **What we want:** which machines are capable.

**Put in the values:** A: $1.0/1.2 = \mathbf{0.83}$, not capable (centred, it still puts $2\Phi(-2.5) = 1.24\%$ out). B: $1.0/0.9 = \mathbf{1.11}$, marginal. C: $1.0/0.72 = \mathbf{1.39}$, capable. Choose **C**.

## Seeing worked example 3
<!-- bite: f57c02e7-6438-4396-b626-7402dea8124e -->

![Worked example 3: three normal curves centred at 50.0 mm against limits at 49.5 and 50.5 mm. Machine A (sigma 0.20) spills past both limits, Cp 0.83; B (0.15) gives Cp 1.11; C (0.12) gives Cp 1.39.](images/sqc-06-machines.svg)

## Worked example 4: the spread a process needs
<!-- bite: f0444107-8a58-4a3f-b74b-efc9a254e400 -->

**Formula.** Rearranged: $\sigma \le (\text{USL} - \text{LSL})/(6\,C_p)$.

**What we know:** the customer requires $C_p \ge 1.33$ on the 1.0 mm tolerance of example 3. **What we want:** the largest allowed $\sigma$.

**Put in the values:** $\sigma \le 1.0/(6 \times 1.33) = \mathbf{0.125}$ mm. Machine B (0.15) must cut its spread by about a sixth to qualify; machine C (0.12) already does. If $C_p < 1$, as for machine A, no choice of mean can make $C_{pk} \ge 1$: only reducing $\sigma$ helps.

## Worked example 5: Cpm, the Taguchi index
<!-- bite: 7deb7f4b-0b7d-47ff-a283-27ecdf718a62 -->

**Formula.** $C_{pm} = \dfrac{\text{USL} - \text{LSL}}{6\sqrt{\sigma^2 + (\mu - T)^2}}$, where $T$ is the target.

**What we know:** the off-centre process of example 2: target 10.00 mm, $\mu = 10.04$, $\sigma = 0.025$. **What we want:** $C_{pm}$.

**Put in the values:** $\sqrt{0.025^2 + 0.04^2} = 0.0472$, so $C_{pm} = 0.20/0.283 = \mathbf{0.71}$. Cpm penalises being off target as well as spread, in the spirit of the Taguchi loss ([[statistical-quality-control/11-six-sigma|lesson 11]]). The off-target curve is the one pictured in worked example 2.

## Short-term and long-term capability
<!-- bite: e490e89a-4b84-455e-b93f-2409245f36d2 -->

1. **Cp and Cpk** use the **within-subgroup** $\sigma$, usually $\bar R/d_2$: short-term capability.
2. **Pp and Ppk** use the **overall** standard deviation of all the data, including shifts and drifts between subgroups: long-term performance. Pp and Ppk are usually lower.

A **stable process with poor capability** (in control, yet several percent defective) has a problem built into the system: common causes. The fixes are to reduce variation (better machines, materials or methods, found with designed experiments), re-centre the process, widen the tolerance if the design allows, and inspect 100% meanwhile.

## Your turn: Cp against Cpk
<!-- bite: 4df44367-ed28-4c1d-b099-90edba5de528 -->

LSL = 18, USL = 22, the mean is 20.5 and $\sigma = 0.5$. Find Cp and Cpk.

<details><summary>Check</summary>

$C_p = 4/3 = \mathbf{1.33}$. $C_{pk} = \min(1.5, 2.5)/1.5 = \mathbf{1.00}$: off-centre by 0.5, so marginal. Re-centre to 20.

</details>

## Common pitfalls
<!-- bite: 4279f758-101b-4063-b0ef-0b35a64a3717 -->

1. **Computing capability for an unstable process.** Get it in control first.
2. **Reporting Cp alone.** A high Cp can hide an off-centre process; always give Cpk.
3. **Using the standard deviation of sample means.** Capability uses the spread of individual parts, $\sigma$, not $\sigma/\sqrt n$.
4. **Expecting re-centring to fix $C_p < 1$.** Only reducing $\sigma$ can.

## Check your understanding
<!-- bite: 626c0cef-d18a-45f0-80fc-658b8974702a -->

Try each one before you open the answer.

1. <!-- q: exact id="9781c40f-d714-47db-a8a9-5274a7e0448f" answer="1.67" sigfigs="3" -->
   A specification is 10.00 to 10.80 mm and $\sigma = 0.08$ mm. What is Cp?

   <details><summary>Answer</summary>

   $0.80/0.48 = 1.67$.

   </details>

2. <!-- q: mcq id="a2d98179-48a2-41c0-8b8f-443467e1738b" -->
   A process has Cp = 1.5 and Cpk = 0.7. What should be done first?

   - [ ] Buy a more precise machine
   - [x] Re-centre the process mean
   - [ ] Widen the control limits
   - [ ] Nothing: Cp is above 1.33

   <details><summary>Answer</summary>

   The spread is fine; the process is off-centre.

   </details>

3. <!-- q: mcq id="88d9a418-bad7-423b-a9b0-eb475740fc92" -->
   USL = 105, LSL = 95 and $\sigma = 2$. Can any mean give Cpk = 1?

   - [ ] Yes, a mean of 100
   - [ ] Yes, a mean of 101
   - [x] No: Cp is only 0.83, and Cpk cannot exceed Cp
   - [ ] Only with 100% inspection

   <details><summary>Answer</summary>

   $C_p = 10/12 = 0.83$, so the best possible Cpk is 0.83. $\sigma$ must fall to 1.67 or less.

   </details>

4. <!-- q: mcq id="f265ceeb-0df1-4196-9e05-e68d0d9397cf" -->
   Which index uses the overall standard deviation, including drift between subgroups?

   - [ ] Cp
   - [ ] Cpk
   - [x] Ppk
   - [ ] Cpm

   <details><summary>Answer</summary>

   Pp and Ppk use the overall standard deviation.

   </details>

5. <!-- q: open id="0ae4deef-3d0d-487f-ba64-88bc28806b4b" -->
   A process is in statistical control but 6% of its output is defective. What does this tell you, and what can be done?

   <details><summary>Answer</summary>

   The defects come from common causes built into the system, not special causes. Remedies: reduce variation by changing machines, materials or methods (designed experiments help); re-centre the process; widen the tolerance if the design allows; and inspect 100% until the process is capable.

   </details>

## Before moving on
<!-- bite: 725c4aca-c640-42a1-b4b9-c75339ea1985 -->

You can compute Cp, Cpk and Cpm, convert them to parts per million, and recommend what to change. **Next:** [[statistical-quality-control/08-acceptance-sampling|08 — Acceptance Sampling]].

## Related
<!-- bite: c5bbc5fa-103d-4fa6-97aa-ea14bf3a7ffc -->

- [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]: the three-machines question and the biscuit cartons.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: a1ed79c1-dfb3-40be-8e7d-4f063b0202c8 -->

**Level:** Intermediate. **Covers:** process capability and natural tolerance, Cp, Cpk, Cpm, Pp and Ppk, parts per million out of specification, choosing a machine, and stable but incapable processes. **Sources:** the SSG 432 lecture notes on capability, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 and 2023/24 papers.
