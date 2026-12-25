---
id: 3fcf4fdb-2ef3-4728-ab43-02cc4a6907c5
---

# Resources 1: Allocation, Loading, Scheduling and Workload

**Resource allocation is assigning workers and equipment to activities, and resource loading is the total each day needs, so a network with times becomes a schedule the real crew can carry out.**

## Before you start
<!-- bite: 81dca59d-a2bb-4c3b-82bb-81743eeb3bd7 -->

You should have read [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]].

After this lesson you will be able to:

1. define resource allocation, resource loading, resource scheduling and workload;
2. draw a resource loading histogram from a schedule;
3. work out the workload of a team from days and hours.

## What changes when resources come in
<!-- bite: b7a6b4be-b44c-46ba-9e5b-3b416823ba6c -->

CPM says the fence takes 12 days — but how many workers does that plan need on day 4, and what if the builder only has three?

Everything so far assumed the workers are always there. CPM said the fence takes 12 days, but it never asked how many people are on site each day. Suppose the builder has only three workers. Is the 12-day plan even possible?

Put bluntly: **a network with times is not yet a schedule until resources are assigned.** This part is where the plan meets reality. It also carries the longest questions in the 2019/20 and 2020/21 papers.

## Think of it like this
<!-- bite: cef921e6-0412-4cf4-8a49-bf980ea5a66a -->

Think of a restaurant kitchen at Saturday lunch. The menu (the network) says which dishes exist and which must be finished before others can plate up. But the roster is a different question: how many cooks does each hour actually need, where does the rush peak, and where do cooks stand idle between orders? A menu with no roster is not yet a lunch service anyone can cook.

Resource loading is that roster counted hour by hour: every activity at its planned times, adding up the workers (or machines) on site each day. A peak the roster cannot staff makes the plan impossible, however correct its logic.

**Where the analogy stops working.** Kitchen staff are interchangeable only up to skill — a pastry cook cannot cover the grill. Resource histograms count heads of one type at a time, and [[planning-and-scheduling/28-resources-2|lesson 28]] separates the types before [[planning-and-scheduling/30-priority-rules-1|lesson 30]] to [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]] schedule them properly.

## Terms used in resources
<!-- bite: b9254c65-a452-405a-b792-6751d134cc94 -->

1. **Resource**: This is anything an activity needs besides time, such as workers, a crane, or bags of cement. This lesson counts workers; [[planning-and-scheduling/28-resources-2|lesson 28]] sorts the kinds.
2. **Resource profile**: This is the demand for a resource period by period, usually drawn as a histogram with time across and demand up. Its peak is the most that must be available.
3. **Person-hour (workload)**: This is one worker for one hour. An activity needing $w$ workers for $d$ days at $h$ hours a day takes $w \times d \times h$ person-hours.
4. **Earliest-start loading**: This is the profile when every activity sits at its earliest start — the most peaked version, and the starting point for smoothing in [[planning-and-scheduling/29-smoothing-and-levelling|lesson 29]].

## Four short notes
<!-- bite: 101bd160-1ae3-47fb-8e7d-dfdfefa7e717 -->

1. **Resource allocation**: This is assigning the required resources to each activity, in the right amount and at the right time. Two workers to dig the holes, from day 0 to day 3.
2. **Resource loading**: This is the amount of a resource the project needs, activity by activity and period by period. It changes through the project, and plotting it gives a resource profile, usually drawn as a histogram.
3. **Resource scheduling**: This is fixing the start and finish times of activities so that resource limits are respected, or so that the demand is as even as possible.
4. **Workload**: This is the total work a resource does, taken as the time worked multiplied by the hours per day. It is measured in person-hours (or person-days).

## Worked example 1: loading the fence at earliest start
<!-- bite: b16f2a45-c436-4414-bfe1-704d10d61c0e -->

**Formula.** For each day, loading $=$ sum of workers over activities running that day. Workload of an activity $= \text{workers} \times \text{days} \times \text{hours per day}$.

**Knowns:** the fence at earliest starts ([[planning-and-scheduling/14-critical-path-method-1|lesson 14]]), with worker numbers in the next section: A $3$, B $2$, C $2$, D $1$, E $2$, F $2$, G $2$, H $1$.

**Want:** the workers needed each day, the peak, and whether a 3-worker builder can run this plan $=$ ?

## The fence's resource loading
<!-- bite: f9e8dfeb-3c19-4036-8fc6-78442d03b30d -->

Give each fence activity a number of workers: A Dig holes 3, B Buy wood 2, C Buy gate 2, D Erect fence 1, E Buy paint 2, F Erect gate 2, G Paint fence 2, H Paint gate 1. (Buying means two people go to the market and carry it back.)

Now put every activity at its earliest start from [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] and add up the workers on site each day:

1. **Days 0 to 3**: only A, so 3 workers.
2. **Day 3 to 4**: B and C together, 2 + 2 = **4**.
3. **Day 4 to 5**: B and E together, 2 + 2 = **4**.
4. **Days 5 to 8**: only D, 1 worker.
5. **Days 8 to 12**: F, then G, then H: 2, 2, 2, then 1.

## The loading histogram
<!-- bite: 719a4647-ba86-4e2f-8489-e0bd0db7d5ff -->

![A resource loading histogram for the fence at earliest start, days 0 to 12: 3 workers for days 0 to 3, a peak of 4 for days 3 to 5 while B overlaps C and then E, 1 worker for days 5 to 8, 2 workers for days 8 to 11 and 1 worker for day 11 to 12](images/ps-fence-loading.svg)

The histogram shows what the network couldn't: the plan needs **4 workers** on days 3 to 5, then drops to **1** for three days. If the builder has only three people, this plan is impossible as drawn. If they hire a fourth for the whole job, that person stands idle most of the time. Either way, the uneven profile costs money. [[planning-and-scheduling/28-resources-2|Lesson 28]] and [[planning-and-scheduling/29-smoothing-and-levelling|lesson 29]] are about fixing that.

## Resource loading on one page
<!-- bite: 462e5943-bf26-45cb-870f-a54229043677 -->

1. **Allocate:** note how many of the resource (workers, say) each activity needs.
2. **Place** every activity at its earliest start, from the CPM forward pass.
3. **Load each day:** add the workers of every activity running that day. Split the timeline wherever an activity starts or ends.
4. **Draw the histogram:** days across, workers up. The tallest bar is the peak.
5. **Workload** of one person $=$ days worked $\times$ hours per day, in person-hours. Turn "2 hours less" or "half" into hours per day first.

**Shortcuts and traps:** an activity on days $3$ to $5$ covers day 3–4 and day 4–5, not day 5–6. The total work, workers $\times$ duration summed over activities, is the area under the histogram: $27$ worker-days on the fence. It is a quick check, because moving activities never changes it.

## Worked example 2: the 2024/25 workload table
<!-- bite: 83cbaf5f-fd9b-4e1b-b1ba-46c95735600c -->

**Formula.** Workload $= \text{days} \times \text{hours per day}$, after converting every "less" or "half" into hours per day first.

**Knowns:** Josiah $6$ days at $8$ hours; Oluwatobi and Ginika $2$ hours a day less, for $4$ and $5$ days; Jesuseun at half Josiah's hours, for $3$ days — in the next section.

**Want:** each person's workload and the team total $=$ ?

## Workload: a worked example
<!-- bite: 4826a950-21c8-4d04-8467-18280ca4bc44 -->

The 2024/25 paper (Question 5b): Josiah worked 6 days at 8 hours a day. Oluwatobi and Ginika worked 2 hours a day less than Josiah, for 4 and 5 days. Jesuseun worked half of Josiah's daily hours, for 3 days.

First turn the words into hours per day: Oluwatobi and Ginika 8 − 2 = 6; Jesuseun 8 ÷ 2 = 4. Then multiply.

| Person | Days | Hours per day | Workload (hours) |
| --- | --- | --- | --- |
| Oluwatobi | 4 | 6 | 24 |
| Jesuseun | 3 | 4 | 12 |
| Ginika | 5 | 6 | 30 |
| Josiah | 6 | 8 | 48 |
| **Total** | | | **114** |

The 2019/20 version uses other names and says "Stephen works for half the time Mohammed worked", which clashes with the line before it. When wording is ambiguous like this, write down which reading you used.

## Worked example 3: finding a peak on a fresh overlap
<!-- bite: 855f6656-55b2-4bb9-bfad-9845612ef982 -->

**Formula.** Loading per day $=$ sum of workers over activities running that day; the peak is the largest daily total.

**Knowns:** A needs $3$ workers, days $0$ to $5$. B needs $2$ workers, days $3$ to $6$. C needs $4$ workers, days $5$ to $7$.

**Want:** the loading each day, and the peak $=$ ?

## Worked example 3 continued: the peak sits at the handover
<!-- bite: 5b479da5-89e2-4174-a032-d532bdc293e4 -->

| Days | Running | Workers |
|---|---|---|
| $0$ to $3$ | A | $3$ |
| $3$ to $5$ | A + B | $3 + 2 = 5$ |
| $5$ to $6$ | B + C | $2 + 4 = \mathbf{6}$ |
| $6$ to $7$ | C | $4$ |

![A resource loading histogram for a fresh example: 3 workers for days 0 to 3, rising to 5 for days 3 to 5, peaking at 6 on day 5 when B overlaps C, then falling to 4](images/ps-loading-mini.svg)

The peak is $\mathbf{6}$ **workers** on day $5$ to $6$ — not where the most activities run in total, but where the two heaviest overlaps cross. Always add day by day; eyeballing "busy stretches" misses exactly this handover peak.

## Common pitfalls
<!-- bite: 9edd3bdc-ff74-4717-9105-9d28e95eb150 -->

1. **Calling a CPM network a schedule.** Without resources it is only a time plan.
2. **Mixing loading and allocation.** Allocation assigns resources to activities; loading is the total demand per period.
3. **Multiplying before converting.** Turn "2 hours less" or "half" into hours per day first.
4. **Reading the peak off the busiest-looking stretch.** Peaks hide at handovers where heavy activities cross (worked example 3); add every day.
5. **Counting activities instead of workers.** Three activities needing one worker each load $3$; one activity needing four loads $4$. Load resources, not boxes.
6. **Treating the earliest-start profile as the only option.** It is the natural starting point — smoothing ([[planning-and-scheduling/29-smoothing-and-levelling|lesson 29]]) exists precisely to move this profile.

## Limits: a histogram counts heads, not skills
<!-- bite: 1ec0b523-58ec-400a-be1c-a3d206d2464f -->

- **Workers are not interchangeable in reality.** A histogram of "workers" hides skills: the day the plan needs $4$ might need $4$ painters, not $4$ labourers. [[planning-and-scheduling/28-resources-2|Lesson 28]] splits resources by kind for this reason.
- **Earliest-start loading is the worst profile.** It is the right diagnostic — any peak above supply must be smoothed or levelled — but it is rarely the final plan.
- **Workload totals hide timing.** Two people can share a workload total while only one is free on the day it is needed. Totals answer "how much", schedules answer "when".

## Check your understanding
<!-- bite: b752f370-4491-47e5-84da-258aee30743c -->

Try each one before you open the answer.

1. <!-- q: exact id="7d2f9e40" answer="88" -->
   Ada works 5 days at 8 hours a day. Bayo works 2 hours a day less than Ada, for 4 days. Chidi works half of Ada's daily hours, for 6 days. What is the team's total workload in hours?

   <details><summary>Answer</summary>

   88. Ada 5 × 8 = 40; Bayo 4 × 6 = 24; Chidi 6 × 4 = 24.

   </details>

2. <!-- q: mcq id="c0e5a816" -->
   "The number of welders the project needs in each week" describes which term?

   - [ ] Resource allocation
   - [x] Resource loading
   - [ ] Workload
   - [ ] Resource smoothing

   <details><summary>Answer</summary>

   Resource loading: the demand for a resource, period by period.

   </details>

3. <!-- q: exact id="4a9b1d73" answer="5" -->
   At their earliest starts, activity P (needs 3 workers) runs days 0 to 4, Q (needs 2) runs days 2 to 5, and R (needs 1) runs days 4 to 6. What is the peak number of workers needed on any day?

   <details><summary>Answer</summary>

   5. Days 2 to 4 have P and Q: 3 + 2 = 5. Days 4 to 5 have Q and R: 3.

   </details>

4. <!-- q: open id="e81c3f05" -->
   Explain why a network with activity times is "not yet a schedule".

   <details><summary>Answer</summary>

   CPM assumes every resource is available whenever an activity wants to start. Real projects have a limited number of workers and machines, so some activities in the time plan may need more resources at once than exist. Only when resources are assigned and the plan respects their limits is it a schedule that can actually be carried out.

   </details>

## Check your understanding: worked problems
<!-- bite: 796a925e-0695-420d-80e0-f39b5a0ba779 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="282c706d" answer="84" -->
   Halima works 5 days at 8 hours a day. Peter works 3 hours a day less than Halima, for 4 days. Sade works half of Halima's daily hours, for 6 days. What is the team's total workload, in hours?

   <details><summary>Answer</summary>

   **84 hours**. Halima $5 \times 8 = 40$; Peter $(8 - 3) \times 4 = 20$; Sade $(8/2) \times 6 = 24$. Total $40 + 20 + 24 = 84$.

   </details>

2. <!-- q: exact id="00ab0cc6" answer="7" -->
   P needs 4 workers and runs days 0 to 3. Q needs 3 workers and runs days 2 to 6. R needs 2 workers and runs days 3 to 5. What is the peak number of workers needed on any day?

   <details><summary>Answer</summary>

   **7**. Days $2$ to $3$ have P and Q together: $4 + 3 = 7$. Days $3$ to $5$ have Q and R: $3 + 2 = 5$; no other day reaches $7$.

   </details>

## Before moving on
<!-- bite: b7d20809-f131-4d03-9f57-24460248ff42 -->

You can define the four terms, draw a loading histogram and compute a workload. **Next:** [[planning-and-scheduling/28-resources-2|28 — Resources 2: Kinds of Resource and Why They Constrain the Schedule]].

## Related
<!-- bite: b579fe0c-4f9a-428f-a4ee-5a8d48e08e14 -->

- Previous: [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]] — buying time with money, before counting the workers that money hires.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 65d3c9d4-c6a1-47a5-b98f-bd3464e0fadd -->

**Level:** Intermediate. **Covers:** resource allocation, loading, scheduling and workload, the fence's loading histogram, and the 2024/25 workload question, plus a fresh handover-peak example.

**Where it sits:** in part 7 (resources). Part 1 of 7 on resources.

**Source:** the author's own SSG 513 study notes, section 7. The fence's worker numbers are added for this lesson. The histogram comes from `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, the fence loading and workload sections labelled as worked examples 1 and 2, a third asserted peak example with its histogram, pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
