---
id: bb0e9e6b-829c-4fc0-a158-16da53f37ed4
---

# GPSS/H 2: Two Complete Models

**The two GPSS/H models are complete programs built from [[systems-simulation/25-gpss-1|lesson 25]]'s blocks: a single-server drill queue, and a two-line telephone system where callers who find the lines busy try again.**

## Before you start
<!-- bite: 45409bc5-701b-4f17-aad8-e9b6ae58ca93 -->

You should have read [[systems-simulation/25-gpss-1|25 — GPSS/H 1]].

After this lesson you will be able to:

1. write the GPSS/H model of a single-server queue from a word problem;
2. read a GPSS report and check its utilisation;
3. follow a model with a GATE and a TRANSFER loop.

## What the two models are
<!-- bite: ab1345c4-44a6-4d9f-ad53-55e87bca6107 -->

[[systems-simulation/25-gpss-1|Lesson 25]] gave the blocks one at a time. But can a few blocks run a whole drill shop? Here they come together in two worked models from the SSG 418 handout. The second adds a storage, a condition and a loop.

## Think of it like this
<!-- bite: 18a0d94a-b9be-41db-9bbb-6edda9fd4803 -->

Think of a railway timetable printed as a strip of stations. A train enters at the first station, is held at each signal only as long as the line ahead is occupied, and leaves at the last station, where the count of finished trains is chalked up. The whole day's service is that strip, run repeatedly.

A GPSS/H model is the same strip for castings or callers: blocks in order, transactions flowing through, and a `START` count that stops the world after enough have finished. **Where the analogy stops working.** Trains are timetabled to the minute, while GPSS/H transactions are created by `GENERATE` and delayed by drawn times, so no two runs of the strip are quite alike — which is why the drill report's utilisation needs checking, not quoting.

## Terms used in GPSS/H models
<!-- bite: 52edfbeb-4e31-4987-9d33-2cd51a5f3d3f -->

1. **START count:** This is the number of `TERMINATE 1` exits that ends the run, such as `START 100`.
2. **Facility utilisation:** This is the fraction of the run a facility was busy, printed in the report such as $0.879$ for the drill.
3. **GATE SNF:** This is a gate that lets a transaction through only when a storage is not full, sending it elsewhere when full.
4. **TRANSFER:** This is a block that sends the transaction to another named block, such as back to `Again`.
5. **TABULATE:** This is recording a value into a table, building its histogram.
6. **M1:** This is the time a transaction has spent in the model since it was created, the value tabulated for transit times.

## Worked example 1: the castings and the drill
<!-- bite: 7a6affa6-ba48-4f29-af77-144c8ed0a882 -->

Castings arrive at a drill every 15 ± 4.5 minutes, uniform. Drilling takes 13.5 ± 3.0 minutes, uniform. First come, first served. Simulate until 100 castings have been drilled.

```text
        SIMULATE
        GENERATE   15,4.5       ; castings arrive
        QUEUE      DRILLQUE     ; join the drill queue
        SEIZE      DRILL        ; capture the drill
        DEPART     DRILLQUE     ; leave the queue
        ADVANCE    13.5,3       ; drilling time
        RELEASE    DRILL        ; give up the drill
        TERMINATE  1            ; drilled casting leaves
        START      100          ; run until 100 have left
```

**Watch out:** this question comes in two versions. This one has castings every 15 ± 4.5 minutes. The SSG 418 2023/24 paper has them every 10 ± 2.5 minutes, so its model says `GENERATE 10.0,2.5`. Each version has its own report, so use the numbers in your question. The report below ends at 1,534.483 minutes. That's about 15.3 minutes per casting, so it belongs to 15 ± 4.5. The other version is solved in [[old-unilag-systems-engineering/400l/ssg-418-mock-exam-1|SSG 418 Mock Exam 1]].

## Seeing worked example 1
<!-- bite: 21069bfa-bff8-44bf-ab2e-4c2e596e9017 -->

![A block diagram of the drill model: GENERATE 15,4.5 flows to QUEUE, SEIZE the drill, DEPART, ADVANCE 13.5,3, RELEASE the drill and TERMINATE 1.](images/ss-gpss-drill.svg)

Each casting follows this one path from top to bottom. The only place it can be held up is SEIZE, when the drill is busy.

## Reading the report
<!-- bite: 94ba72b7-5bf9-41b6-a504-8cd9053aaf5c -->

1. **Block counts:** all 7 blocks have an entry count of 100, so every casting went through every block.
2. **Facility `DRILL`:** 100 entries, **utilisation 0.879** (busy 87.9% of the time) and an **average time of 13.491** minutes per casting.
3. **Queue `DRILLQUE`:** read its maximum content, average content, number of entries, **zero entries** (castings that never waited) and the average time in the queue.

**Check the utilisation.** Expected utilisation is mean service time ÷ mean inter-arrival time = 13.5 ÷ 15 = **0.9**. The run gave 0.879. They are close, and the small gap is sampling randomness from only 100 castings. That kind of check against a simple formula is a quick validation ([[systems-simulation/34-verification-and-validation-2|lesson 34]]).

## Worked example 2: a simple telephone system
<!-- bite: 1c47e61f-6503-4609-a3da-d7ad97252a91 -->

Two external lines. Calls arrive every 100 ± 60 seconds. If both lines are busy, the caller redials after 5 ± 1 minutes. A call lasts 3 ± 1 minutes. We want a table of how long each caller takes to complete a call. Times are in minutes, so 100 ± 60 seconds becomes 1.667 ± 1.

```text
Sets     STORAGE   2               ; two external lines
Transit  TABLE     M1,.5,1,20      ; histogram of transit times
         GENERATE  1.667,1         ; calls arrive (100 +/- 60 s)
Again    GATE SNF  Sets,Occupied   ; if the lines are full go to Occupied
         ENTER     Sets            ; take a line
         ADVANCE   3,1             ; talk for 3 +/- 1 min
         LEAVE     Sets            ; free the line
         TABULATE  Transit         ; record time in system
         TERMINATE 1               ; call completed
Occupied ADVANCE   5,1             ; wait before redialling
         TRANSFER  ,Again          ; try again
```

## Seeing worked example 2
<!-- bite: 72dba495-e3c9-4485-b3e2-575c7afe06ce -->

![A block diagram of the telephone model: GENERATE flows to a GATE that checks whether the two-line storage is full; if a line is free the call goes through ENTER, ADVANCE 3,1, LEAVE, TABULATE and TERMINATE; if both are busy it goes to ADVANCE 5,1 for the redial wait and TRANSFERs back to the GATE.](images/ss-gpss-telephone.svg)

1. A call that finds a free line passes the GATE (SNF means "storage not full"), takes a line, talks, frees the line, is tabulated and ends.
2. A call that finds both lines busy is sent by the GATE to `Occupied`, waits about 5 minutes, then TRANSFERs back to `Again` and tries the GATE once more.
3. `M1` is the time a transaction has spent in the model. Tabulating it just before TERMINATE gives the total time from first dialling to finishing the call.

To find how long 200 calls take, run it with `START 200` and read the `END TIME` in the report. Trying 3 or 4 lines is a one-line change to the STORAGE statement.

## Worked example 3: checking a spray-booth report
<!-- bite: 4b58fa77-1ec5-4676-8b5a-a527665054e2 -->

**Formula.** Expected utilisation $=$ mean service time $/$ mean inter-arrival time, the two $A$ operands of `ADVANCE` and `GENERATE`.

**Knowns:** a booth is fed by `GENERATE 10,2` and served by `ADVANCE 8,1`; its report shows utilisation $0.79$. **Want:** the expected value, and whether $0.79$ indicts the model $=?$

## Worked example 3 continued: 0.79 against an expected 0.80
<!-- bite: d303a308-180c-4551-a9b9-885a5a37daf1 -->

**Put in the values:** expected $= 8/10 = \mathbf{0.80}$. The report's $0.79$ sits $0.01$ below it — the same kind of gap as the drill's $0.879$ against $0.9$, and for the same reason: one finite run is a random sample, not the long-run average. A gap this size is a pass; a utilisation of $0.45$ would not be.

## Seeing worked example 3
<!-- bite: 8eca9b82-0923-4170-851e-7e79753244d4 -->

![Checking a utilisation report against the simple formula: expected utilisation is mean service 8 divided by mean inter-arrival 10 equals 0.8, a run reporting 0.79 is within sampling randomness of that expectation.](images/ss-24-util-check.svg)

## Worked example 4: one blocked caller, traced end to end
<!-- bite: b2b89de2-7b8e-4272-a1f2-d767ffc74bfd -->

**Setup.** Follow a single caller through the telephone model. She arrives and finds both lines busy; her redial wait draws $5$ minutes (within `ADVANCE 5,1`); on the retry a line is free and her talk draws $3$ minutes (within `ADVANCE 3,1`).

1. `GATE SNF Sets,Occupied`: storage full, so she is sent to `Occupied`.
2. `ADVANCE 5,1` then `TRANSFER ,Again`: five drawn minutes pass, and she tries the gate again.
3. This time she passes, `ENTER`s a line, talks, `LEAVE`s, and `TABULATE Transit` records $M1$.

**Put in the values:** $M1 = 5 + 3 = \mathbf{8}$ minutes total — every failed attempt included, which is why the tabulate sits just before `TERMINATE`.

## Seeing worked example 4
<!-- bite: a082b215-c98c-4c6f-8e0c-2dc1de62f96b -->

![One blocked telephone caller traced through the model: the call finds both lines busy at the GATE, waits about 5 minutes in Occupied, transfers back to try again, finds a free line, talks for about 3 minutes, and is tabulated with a total time in the system of 8 minutes.](images/ss-24-caller-trace.svg)

## Common pitfalls
<!-- bite: 42d750ed-5e47-499a-972d-42e611870516 -->

1. **Mixing up the two versions of the drill question.** One has arrivals every 15 ± 4.5 minutes and the other every 10 ± 2.5. Use the figures in your question.
2. **Expecting the utilisation to equal 0.9 exactly.** A run of 100 castings is one random sample.
3. **Tabulating M1 too early.** It must come after the call ends to capture the whole time.
4. **Thinking a queue that keeps growing must be a mistake.** With `GENERATE 10.0,2.5`, a casting comes every $10$ minutes on average, but drilling takes $13.5$. The drill can never catch up, so the queue grows for as long as the model runs. In the 2023/24 paper that is the right answer.
5. **Counting TRANSFER as progress.** Returning to `Again` restarts the gate test; it does not end the call, and `TERMINATE` does.
6. **Reading block counts as times.** Entry counts say every casting passed; only the facility and queue entries give utilisation and waiting.

GPSS/H is the SSG 418 tool. SSG 517 moves up a level: before any tool, how to turn a messy real problem into a model worth building. That starts next lesson.

## Limits: one report is one random sample
<!-- bite: bc8c3d2f-af0a-44a3-a2b6-0706c3c0de43 -->

- **Report numbers wobble between runs.** The drill's $0.879$ against an expected $0.9$ is sampling randomness from $100$ castings, not an error to chase (worked example 3).
- **The telephone loop has no queue statistic.** Blocked callers wait in `Occupied` without joining a named queue, so their waiting appears only inside tabulated $M1$ values.
- **Seconds become minutes at the model door.** The $100 \pm 60$ second arrivals must be converted ($1.667 \pm 1$ minutes) before they meet minute-based blocks; mixed units silently corrupt every operand.

## Check your understanding
<!-- bite: f6b827df-eb1e-4c9f-b8a8-ede40d287367 -->

Try each one before you open the answer.

1. <!-- q: exact id="885f0d08" answer="0.75" accept="3/4|75%" -->
   Parts arrive at a lathe as `GENERATE 16,4` and are machined as `ADVANCE 12,2`. What utilisation should you expect for the lathe in a long run?

   <details><summary>Answer</summary>

   0.75: mean service time ÷ mean inter-arrival time = 12 ÷ 16.

   </details>

2. <!-- q: open id="be57d8df" -->
   Write the GPSS/H model for this: customers arrive every 8 ± 3 minutes, one barber cuts hair in 7 ± 2 minutes, first come first served, run until 50 customers have left.

   <details><summary>Answer</summary>

   ```text
           SIMULATE
           GENERATE   8,3
           QUEUE      LINE
           SEIZE      BARBER
           DEPART     LINE
           ADVANCE    7,2
           RELEASE    BARBER
           TERMINATE  1
           START      50
   ```

   Any names will do for the queue and facility, as long as QUEUE and DEPART use the same one, and SEIZE and RELEASE the same one.

   </details>

3. <!-- q: mcq id="4781909a" -->
   In the telephone model, what does the block `GATE SNF Sets,Occupied` do?

   - [ ] Always sends calls to Occupied
   - [x] Lets the call through if the storage Sets is not full; otherwise sends it to Occupied
   - [ ] Records the call in a table
   - [ ] Ends the call

   <details><summary>Answer</summary>

   SNF means "storage not full". A call passes if a line is free, and is sent to the redial block if both lines are busy.

   </details>

4. <!-- q: mcq id="ca9c3b3c" -->
   A drill report shows a utilisation of 0.879, but mean service ÷ mean inter-arrival gives 0.9. What is the most likely reason?

   - [ ] The model has a bug
   - [x] Sampling randomness: one run of 100 castings is a random sample
   - [ ] The drill broke down
   - [ ] Utilisation can't be predicted

   <details><summary>Answer</summary>

   Sampling randomness. A longer run or more replications would bring the estimate closer to 0.9.

   </details>

5. <!-- q: open id="1c5b952f" -->
   In the telephone model, why is M1 tabulated just before TERMINATE rather than straight after ENTER?

   <details><summary>Answer</summary>

   M1 is the time the transaction has spent in the model so far. Just before TERMINATE it covers everything: every failed attempt, every redial wait and the call itself. Straight after ENTER it would miss the talk time.

   </details>

## Check your understanding: worked problems
<!-- bite: 2c6fea8c-8d9e-4b69-9a9a-8d4e41c7eec7 -->

Operands and expectations first, on each calculable one.

1. <!-- q: exact id="c9707996" answer="0.5" accept="1/2|50%" -->
   Parts arrive at a grinder as `GENERATE 18,4` and are ground as `ADVANCE 9,2`. What utilisation should you expect in a long run?

   <details><summary>Answer</summary>

   Formula: expected utilisation $=$ mean service $/$ mean inter-arrival $= 9/18 = \mathbf{0.5}$.

   </details>

2. <!-- q: exact id="f2fb27b2" answer="2.666667" sigfigs="3" -->
   Telephone arrivals are every $100 \pm 60$ seconds, but the model works in minutes. What is the largest inter-arrival time in the model's units?

   <details><summary>Answer</summary>

   Formula: upper operand $= (100 + 60)\ \text{seconds} = 160/60 \approx \mathbf{2.667}$ minutes, i.e. `GENERATE 1.667,1`.

   </details>

3. <!-- q: mcq id="255c9403" -->
   In the telephone model, a call is tabulated just before `TERMINATE`. What would tabulating $M1$ straight after `ENTER` omit?

   - [ ] The redial wait before the successful attempt
   - [x] The talk time itself, and everything after ENTER
   - [ ] The GATE test
   - [ ] Nothing; $M1$ is already final there

   <details><summary>Answer</summary>

   The talk time: $M1$ only counts time already spent, so after `ENTER` it misses the whole `ADVANCE 3,1` call. Tabulating at the end captures redial waits and talk together.

   </details>

4. <!-- q: open id="b4f3d4af" -->
   A report on the drill model shows facility utilisation $0.45$, while mean service over mean inter-arrival gives $0.9$. Is this sampling randomness? Answer with the check worked through.

   <details><summary>Answer</summary>

   No. Expected utilisation is $13.5/15 = 0.9$, and the drill run in the lesson reported $0.879$ — within sampling randomness of $100$ castings. A report of $0.45$ is half the expectation, far outside what $100$ random castings explain, so suspect the model instead: check the `GENERATE` operands (castings that come half as often would give about $0.45$), the `ADVANCE` time, and that `SEIZE`/`RELEASE` pair correctly.

   </details>

## Before moving on
<!-- bite: bf6ffeee-dda3-4740-8038-384f53228607 -->

You can write a single-server GPSS/H model, read its report and follow a GATE and TRANSFER loop. **Next:** [[systems-simulation/27-model-building-1|27 — Model Building 1]].

## Related
<!-- bite: b1403bd0-d737-4989-81cf-55e25b52c0bf -->

- Previous: [[systems-simulation/25-gpss-1|25 — GPSS/H 1]] — transactions, resources and the main blocks.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 461a5a21-c882-4757-a734-b1e6db212e9f -->

**Level:** Beginner to intermediate. **Covers:** the castings and drill model, reading its report, the utilisation check, and the telephone model with a GATE and TRANSFER loop.

**Where it sits:** part 2 of 2 on GPSS/H.

**Source:** the author's own SSG 418 study notes, section F, with the handout's GENERATE line corrected as stated. The block diagrams come from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; the drill and telephone models rebuilt as worked examples 1 and 2 (their block diagrams now Seeing bites), with a fresh utilisation-report check and a single blocked-caller trace as worked examples 3 and 4, each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
