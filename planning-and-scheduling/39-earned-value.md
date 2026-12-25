---
id: 649e5286-1a21-4cac-88af-5af664bd061e
---

# Earned Value

**Earned value measures the work done in money — what that work was budgeted to cost — so you can tell separately whether a project is on time and whether it is on budget.**

## Before you start
<!-- bite: 5daac9a2-c8fd-498f-aae1-7437f87f218b -->

You should have read [[planning-and-scheduling/36-the-master-schedule|36 — The Master Schedule]], and the baseline ideas in [[planning-and-scheduling/37-ms-project|37 — MS Project]] and [[planning-and-scheduling/38-the-pmt-tool|38 — The PMT Tool]] (planned value comes from the saved baseline).

After this lesson you will be able to:

1. define planned value, earned value and actual cost;
2. compute the schedule and cost variances and say what their signs mean;
3. compute and read the schedule and cost performance indices.

## What earned value is
<!-- bite: fa5cc423-88f7-4ce9-8859-389a38c103f8 -->

"We've spent ₦54,000" — is the fence on track? Why can't spending alone answer that?

On day 6 of the fence the owner asks, "How are we doing?" The builder says, "We've spent N54,000." Is that good? You can't tell. Spending exactly what was planned could mean the work is on track, or that you've done half the work for the full money. Spending alone mixes up two questions: are we on time, and are we on budget?

Earned value separates them. The trick is to measure the work done in the same unit as the money: **what that work was budgeted to cost**. Earned value analysis (EVA) is a standard technique, and the measures below are the standard ones.

## Think of it like this
<!-- bite: 76464509-8344-4f7a-8298-048c4d961a49 -->

Think of a market trader weighing goods. Money spent is one number; goods received are another, and comparing spend with goods — valued at the prices you *expected* to pay — tells you separately whether you are getting the goods on time and whether you are paying too much for them. A trader who spent exactly the planned amount may have received half the goods, or all the goods at double price; the spend alone cannot say which.

Earned value does that weighing for a project: planned value is what should be in the bag by now, earned value is what is actually in the bag valued at budget prices, and actual cost is what you handed over the counter.

**Where the analogy stops working.** Goods in a bag are countable; percent-complete on a half-built fence is judgement. Earned value is only as honest as the measurement of work done — a builder who claims $80\%$ of a wall that is $50\%$ built corrupts every index below about it.

## Terms used in earned value
<!-- bite: 979f7b63-8b50-48a8-b36b-966d8e5d4226 -->

1. **Planned value (PV)**: This is the budgeted cost of work scheduled to be done by now, read from the baseline.
2. **Earned value (EV)**: This is the budgeted cost of work actually done by now — work achieved valued at budget prices, not at what it cost.
3. **Actual cost (AC)**: This is what has actually been spent by now.
4. **Schedule variance (SV) / cost variance (CV)**: These are $EV - PV$ and $EV - AC$. Both start with EV; negative is bad in both.
5. **SPI / CPI**: These are $EV/PV$ and $EV/AC$. Below $1$ is bad, above $1$ is good, exactly $1$ is on plan.

## Worked example 1: the fence at day 6, measured three ways
<!-- bite: b9fce856-4f00-40db-bcbb-1a0595d2e9bd -->

**Formula.** $SV = EV - PV$, $CV = EV - AC$, $SPI = EV/PV$, $CPI = EV/AC$ — computed in the sections below from the fence's three measures.

**Knowns:** fence budgeted at ₦120,000 over $12$ days; at day $6$, PV $= ₦60{,}000$, EV $= ₦48{,}000$, AC $= ₦54{,}000$ — in the next section.

**Want:** both variances and both indices, read together $=$ ?

## The three measures
<!-- bite: 89cc0eac-af13-4137-bbe8-a746c6447677 -->

1. **Planned value (PV)**: This is the budgeted cost of the work **scheduled** to be done by now. It is what you planned to have done, in money.
2. **Earned value (EV)**: This is the budgeted cost of the work **actually done** by now. It is what you really achieved, valued at the budget's prices.
3. **Actual cost (AC)**: This is what you have **actually spent** by now.

For the fence, budgeted at N120,000 over 12 days: by day 6 the plan said N60,000 of work should be done (**PV = 60,000**). The work actually finished was budgeted at N48,000 (**EV = 48,000**). The builder has spent N54,000 (**AC = 54,000**).

## The two variances
<!-- bite: b8747192-1463-4d6d-8ddb-2498f423318d -->

**Schedule variance is earned value minus planned value: how much work, in money, you are ahead of or behind the plan.**

**Cost variance is earned value minus actual cost: how much more or less the work done cost than its budget.**

$$SV = EV - PV, \qquad CV = EV - AC$$

For the fence: SV = 48,000 − 60,000 = **−12,000**, and CV = 48,000 − 54,000 = **−6,000**.

Remember this one: both start with EV, and **negative is bad**. Negative SV means behind schedule; negative CV means over budget. The fence is both.

## Seeing the three measures at day 6
<!-- bite: 4784b7d4-5be9-4f32-a34c-44f3371b8f61 -->

![Earned value bars for the fence at day 6: planned value 60 thousand naira, earned value 48 thousand, actual cost 54 thousand](images/ps-earned-value.svg)

The picture is the whole diagnosis before any arithmetic: the earned bar sits below both the planned bar (behind schedule) and the actual-cost bar (over budget). The variances below are just those two bar gaps, in money.

## The two indices
<!-- bite: 6428e008-6d44-4485-b036-96969aa10a5d -->

Variances are in naira, so a N12,000 shortfall means different things on a N120,000 fence and a N12 billion refinery. The indices turn them into ratios.

**The schedule performance index is earned value divided by planned value; the cost performance index is earned value divided by actual cost.**

$$SPI = \frac{EV}{PV}, \qquad CPI = \frac{EV}{AC}$$

For the fence: SPI = 48,000 / 60,000 = **0.80**, and CPI = 48,000 / 54,000 = **0.89**.

Read them as "kobo of value per naira": the fence is getting 80% of the planned progress, and 89 kobo of work for every naira spent. **Below 1 is bad; above 1 is good; exactly 1 is on plan.**

## Reading all four together
<!-- bite: d4325d2b-c495-4950-a041-c64dff7f4a25 -->

1. **SV < 0, SPI < 1**: behind schedule.
2. **SV > 0, SPI > 1**: ahead of schedule.
3. **CV < 0, CPI < 1**: over budget.
4. **CV > 0, CPI > 1**: under budget.

The two questions are independent. A project can be ahead of schedule and over budget (paying overtime to race ahead), or behind and under budget (a crew is missing, so less is being spent and less done).

For the fence, both are below 1. The builder should find out why: the late wood from [[planning-and-scheduling/11-types-of-dependency|lesson 11]]'s external dependency, perhaps. That's the Monitoring and Controlling loop from [[planning-and-scheduling/04-pmbok-1|lesson 04]], closed: measure, compare with the plan, correct.

## Worked example 2: ahead of schedule, over budget
<!-- bite: 5ae154a5-3ced-41d0-9976-9b9b3e16fbce -->

**Formula.** $SV = EV - PV$, $CV = EV - AC$, $SPI = EV/PV$, $CPI = EV/AC$.

**Knowns:** at a checkpoint (thousands of naira), PV $= 50$, EV $= 60$, AC $= 75$.

**Want:** both variances and indices, read together $=$ ?

| Measure | Working | Value | Reading |
|---|---|---|---|
| SV | $60 - 50$ | $\mathbf{+10}$ | Ahead of schedule |
| CV | $60 - 75$ | $\mathbf{-15}$ | Over budget |
| SPI | $60/50$ | $\mathbf{1.2}$ | $120\%$ of planned progress |
| CPI | $60/75$ | $\mathbf{0.8}$ | $80$ kobo of work per naira spent |

Meaning: the crew is racing — overtime is very likely — so more work is earned than planned, but each unit of it costs more than budget. Schedule and cost answer different questions, and here they disagree.

## Worked example 3: ahead on both counts
<!-- bite: b3efce34-c918-4c5e-a0ac-d4fbecd79fe6 -->

**Formula.** The same four formulas, on the pleasant case.

**Knowns:** PV $= 100$, EV $= 110$, AC $= 100$ (thousands of naira).

**Want:** both variances and indices $=$ ?

| Measure | Working | Value | Reading |
|---|---|---|---|
| SV | $110 - 100$ | $\mathbf{+10}$ | Ahead of schedule |
| CV | $110 - 100$ | $\mathbf{+10}$ | Under budget |
| SPI | $110/100$ | $\mathbf{1.1}$ | Ahead |
| CPI | $110/100$ | $\mathbf{1.1}$ | Efficient |

All four say good — more work earned than planned, at less than its budgeted cost. Earned value rarely flatters twice at once; when it does, the planner's job flips from correcting to asking what can be carried forward.

## Common pitfalls
<!-- bite: e31137a6-ada7-4c05-964c-c83be2fc5694 -->

1. **Using AC − EV.** Both variances are EV minus something, so negative always means bad.
2. **Comparing PV with AC.** That mixes schedule and cost, which is exactly the confusion earned value exists to avoid.
3. **Reading an index of 1.1 as bad.** Above 1 is good.
4. **Judging by spend against plan (AC against PV).** That is the exact confusion earned value separates: AC belongs with EV for cost, PV belongs with EV for schedule.
5. **Treating a negative SV as a money loss.** SV is work-valued-at-budget, not cash: an SV of $-12{,}000$ kobo-scale means $₦12{,}000$ of planned work is missing, not that $₦12{,}000$ vanished.
6. **Trusting percent-complete.** EV inherits whatever staging the measurer claims; indices computed on generous completion claims report health that the site does not have.

## Limits: earned value measures the baseline you saved
<!-- bite: 86adb76a-7659-4ead-b9b8-8561b5b1779f -->

- **It needs a credible baseline and honest progress.** PV comes from the saved plan ([[planning-and-scheduling/37-ms-project|lesson 37]]–[[planning-and-scheduling/38-the-pmt-tool|lesson 38]]); EV comes from measuring work done. A padded baseline or generous percent-complete turns both indices into fiction with decimals.
- **Indices describe the past, not the forecast.** CPI and SPI here say where the project *has* been; using them to predict the final cost is a further step this lesson does not take.
- **Money is the unit, so scale matters.** A $₦12{,}000$ shortfall on the fence and on a refinery are different emergencies — which is precisely why the indices exist alongside the variances.

## Check your understanding
<!-- bite: 21e6c2bb-8221-4c74-973b-f070ad71f72a -->

Try each one before you open the answer.

1. <!-- q: exact id="3d7f0a92" answer="10" accept="+10|10k|N10k" -->
   A project has PV = N80k, EV = N90k and AC = N100k. What is the schedule variance, in thousands of naira?

   <details><summary>Answer</summary>

   +10: SV = 90 − 80. Positive, so it is ahead of schedule.

   </details>

2. <!-- q: exact id="b84e2c15" answer="-10" accept="−10|-10k" -->
   A project has PV = N80k, EV = N90k and AC = N100k. What is the cost variance, in thousands of naira?

   <details><summary>Answer</summary>

   −10: CV = 90 − 100. Negative, so it is over budget.

   </details>

3. <!-- q: exact id="6a1c9e58" answer="0.9" -->
   A project has PV = N80k, EV = N90k and AC = N100k. What is its CPI?

   <details><summary>Answer</summary>

   0.9: 90 / 100. It gets 90 kobo of work for each naira spent.

   </details>

4. <!-- q: mcq id="e5f20d73" -->
   A project's SPI is 1.2 and its CPI is 0.85. What is happening?

   - [ ] Behind schedule and under budget
   - [x] Ahead of schedule but over budget
   - [ ] On schedule and on budget
   - [ ] Behind schedule and over budget

   <details><summary>Answer</summary>

   SPI above 1 means ahead; CPI below 1 means over budget, as when overtime is paid to race ahead.

   </details>

5. <!-- q: open id="0c4d8b61" -->
   Why can't you tell whether a project is on budget just by comparing what has been spent with what was planned to be spent by now?

   <details><summary>Answer</summary>

   Because the amount of work done may differ from the plan. Spending matching the plan could mean on-track work, or less work done at a higher cost. Earned value values the work actually done at budget prices, so comparing it with actual cost shows the cost position, and comparing it with planned value shows the schedule position, separately.

   </details>

## Check your understanding: worked problems
<!-- bite: a6db4163-7ccc-4143-b6cc-03f46e8c41c6 -->

Work each one out on paper first, then type your answer. Give variances in thousands of naira.

1. <!-- q: exact id="ea1e50f3" answer="-36" accept="−36" -->
   A project has PV = N120k, EV = N84k and AC = N98k. What is the schedule variance, in thousands of naira?

   <details><summary>Answer</summary>

   **−36**: $SV = 84 - 120 = -36$. The project is behind schedule.

   </details>

2. <!-- q: exact id="08ac2949" answer="0.8571" sigfigs="3" -->
   For the same project (PV = N120k, EV = N84k, AC = N98k), what is the cost performance index?

   <details><summary>Answer</summary>

   **0.857**: $CPI = 84/98 \approx 0.857$ — about $86$ kobo of work earned per naira spent, so over budget as well as behind.

   </details>

## Before moving on
<!-- bite: b0391cdf-ffb0-4a2b-aa9c-a7534f2fc92a -->

You can compute and read PV, EV, AC, SV, CV, SPI and CPI, and say what each sign means. The measuring loop from the master schedule ([[planning-and-scheduling/36-the-master-schedule|lesson 36]]) and the tool baselines ([[planning-and-scheduling/37-ms-project|lesson 37]]–[[planning-and-scheduling/38-the-pmt-tool|lesson 38]]) is now closed. Past-paper practice is in the [[planning-and-scheduling/ssg-513-question-bank|SSG 513 question bank]]. **Next:** [[planning-and-scheduling/40-leadership-and-project-management|40 — Leadership and Project Management]], which turns from measuring the work to leading the people doing it.

## Related
<!-- bite: 54c9d685-9b04-4744-bb8a-7497d988e0d1 -->

- Previous: [[planning-and-scheduling/38-the-pmt-tool|38 — The PMT Tool]] — the baselines and tracking this lesson measures in money.
- [[planning-and-scheduling/index|Planning and scheduling map]]
- [[engineering-economics/index|Engineering Economics]]: cost estimation and budgeting.

## About this lesson
<!-- bite: eeaa4236-0f74-4b2c-af54-b465f6a167f1 -->

**Level:** Intermediate. **Covers:** PV, EV and AC, schedule and cost variance, SPI and CPI, and how to read them together, through the fence at day 6 and two fresh sign-pattern cases.

**Where it sits:** in part 8 (other planning tools).

**Source:** the author's own SSG 513 study notes, section 8. The slides only name earned value analysis, so the measures are standard project-management material; the fence figures are added for this lesson. Brought to standard on 2026-12-13: an everyday picture, a terms list, a measures bar chart beside the variance and index formulas, two further asserted examples, pitfalls extended from three to six, a limits section, a worked-problems set, and the missing **Next:** hand-off to [[planning-and-scheduling/40-leadership-and-project-management|lesson 40]] restored now that [[planning-and-scheduling/37-ms-project|lesson 37]]–[[planning-and-scheduling/38-the-pmt-tool|lesson 38]] are written. Existing quiz ids are unchanged.
