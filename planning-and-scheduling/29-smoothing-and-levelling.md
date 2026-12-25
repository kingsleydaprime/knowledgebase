---
id: ed9de37c-d0c7-44bc-9679-dedd93655d3c
---

# Resource Smoothing and Levelling

**Resource smoothing uses float to even out the daily resource need without moving the finish date; resource levelling keeps the need under a fixed limit, even if the finish has to move.**

## Before you start
<!-- bite: 1a844c8e-6be1-4605-b314-0fea3c0f6c34 -->

You should have read [[planning-and-scheduling/28-resources-2|28 — Resources 2]] and [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]] (float).

After this lesson you will be able to:

1. tell smoothing from levelling;
2. smooth a resource profile by shifting activities within their float;
3. apply the levelling rule: delay the activity with the most float first;
4. name ways of managing resources shared across projects.

## What smoothing and levelling are
<!-- bite: be011425-a331-403c-aced-20fc8c24e957 -->

The fence peaks at 4 workers, then idles at 1 — what can float move into the valley, and when must the finish itself give way?

Remember the fence's histogram from [[planning-and-scheduling/27-resources-1|lesson 27]]: 4 workers on days 3 to 5, then 1 worker on days 5 to 8. That's a peak and a valley. If you could move some of the peak into the valley, the builder would need fewer people at any one time.

Float is what makes that possible. C (Buy gate) and E (Buy paint) each have 3 days of float. They don't have to happen at their earliest start.

## Think of it like this
<!-- bite: e115fd28-908d-4189-b8f4-e3d5d4a03d1d -->

Think of filling a row of glasses from one jug. Smoothing is pouring a little less into the full glasses and a little more into the nearly empty ones, keeping the total poured and the last glass filled at the same moment. Levelling is when the jug itself is too small: you slow the pour, some glasses fill later, and the round takes longer overall.

**Where the analogy stops working.** Water does not care which glass it sits in, but activities care about successors: moving C later also moves E, because E follows C. Float belongs to chains, not to isolated boxes, and moving one activity spends float its successors were counting on.

## Terms used in smoothing and levelling
<!-- bite: 63e13393-d3aa-4a17-9db5-86f65cb7aafb -->

1. **Resource smoothing**: This is flattening a demand peak by shifting non-critical activities within their float, with the end date fixed.
2. **Resource levelling**: This is delaying activities — most float first — until demand fits what is available, accepting a later finish if float runs out.
3. **Peak**: This is the highest demand in the profile, the number that decides how many workers or machines must exist.
4. **Worker-days**: This is the total work in the profile, the sum of daily loadings. Smoothing moves worker-days around; it never changes their total.

## Smoothing or levelling: which word means what
<!-- bite: 48711a4d-dec9-40c2-9ca4-890ee7c0c6e0 -->

1. **Resource smoothing**: the end date must not move. Shift non-critical activities within their float to flatten peaks.
2. **Resource levelling**: demand is limited by what is available. If demand exceeds supply, delay activities, starting with the one with the **most float**. The project may finish later. If two activities tie on float, reschedule the one with the shorter duration. (Some sources use "levelling" more loosely, for any attempt to make daily use as even as possible.)

**On one page, the method:**

1. **Load** the histogram at earliest start and find the peak.
2. **Smoothing:** move non-critical activities later, no later than their latest start, into the quiet days. Critical activities never move.
3. **Levelling:** wherever demand is above supply, delay the activity with the most float first; on a tie, the shorter one.
4. **Past the latest start?** If an activity must go beyond its LS to fit, the finish moves by the same number of days.
5. **Check:** recompute the daily totals, the new peak and the finish.

**Traps:** the total work (the area under the histogram) never changes, only where it sits. Smoothing never moves the end date; levelling may.

## Worked example 1: smoothing the fence inside its float
<!-- bite: 24ff5810-829e-4fd2-903b-54c92f1aa5b2 -->

**Formula.** Loading per day $=$ sum of workers running that day. Smooth by moving each non-critical activity between its ES and LS until the peak falls, successors included.

**Knowns:** the fence at earliest start (peak $4$ workers on days $3$ to $5$, then $1$ worker), with C and E holding $3$ days of float each.

**Want:** shifted C and E, the new peak, and the finish $=$ ?

## Smoothing the fence
<!-- bite: f7d4cb7b-cf67-48d4-bb00-5917d99bf76c -->

At earliest start, B runs 3 to 5 alongside C (3 to 4) and then E (4 to 5): 4 workers. D runs 5 to 8 with just 1 worker.

Pause and predict: where could C and E go instead?

C can start as late as day 6 (its LS), and E as late as day 7. Move them into D's quiet stretch: **C to days 5 to 6**, **E to days 6 to 7**. Now:

1. **Days 3 to 5**: only B, 2 workers.
2. **Day 5 to 6**: D and C, 1 + 2 = 3.
3. **Day 6 to 7**: D and E, 1 + 2 = 3.
4. **Day 7 to 8**: only D, 1.

## Before and after
<!-- bite: 74d771d2-04dc-4aa1-a50c-4862634d5a70 -->

![Two resource histograms for the fence: before smoothing, at earliest start, the profile peaks at 4 workers on days 3 to 5, and after smoothing, with Buy gate moved to days 5 to 6 and Buy paint to days 6 to 7, the peak is 3 workers and the project still ends on day 12](images/ps-fence-smoothed.svg)

The peak drops from **4 workers to 3**, a 25% cut, and the project still finishes on **day 12**. The total work hasn't changed: 27 worker-days either way. It has only been moved. And no critical activity moved, because they have no float to move with.

## Worked example 2: the botanical garden backhoes
<!-- bite: 76eafff4-632d-4acd-8cc9-dedb59a5ee18 -->

**Formula.** The same smoothing test: move the float-holding activity into the valley, recompute the peak, and confirm the finish has not moved. Managerial judgement chooses between float-holders when the rule leaves a choice.

**Knowns:** one resource (backhoes) peaking at $4$ in periods $4$ to $10$; only Irrigation and Fence and Walls hold float — in the next section.

**Want:** which activity moves, and the new peak $=$ ?

## The botanical garden
<!-- bite: e7f5b1cb-63ab-4c1a-8e78-d0eddafd4bf6 -->

The same move works on a bigger project. One resource, backhoes (digging machines), peaked at 4 in periods 4 to 10. Only two activities had float: Irrigation, and Fence and Walls. The manager delayed Fence and Walls (the less risky one to delay) from period 4 to period 10. The peak fell from 4 backhoes to 3, a 25% saving, with no change in the finish date.

Notice the manager's judgement in there: both activities had float, but one was riskier to push late. The rules pick candidates; the manager still chooses.

## Levelling when there isn't enough
<!-- bite: 5eb79775-7287-488a-ad16-8c634bef6af9 -->

Now say the builder has only **3 workers**, full stop. The earliest-start fence needs 4 on day 3, so something must wait. The levelling rule says: delay the activity with the **most float** first. B has none (it's critical); C has 3. So C waits, and as it happens, delaying C and E within their float fixes the problem with no change to the finish.

If the shortage were worse, float would run out, and activities would have to wait past their latest start. Then the project finishes later. That's the resource-constrained case, and [[planning-and-scheduling/30-priority-rules-1|lesson 30]] to [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]] give a full method for it.

## Worked example 3: levelling when float runs out
<!-- bite: 3688ebcf-3ad2-4bdc-8ac6-88da1890223a -->

**Formula.** Loading per day $=$ sum of workers running that day, against a fixed supply. Delay the activity with the most float first; if it must pass its latest start, the finish moves by the same amount.

**Knowns:** only $3$ workers exist. P is critical, $2$ workers, days $0$ to $6$. R is critical, $1$ worker, days $6$ to $8$. Q needs $2$ workers for $3$ days, earliest days $0$ to $3$, latest start day $5$ (so latest finish day $8$).

**Want:** the leveled schedule, peak and finish $=$ ?

## Worked example 3 continued: past the latest start
<!-- bite: 9f409d73-621a-4372-887d-0ed593814dfc -->

| Placement of Q | Peak | Finish | Verdict |
|---|---|---|---|
| Earliest, days $0$ to $3$ | $2 + 2 = 4$ (with P) | Day $8$ | Over supply $3$ |
| Latest start, days $5$ to $8$ | $4$ on days $5$ to $6$ (P + Q) | Day $8$ | Still over supply |
| Leveled, days $6$ to $9$ | $\max(2, 1 + 2) = \mathbf{3}$ | Day $\mathbf{9}$ | Fits supply; finish slips $1$ |

![A bar chart of the leveled schedule: P (2 workers) runs 0 to 6, R (1 worker) runs 6 to 8, and Q (2 workers) is delayed to run 6 to 9 alongside R, with a dashed marker at the unconstrained finish on day 8](images/ps-levelling-mini.svg)

Q has the most float, so Q waits — but even its latest start leaves a day-$5$-to-$6$ peak of $4$ against supply $3$. Delaying Q one more day, past its latest start, is levelling proper: the peak falls to the supply of $3$ and the project slips from day $8$ to day $\mathbf{9}$. That one day is the price of the missing worker, made visible.

## Sharing resources across projects
<!-- bite: 74e4478c-1f9e-43ff-9c76-0bc496d2fb74 -->

When several projects share staff or equipment, you get overall slippage, uneven demand and bottlenecks. Ways to manage it:

1. **A project office** that controls the shared resources centrally.
2. **First come, first served.**
3. **Treat all the projects as one "megaproject"** and schedule them together.
4. **Outsource** some of the work.

Here's a cost example: one engineer shared between two sites is cheaper than two engineers, but only while the travel time and mileage cost less than a second salary.

## Common pitfalls
<!-- bite: 4b0363be-2752-4ac3-aeea-2945ca2c563b -->

1. **Moving a critical activity to smooth.** It has no float, so the finish moves.
2. **Moving an activity past its latest start** in smoothing. That's levelling, and it delays the project.
3. **Forgetting successors.** Moving C later also pushes E, since E follows C.
4. **Thinking smoothing cuts the total work.** It moves work; the total stays the same.
5. **Levelling the critical activity first.** The rule delays the *most float* first; a critical activity has none, and delaying it moves the finish day for day.
6. **Stopping at the latest start when supply still fails.** If demand still exceeds supply at LS, levelling continues past it and the finish slips — worked example 3 — rather than declaring the profile fixed.

## Limits: even profiles still have a peak
<!-- bite: cd0cf2be-f723-437c-a82d-37808ca570d6 -->

- **Smoothing cannot go below the critical load.** On any day a critical activity alone needs $2$ workers, the profile can never fall below $2$ there; float only reshapes the non-critical demand around it.
- **Shared float is spent together.** Moving C spends float E was counting on, because E follows C. Chains must be shifted as chains, successors included.
- **Levelling trades finish for fit.** Past the latest starts, every further delay is a later finish, day for day. Brooks' algorithm in [[planning-and-scheduling/32-brooks-algorithm-1|lesson 32]] and [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]] makes that trade systematically.

## Check your understanding
<!-- bite: 38133f4d-1888-4ca2-83dc-5038ed6eaebd -->

Try each one before you open the answer.

1. <!-- q: mcq id="8c4a1e57" -->
   Which statement describes resource smoothing?

   - [x] The end date is fixed; non-critical work moves within its float to flatten peaks
   - [ ] Resources are fixed; the project is delayed until demand fits
   - [ ] Critical activities are delayed first
   - [ ] Extra money is spent to shorten activities

   <details><summary>Answer</summary>

   Smoothing keeps the date and uses float only. The second option is levelling; the last is crashing.

   </details>

2. <!-- q: mcq id="3f9d6b02" -->
   Demand exceeds supply on day 4. Three activities are running: X (float 0), Y (float 5), Z (float 2). Under the levelling rule, which is delayed first?

   - [ ] X
   - [x] Y
   - [ ] Z
   - [ ] All three equally

   <details><summary>Answer</summary>

   Y, the activity with the most float.

   </details>

3. <!-- q: exact id="d1e07a6c" answer="25" accept="25%" -->
   Smoothing cuts a crane's peak demand from 4 cranes to 3. By what percentage did the peak fall?

   <details><summary>Answer</summary>

   25%: (4 − 3) / 4.

   </details>

4. <!-- q: exact id="a6b52f18" answer="3" -->
   P (3 workers) runs days 0 to 6 and is critical. R (1 worker) is critical and runs days 6 to 8. Q (2 workers) runs days 0 to 2 at its earliest start and has 6 days of float. If Q is moved within its float to make the peak as low as possible, what is the new peak?

   <details><summary>Answer</summary>

   3. At earliest start, days 0 to 2 need 3 + 2 = 5. With 6 days of float, Q can move to days 6 to 8, next to R: 1 + 2 = 3. P alone needs 3, so the peak is 3, and the finish stays at day 8.

   </details>

5. <!-- q: open id="70e3c9d4" -->
   Why do hired labour and major equipment need levelling more than materials do?

   <details><summary>Answer</summary>

   Uneven demand for hired people or machines wastes money on hiring, bringing to site, setting up and sending away, and on idle days between peaks. Materials can be delivered in lumps when needed at little extra cost, so an uneven profile matters much less.

   </details>

## Check your understanding: worked problems
<!-- bite: 01020d4f-0528-4406-a841-64a8c490eab9 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f289d671" answer="20" accept="20%" -->
   Smoothing cuts a crane fleet's peak demand from 5 cranes to 4. By what percentage did the peak fall?

   <details><summary>Answer</summary>

   **20%**: $(5 - 4)/5 = 0.20$.

   </details>

2. <!-- q: exact id="7d526b85" answer="4" -->
   P needs 4 workers and is critical, days 0 to 5. R needs 1 worker and is critical, days 5 to 8. Q needs 3 workers, runs days 0 to 3 at its earliest start, and has 5 days of float. If Q moves within its float to make the peak as low as possible, what is the new peak?

   <details><summary>Answer</summary>

   **4**. At earliest start, days $0$ to $3$ need $4 + 3 = 7$. Moving Q to days $5$ to $8$, alongside R, needs $1 + 3 = 4$; P alone also needs $4$, so the peak is $4$ and the finish stays at day $8$.

   </details>

## Before moving on
<!-- bite: 0a2573e3-3edd-407d-977d-e13d90fd8917 -->

You can smooth a profile within float, apply the levelling rule and name ways to share resources. **Next:** [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1: ACTRES, ROT, TIMRES, GENRES, RAF and SAF]].

## Related
<!-- bite: cdf60c32-c4ff-4260-bd95-08679edcc9a3 -->

- Previous: [[planning-and-scheduling/28-resources-2|28 — Resources 2]] — which resources are worth this effort, and which project type needs it.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 697f80cc-ae24-4b1d-9fe9-9f5dade82245 -->

**Level:** Intermediate. **Covers:** smoothing against levelling, the fence smoothed from 4 workers to 3, the botanical garden, the levelling rule, and sharing resources across projects, plus a levelling case where float runs out and the finish slips.

**Where it sits:** in part 7 (resources). Part 3 of 7 on resources.

**Source:** the author's own SSG 513 study notes, section 7. The fence's worker numbers and its smoothing are added for this lesson. The histograms come from `scripts/diagrams/planning_scheduling.py`, which checks both profiles and the 27 worker-days. Brought to standard on 2026-12-13: an everyday picture, a terms list, the fence and botanical-garden sections labelled as worked examples 1 and 2, a third asserted levelling example with its bar chart, pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
