---
id: b82e6a40-9707-4786-b8bf-883ecf75562c
---

# GPSS/H 3: Priorities, Interruptions and a Timer

**In a real shop some jobs go first, some jobs barge in, and the day ends when the clock says so.**

## Before you start
<!-- bite: 476a3d9b-c0b8-43d8-8701-d8e03c54ac84 -->

- You can write and read a one-server model with `GENERATE`, `QUEUE`, `SEIZE`, `ADVANCE`, `RELEASE` and `TERMINATE`: [[systems-simulation/26-gpss-2|GPSS/H 2: Two Complete Models]].

**After this lesson you will be able to:**

1. Give a transaction a priority.
2. Let an urgent job interrupt another one with `PREEMPT` and `RETURN`.
3. Put several kinds of job into one model.
4. Stop a run after a fixed time with a timer.

## What is missing so far
<!-- bite: 1644afae-0ca6-4ffc-98a0-9fc5f675c6ad -->

The drill shop served everybody in the order of arrival, and stopped after 100 castings. Now walk into a clinic with one doctor. People wait for check-ups. A nurse comes with a form to sign. And then somebody is carried in, bleeding.

"First come, first served" would be a very short career in medicine. So the model needs three new things:

> **Priority decides who goes next when the server is free. Preemption takes the server away from a job that has already begun. A timer ends the run at a chosen time.**

Priority is polite: it waits until the doctor is free. Preemption isn't polite at all.

## Think of it like this
<!-- bite: 38f422e7-41c1-4d9f-a1d8-b8ca3c8b9f7f -->

You are cooking, and three pots wait for one burner. When the burner is free, you put on the baby's food before your own. That is **priority**. Then the milk boils over on the table stove, and you take your rice off **now**, deal with the milk, and put the rice back. That is **preemption**.

Where it stops matching: your rice gets cold and needs longer. In GPSS/H the interrupted job goes on from exactly where it stopped, as if nothing had happened.

## Terms used for interruptions
<!-- bite: d34f97cb-e634-45c2-8c1e-2ca90442df36 -->

1. **Priority level**: This is a whole number carried by each transaction. The higher number goes first. Without one, it is 0.
2. **PREEMPT**: This block takes a facility even when it is busy.
3. **RETURN**: This block gives back a facility that was taken with `PREEMPT`.
4. **Segment**: This is one chain of blocks, from its own `GENERATE` to its own `TERMINATE`.
5. **Timer segment**: This is a segment that does nothing but end the run.

## Giving a job a priority
<!-- bite: 50a20846-a596-451a-86d4-6f50b5d3b0b3 -->

`GENERATE` has more operands than the two that you know. The **fifth** one is the priority:

```text
        GENERATE   30,10,,,1     ; a check-up, priority 1
        GENERATE   60,20,,,2     ; a form to sign, priority 2
```

Count the commas: mean, half-width, then two empty places (the time of the first arrival, and the largest number of arrivals), then the priority. Leave them empty, but don't leave out their commas. One comma too few, and your priority becomes a limit on the number of patients!

In the waiting line, a higher priority stands in front. Between equals, the one who came first goes first.

## Worked example 1: who is next?
<!-- bite: b80870d3-21eb-4e69-a34a-f02deabcad9d -->

The doctor is busy. At 10:00 Ade comes for a check-up (priority 1), at 10:04 Bisi for a check-up (1), and at 10:06 a nurse with a form (2). The doctor is free at 10:10. In what order are they served?

1. The highest priority first: the **nurse**.
2. Ade and Bisi are equal, so the earlier one: **Ade**.
3. Then **Bisi**.

![Three people arrive in the order Ade, Bisi, nurse. They are served in the order nurse, Ade, Bisi.](images/ss-gpss3-order.svg)

The nurse came last and went first. But she did wait until 10:10. A priority alone never stops work that has begun.

## Barging in: PREEMPT and RETURN
<!-- bite: 36bdc5b9-f97d-4e39-85cb-710549511b1c -->

| | Free doctor | Busy doctor | Gives back with |
| :-- | :-- | :-- | :-- |
| `SEIZE DOC` | takes the doctor | waits in the line | `RELEASE DOC` |
| `PREEMPT DOC,PR` | takes the doctor | interrupts a job of **lower** priority | `RETURN DOC` |

- `PR` means "look at the priorities". An emergency may interrupt a check-up, but not another emergency.
- The interrupted patient stays in their `ADVANCE`. Their clock stops. When the doctor returns, only the time that was **left** is served.
- The pairs belong together: `SEIZE` with `RELEASE`, and `PREEMPT` with `RETURN`. Mix them, and the run stops with an error.

## Worked example 2: an interrupted check-up
<!-- bite: 0baf716c-01bc-478c-8b40-7848f14cd0b5 -->

A check-up that needs 15 minutes starts at 10:00. At 10:06 an emergency comes in and takes 20 minutes. When is the check-up finished?

**What we know:** needs 15 min, done 6 min, interruption 20 min. **What we want:** time left $= ?$, end $= ?$

$$\begin{aligned}
\text{left} &= \text{needed} - \text{done} &&\text{put the values in} \\
\text{left} &= 15 - 6 &&\text{subtract} \\
\text{left} &= \mathbf{9 \text{ min}}
\end{aligned}$$

$$\begin{aligned}
\text{total} &= \text{done} + \text{interruption} + \text{left} &&\text{put the values in} \\
\text{total} &= 6 + 20 + 9 &&\text{add the first two} \\
\text{total} &= 26 + 9 &&\text{add} \\
\text{total} &= \mathbf{35 \text{ min}}
\end{aligned}$$

The check-up ends at **10:35**.

![A line of time. Check-up from 10:00 to 10:06, emergency from 10:06 to 10:26, the rest of the check-up from 10:26 to 10:35.](images/ss-gpss3-interrupt.svg)

**Your turn.** The emergency comes at 10:12 instead. When does the check-up end?

<details><summary>Check</summary>

At 10:35 again! It has 12 minutes done and 3 left: $12 + 20 + 3 = 35$. The end doesn't depend on **when** the interruption comes, only on how long it is.

</details>

## Stopping by the clock
<!-- bite: 2b8ee447-488b-4f64-84fa-d44128450223 -->

The clinic closes after some hours, and not after 100 patients. So give the clock its own segment:

```text
        GENERATE   4800          ; one transaction, at minute 4800
        TERMINATE  1             ; it ends the run
        START      1
```

`START 1` waits for one count. So **only** the timer may have a 1 after `TERMINATE`. Every other segment ends with a plain `TERMINATE`, which counts nothing.

Forget that, and the first patient who goes home closes the clinic.

## The clinic, complete
<!-- bite: 071e2725-5cc4-416f-ad2f-520ac59f6ebf -->

One time unit for everything: the minute. Ten days of 8 hours are 4,800 minutes.

```text
        SIMULATE
* Check-ups: priority 1
        GENERATE   30,10,,,1
        QUEUE      ROOM
        SEIZE      DOC
        DEPART     ROOM
        ADVANCE    15,5
        RELEASE    DOC
        TERMINATE
* Emergencies: priority 3, and they interrupt
        GENERATE   240,60,,,3
        PREEMPT    DOC,PR
        ADVANCE    20,10
        RETURN     DOC
        TERMINATE
* The timer
        GENERATE   4800
        TERMINATE  1
        START      1
        END
```

![Three columns of blocks. Check-ups go through GENERATE, QUEUE, SEIZE, DEPART, ADVANCE, RELEASE and TERMINATE. Emergencies go through GENERATE, PREEMPT, ADVANCE, RETURN and TERMINATE. The timer is GENERATE 4800 and TERMINATE 1.](images/ss-gpss3-clinic.svg)

Both segments name the same `DOC`. That is the whole trick: many kinds of job, one doctor.

## Worked example 3: is one doctor enough?
<!-- bite: d57e6114-c943-4c9e-b8d8-9a5b45cd2fbb -->

Each kind of job uses a part of the doctor's time. Add the parts:

$$\text{load} = \dfrac{\text{service}_1}{\text{gap}_1} + \dfrac{\text{service}_2}{\text{gap}_2}$$

The **gap** is the average time between two arrivals.

**What we know:** check-ups take 15 min, every 30 min; emergencies take 20 min, every 240 min. **What we want:** load $= ?$

$$\begin{aligned}
\text{load} &= \dfrac{\text{service}_1}{\text{gap}_1} + \dfrac{\text{service}_2}{\text{gap}_2} &&\text{put the values in} \\
\text{load} &= \dfrac{15}{30} + \dfrac{20}{240} &&\text{divide the first pair} \\
\text{load} &= 0.5 + \dfrac{20}{240} &&\text{divide the second pair} \\
\text{load} &= 0.5 + 0.083 &&\text{add} \\
\text{load} &= \mathbf{0.583}
\end{aligned}$$

The doctor is busy 58% of the time, so yes. If the sum were above 1, the line would grow all day, and no priority could save it. **A priority doesn't make more doctor. It only decides who waits.**

![Two bars stacked to 58 percent of the doctor's time: 50 percent for check-ups and 8 percent for emergencies. The rest is free.](images/ss-gpss3-load.svg)

## Common pitfalls
<!-- bite: da4f3b95-f22c-4421-986b-2c4e2c0499c8 -->

1. **Losing a comma.** The priority is the fifth operand, so there are three commas between the half-width and it.
2. **`TERMINATE 1` in two segments.** The run then ends too early.
3. **`RELEASE` after `PREEMPT`.** It needs `RETURN`.
4. **Two time units.** Hours in one segment and minutes in the next.
5. **Thinking that a high priority interrupts.** It doesn't. Only `PREEMPT` does.
6. **Adding the interruption twice.** The interrupted job does only what was left.

## Check your understanding
<!-- bite: 17984d59-52c4-45d0-af14-0fe12cea3b70 -->

1. <!-- q: mcq id="055c6d9a" -->
   In `GENERATE 50,5,,,4`, what is the 4?

   - [ ] The number of jobs
   - [ ] The time of the first arrival
   - [x] The priority

   <details><summary>Answer</summary>

   The priority. It is the fifth operand; the third and the fourth are empty.

   </details>

2. <!-- q: mcq id="eca68d59" -->
   A mechanic is working on a car. A job of higher priority comes and uses `SEIZE`. What happens?

   - [ ] The car is set aside
   - [x] The new job waits, but goes in front of the others in the line
   - [ ] The new job is lost

   <details><summary>Answer</summary>

   It waits. `SEIZE` never interrupts, whatever the priority.

   </details>

3. <!-- q: gap id="d1ee2878" answers="RETURN" -->
   A facility taken with `PREEMPT` is given back with ___.

   <details><summary>Answer</summary>

   `RETURN`.

   </details>

4. <!-- q: mcq id="c65b4baf" -->
   A model has `START 1`. Where should `TERMINATE 1` stand?

   - [ ] At the end of every segment
   - [x] Only in the timer segment
   - [ ] In the segment with the highest priority

   <details><summary>Answer</summary>

   Only in the timer. The first `TERMINATE 1` that is reached ends the run.

   </details>

5. <!-- q: open id="8c472ace" -->
   A bank wants old people to be served first, but nobody may be sent away from the counter in the middle. Which blocks and operands do you use, and why?

   <details><summary>Answer</summary>

   Give old people a higher priority in the fifth operand of their `GENERATE`, and let everybody use `SEIZE` and `RELEASE`. The priority puts them at the front of the line, and because `SEIZE` never interrupts, the person at the counter is finished first. `PREEMPT` would be wrong here.

   </details>

## Check your understanding: worked problems
<!-- bite: e344d775-80a0-43d7-8ddf-d62e5473e21d -->

1. <!-- q: exact id="664d60c2" answer="50" -->
   A repair needs 40 minutes. After 25 minutes it is interrupted for 10 minutes. How many minutes after its start is it finished?

   <details><summary>Answer</summary>

   **What we know:** needs 40 min, done 25 min, interruption 10 min. **What we want:** total $= ?$

   $$\begin{aligned}
   \text{total} &= \text{needed} + \text{interruption} &&\text{put the values in} \\
   \text{total} &= 40 + 10 &&\text{add} \\
   \text{total} &= \mathbf{50 \text{ min}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="ec4e1449" answer="0.7" -->
   A tailor gets a dress every 50 minutes, which takes 25 minutes, and a quick mending every 40 minutes, which takes 8 minutes. What part of the time is the tailor busy?

   <details><summary>Answer</summary>

   **What we know:** 25 min every 50 min, 8 min every 40 min. **What we want:** load $= ?$

   $$\begin{aligned}
   \text{load} &= \dfrac{\text{service}_1}{\text{gap}_1} + \dfrac{\text{service}_2}{\text{gap}_2} &&\text{put the values in} \\
   \text{load} &= \dfrac{25}{50} + \dfrac{8}{40} &&\text{divide the first pair} \\
   \text{load} &= 0.5 + \dfrac{8}{40} &&\text{divide the second pair} \\
   \text{load} &= 0.5 + 0.2 &&\text{add} \\
   \text{load} &= \mathbf{0.7}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="2414f0fa" answer="7200" -->
   A model works in minutes, and must run for 15 days of 8 hours. Which number goes into the timer's `GENERATE`?

   <details><summary>Answer</summary>

   **What we know:** 15 days, 8 h a day, 60 min an hour. **What we want:** minutes $= ?$

   $$\begin{aligned}
   \text{minutes} &= \text{days} \times \text{hours} \times 60 &&\text{put the values in} \\
   \text{minutes} &= 15 \times 8 \times 60 &&\text{multiply the first two} \\
   \text{minutes} &= 120 \times 60 &&\text{multiply} \\
   \text{minutes} &= \mathbf{7200}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: d4ddfb70-a641-4173-bcd0-fd63595efdc1 -->

1. <!-- card: id="a689e4d4" --> Which operand of GENERATE is the priority, and which number goes first?

   <details><summary>Answer</summary>

   The fifth. The higher number goes first.

   </details>

2. <!-- card: id="5d6623ee" --> What is the difference between SEIZE and PREEMPT?

   <details><summary>Answer</summary>

   SEIZE waits when the facility is busy. PREEMPT takes it away from the job that has it, and gives it back with RETURN.

   </details>

3. <!-- card: id="80b4fcf4" --> How do you stop a GPSS/H run after a fixed time?

   <details><summary>Answer</summary>

   A segment with GENERATE and that time, then TERMINATE 1, with START 1. All other segments use a plain TERMINATE.

   </details>

## Practice — independent task
<!-- bite: bb5a187f-55c7-4390-8d92-b5f1ff9153d7 -->

One technician looks after a cybercafé. Printers jam every 60 ± 20 minutes, and take 10 ± 5 minutes. New computers must be set up, one every 180 ± 30 minutes, which takes 90 ± 20 minutes. When the internet goes down, about every 480 ± 120 minutes, everything else must wait for 30 ± 10 minutes.

1. Choose the priorities, and decide who may interrupt.
2. Work out the load by hand.
3. Write the model, with a timer for 20 days of 10 hours.
4. Mark every comma of your `GENERATE` lines with its meaning.

**Done when:** the model has four segments, exactly one `TERMINATE 1`, matching pairs, and a load that you worked out by hand and believe.

## Before moving on
<!-- bite: 943415f3-7010-489f-b024-a70100f7bc71 -->

You are done when you can, with the lesson closed:

- [ ] Write a `GENERATE` with a priority.
- [ ] Say what happens to an interrupted job.
- [ ] Write a timer segment.
- [ ] Add up the load of several kinds of job.

You can now build almost any small shop. The hard part is deciding **what** to build. **Next:** [[systems-simulation/27-model-building-1|Model Building 1]].

## Related
<!-- bite: f9c69b33-c3e6-41ec-be3d-d1bcda3440d1 -->

- [[systems-simulation/25-gpss-1|GPSS/H 1]]: transactions, resources and the main blocks
- [[old-unilag-systems-engineering/400l/ssg-418-mock-exam-2|SSG 418 Mock Exam 2]]: a repair shop with three kinds of job, as an exam question

## About this lesson
<!-- bite: 080c5094-f59a-4164-bb9e-7ad8b10f93dc -->

- **Not run yet:** the clinic model hasn't been run in GPSS/H. Listed in labs/README.md, "Labs not run yet". A Python simulation of the same clinic agrees with the load of 58%.

**Level:** Intermediate. **Covers:** the priority operand, `PREEMPT` and `RETURN`, several segments in one model, the timer segment, and the load of a shared server. Part 3 of 3 on GPSS/H. The clinic and its times are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/gpss_priorities.py`.
