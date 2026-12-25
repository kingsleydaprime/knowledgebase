---
id: 3c7f7ce4-42f8-45d2-88e0-8e80406ffdf6
---

# Statistical Process Control

**Statistical process control (SPC) is watching a running process with control charts, which flag the moment its output stops looking like the work of common causes alone.**

## Before you start
<!-- bite: 085b3096-9295-4d5b-be1a-b3b04d4ab91e -->

You should have read [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]], especially the normal model and $\Phi$.

After this lesson you will be able to:

1. describe a control chart, its parts and the SPC loop, and tell variables charts from attributes charts;
2. write the Shewhart model and explain the choice of three-sigma limits;
3. calculate the false-alarm rate $\alpha$, the in-control average run length, and the chance $\beta$ of missing a shift;
4. explain rational subgroups, Phase I and Phase II, and when to revise limits.

## What a control chart is
<!-- bite: 7fff063f-4460-4174-825e-cbe13d2c2d9d -->

[[statistical-quality-control/02-modelling-process-quality|Lesson 02]] split variation into common and special causes. How do you tell, sample by sample, which one you are seeing? With a control chart: a test of the hypothesis "the process is still running as it should", repeated every time a sample is taken. A **control chart** is a time-ordered plot of a sample statistic (a mean, a range, a fraction defective) with:

1. a **centre line (CL)** at the statistic's in-control mean;
2. an **upper control limit (UCL)** and a **lower control limit (LCL)**;
3. sometimes **warning limits** at two standard deviations.

A point outside the limits, or a non-random pattern inside them ([[statistical-quality-control/04-patterns-and-run-tests|lesson 04]]), signals a special cause. The chart is the detector in the **SPC loop**: process → measure the output → plot → signal → find the root cause → correct → check that the fix worked.

## Think of it like this
<!-- bite: 135a1de0-f57a-454d-8841-a96e192e8f15 -->

Think of a smoke alarm in a kitchen. Cooking always makes a little smoke, and a good alarm ignores it; a fire makes far more, and the alarm must sound. Set it too sensitive and it shrieks every time you fry plantain, until someone pulls the battery out. Set it too dull and it misses the fire. A control chart's limits are that sensitivity setting.

Where it stops matching: a smoke alarm watches all the time, but a control chart looks at a sample now and then, so a change can slip by between samples.

## Variables and attributes charts
<!-- bite: a2712a16-0310-4f50-a28d-1394fcaa6403 -->

Charts come in two families. **Variables charts** ($\bar x$, R, s, individuals) use measurements and give more information per sample. **Attributes charts** (p, np, c, u) use counts or pass/fail data, which are cheaper and cover many characteristics at once.

## The Shewhart model
<!-- bite: 15b24012-b7fc-4675-b8a0-80d6727fa154 -->

If $w$ is the plotted statistic, with in-control mean $\mu_w$ and standard deviation $\sigma_w$:

$$\text{UCL} = \mu_w + L\sigma_w, \qquad \text{CL} = \mu_w, \qquad \text{LCL} = \mu_w - L\sigma_w$$

with $L = 3$ in almost all charts. Every chart in [[statistical-quality-control/05-control-charts-1|lesson 05]] and [[statistical-quality-control/06-control-charts-2|lesson 06]] is this model with a particular $w$: for the mean of $n$ parts, $\sigma_w = \sigma/\sqrt{n}$, the **standard error**.

## Seeing the Shewhart chart
<!-- bite: 4a131154-970c-4b63-a8d6-a4679bccad1f -->

![A Shewhart chart in units of standard error from the centre line. The control limits are at plus and minus 3; zones A, B and C lie between 3 and 2, 2 and 1, and 1 and 0. Eleven points wander inside the limits; sample 8, at plus 3.4, is above the upper limit.](images/sqc-03-shewhart.svg)

## False alarms and the average run length
<!-- bite: a9d234a9-5d60-497e-a75c-8f548cde66bd -->

Even when nothing has changed, a point can fall outside the limits by chance. That is a **Type I error**, a **false alarm**, with probability

$$\alpha = 2\Phi(-L)$$

The **average run length (ARL)** is the average number of samples until a signal. In control, $\text{ARL}_0 = 1/\alpha$: the average time between false alarms. A good chart has a **long** $\text{ARL}_0$ and a **short** $\text{ARL}_1$ once the process has shifted.

## Worked example 1: why three sigma?
<!-- bite: e7ced3bc-fe6d-4ec5-87ec-afc9b0e19557 -->

**Formula.** $\alpha = 2\Phi(-L)$; $\text{ARL}_0 = 1/\alpha$.

**What we know:** $L = 3$. **What we want:** the false-alarm rate and in-control ARL.

**Put in the values:** $\alpha = 2\Phi(-3) = 2 \times 0.00135 = \mathbf{0.0027}$. $\text{ARL}_0 = 1/0.0027 = \mathbf{370}$ samples between false alarms: at one sample an hour, about one false alarm every 15 days.

## Worked example 2: two-sigma limits
<!-- bite: c940e829-1e8d-4dbe-b21e-5441e08728c5 -->

**Formula.** $\alpha = 2\Phi(-L)$; $\text{ARL}_0 = 1/\alpha$.

**What we know:** $L = 2$. **What we want:** the false-alarm rate and in-control ARL.

**Put in the values:** $\alpha = 2\Phi(-2) = \mathbf{0.0455}$, so $\text{ARL}_0 = 1/0.0455 = \mathbf{22}$. A false alarm about once a day at one sample an hour: operators would soon ignore the chart. That is why three sigma is the standard, and two-sigma lines, if drawn, are only **warning limits**.

## Seeing worked examples 1 and 2
<!-- bite: b3de7fd6-f9e4-4ecd-99be-1d1624ae38f4 -->

![The normal curve of the plotted statistic. Beyond plus or minus 3 standard errors lies 0.27 percent (ARL 370); beyond plus or minus 2 lies 4.55 percent (ARL 22).](images/sqc-03-alpha.svg)

## Missing a shift: beta
<!-- bite: 1c828a35-99ad-4ccd-86b4-945424f6efb7 -->

If the process mean shifts by $k$ process standard deviations, the sample mean shifts by $k\sqrt{n}$ standard errors. The chance the next point is still inside the limits, a **Type II error**, is

$$\beta = \Phi(L - k\sqrt{n}) - \Phi(-L - k\sqrt{n})$$

The chance of a signal on each sample is $1 - \beta$, and $\text{ARL}_1 = 1/(1 - \beta)$.

Note the names: in quality control the Type I error is often called the **producer's risk** (a good process is stopped) and the Type II error the **consumer's risk** (bad output gets through).

## Worked example 3: a one-sigma shift, samples of four
<!-- bite: ed9d4e5c-bfc2-4f1d-a915-24144baefe45 -->

**Formula.** $\beta = \Phi(3 - k\sqrt{n}) - \Phi(-3 - k\sqrt{n})$; $\text{ARL}_1 = 1/(1-\beta)$.

**What we know:** the mean shifts by $k = 1$ process standard deviation; samples of $n = 4$. **What we want:** $\beta$ and $\text{ARL}_1$.

**Put in the values:** $k\sqrt{n} = 2$. $\beta = \Phi(1) - \Phi(-5) = 0.8413 - 0.0000 = \mathbf{0.8413}$. $\text{ARL}_1 = 1/0.1587 = \mathbf{6.3}$ samples on average to detect the shift.

## Worked example 4: the same shift, samples of nine
<!-- bite: f3658bb0-2177-4c43-ac0e-3a4c711cf362 -->

**Formula.** As in worked example 3.

**What we know:** $k = 1$, now $n = 9$. **What we want:** $\beta$ and $\text{ARL}_1$.

**Put in the values:** $k\sqrt{n} = 3$. $\beta = \Phi(0) - \Phi(-6) = \mathbf{0.5}$, so $\text{ARL}_1 = \mathbf{2}$. Bigger samples catch shifts faster, at more cost per sample. Shewhart charts are slow for shifts under about 1.5$\sigma$; **CUSUM** and **EWMA** charts, which accumulate past samples, catch those faster.

## Seeing worked examples 3 and 4
<!-- bite: 05d47a15-315f-4d72-9d57-9e0fa0295e26 -->

![The chance of a signal on one sample against the size of the shift, for samples of 4 and 9. At a 1 sigma shift it is 0.159 (ARL 6.3) for n = 4 and 0.5 (ARL 2) for n = 9; both curves approach 1 for shifts above 2.5 sigma.](images/sqc-03-power.svg)

## Rational subgroups, Phase I and Phase II
<!-- bite: ef03e55c-3fff-4731-936e-de3c57cba7d0 -->

1. **Rational subgroups:** take each sample so that the variation **within** it is only common-cause variation, such as five consecutive parts. Then a special cause shows up **between** samples.
2. **Phase I:** use 20 to 25 past samples to set **trial limits**; investigate points outside them; remove those with a known cause; recalculate.
3. **Phase II:** monitor the running process against the settled limits.

Revise control limits only:

1. after removing out-of-control points that have known causes (Phase I);
2. after a deliberate change to the process (a new machine or method);
3. when trial limits are replaced by limits from enough data.

Never widen limits just to stop signals.

## Your turn: a two-sigma shift
<!-- bite: 8cd0a32d-8b53-4a8a-baba-6dc11beb2d7c -->

The mean shifts by $k = 2$ standard deviations and samples are of $n = 4$. With three-sigma limits, what are $\beta$ and $\text{ARL}_1$?

<details><summary>Check</summary>

$k\sqrt{n} = 4$, so $\beta = \Phi(-1) - \Phi(-7) = \mathbf{0.1587}$ and $\text{ARL}_1 = 1/0.8413 = \mathbf{1.19}$: almost always caught on the next sample.

</details>

## Common pitfalls
<!-- bite: 4f647cd7-5ca7-41f1-a7af-41a6ac5486d6 -->

1. **Reading $\text{ARL}_0 = 370$ as "one bad part in 370".** It counts samples between false alarms.
2. **Forgetting $\sqrt{n}$.** A shift of $k$ process standard deviations moves the mean of $n$ parts by $k\sqrt{n}$ standard errors.
3. **Tightening limits to "catch more".** It catches shifts faster but multiplies false alarms.
4. **Mixing samples from different machines in one subgroup.** That hides special causes inside the subgroup.

## Check your understanding
<!-- bite: 52706c99-b7a7-440b-ab1d-a57f3c5913e0 -->

Try each one before you open the answer.

1. <!-- q: exact id="583db483-ab68-44da-9866-587e4b94c651" answer="81" -->
   What is the in-control ARL of a chart with limits at 2.5 standard errors? Round to a whole number.

   <details><summary>Answer</summary>

   $\alpha = 2\Phi(-2.5) = 0.0124$, so $\text{ARL}_0 = 1/0.0124 = 81$.

   </details>

2. <!-- q: mcq id="135e47a2-dcf1-479d-b043-6858f28480ef" -->
   A control chart signals although nothing in the process has changed. Which error is this?

   - [x] A Type I error (false alarm)
   - [ ] A Type II error
   - [ ] A specification error
   - [ ] A sampling plan error

   <details><summary>Answer</summary>

   Signalling when the process is in control is a Type I error.

   </details>

3. <!-- q: mcq id="e4ebe8e4-37d5-4037-bacf-2a45238a9dd9" -->
   What happens to $\text{ARL}_1$ for a given shift when the sample size increases?

   - [x] It falls: shifts are caught sooner
   - [ ] It rises
   - [ ] It is unchanged
   - [ ] It equals $\text{ARL}_0$

   <details><summary>Answer</summary>

   The shift is $k\sqrt{n}$ standard errors, so larger $n$ gives a larger, quicker-detected shift.

   </details>

4. <!-- q: mcq id="99bb27db-3f7e-46b0-bc6b-dd200a912668" -->
   In Phase I, a point is outside the limits and its cause (a wrong setting) has been found and fixed. What should you do?

   - [ ] Keep it and keep the limits
   - [x] Remove it and recalculate the trial limits
   - [ ] Widen the limits to include it
   - [ ] Start Phase II at once

   <details><summary>Answer</summary>

   Points with known, removed causes are dropped and the limits recalculated.

   </details>

5. <!-- q: open id="99da6898-6589-44b0-8c70-2ccec08b0157" -->
   Compare variables control charts with attributes control charts.

   <details><summary>Answer</summary>

   Variables charts ($\bar x$, R, s, I-MR) plot measured values; they need fewer samples and show the size of a change. Attributes charts (p, np, c, u) plot counts or proportions of defects or defectives; they are cheaper and cover many characteristics at once, but need larger samples and say less.

   </details>

## Before moving on
<!-- bite: aab3ba7d-019c-4016-9b55-01d417453e8a -->

You can describe a control chart and its model, compute false-alarm rates and run lengths, and explain Phase I and II. **Next:** [[statistical-quality-control/04-patterns-and-run-tests|04 — Patterns and Run Tests]].

## Related
<!-- bite: bb759405-0a15-436e-931c-269f6bb24ba0 -->

- [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]]: the normal model behind the limits.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: a5b08990-db89-4617-90fc-5199fda8403d -->

**Level:** Intermediate. **Covers:** control charts and the SPC loop, variables and attributes charts, the Shewhart model, three-sigma limits, Type I and II errors, average run length, rational subgroups, Phase I and II, and revising limits. **Sources:** the SSG 432 lecture notes on control-chart theory, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 and 2023/24 papers.
