---
id: 901300db-16b3-440a-83e5-07bdefd2db1d
---

# Proof Animation

**Proof Animation is an animation approach in which each entity is drawn as a shape whose position is driven by the simulation's states and events, so it moves only when events fire.**

## Before you start
<!-- bite: 1b0c4a20-e958-43bd-b423-630d12f2ef96 -->

You should have read [[systems-simulation/45-animation-software|45 — Animation Software]] and [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]] for couplings, frames and playback speed.

After this lesson you will be able to:

1. describe the Proof Animation approach at paradigm level: shapes, positions and event‑driven updates;
2. read schematic Proof‑style frames (never screenshots) against the bank event trace;
3. state plainly what this lesson does not claim about running Proof Animation itself.

## What Proof Animation is
<!-- bite: 0ebef41c-fef8-4e61-9d2b-90c37403c49e -->

[[systems-simulation/45-animation-software|Lesson 45]] compared the ways animation is coupled to a model. But what does animating in Proof Animation amount to, honestly? Playback shows each **shape** moving between **positions** as frames advance. The teaching of this lesson is at that paradigm level and is traced on this subject's own bank numbers. Proof Animation itself is not installed in this vault and is not run here — no screen, menu, syntax or version claim is made anywhere in the lesson. Every picture below is a schematic trace generated from the asserted event numbers and labelled as such, and the underlying position logic is checked with a runnable Python hand‑simulation whose output is reproduced verbatim.

## Think of it like this
<!-- bite: 78c33c8d-3f07-4fbe-9916-475e04e370cb -->

Think of counters on a board game being slid by an invisible hand only when a die is rolled. Between rolls every counter sits still, however long you stare at the board; at a roll, exactly the counters whose moves the roll dictates jump to their new squares. The board never drifts on its own.

Proof‑style animation is that board: shapes sit still between events and jump at events, driven by the simulation, not by the viewing speed. **Where the analogy stops working.** A board‑game hand moves counters one at a time by visible rules, while an event‑driven shape update can move many entities at one simulated moment in a stated order ([[systems-simulation/38-arena-2|lesson 38]]) — the order is part of the model, not a courtesy.

## Terms used in Proof Animation
<!-- bite: 4d2a7a36-47d9-4ff5-8d80-99fe80509a9c -->

1. **Proof Animation:** This is treated here, at paradigm level, as animation in which shapes' positions are driven by simulation events and states.
2. **Shape:** This is the drawn marker for an entity, placed at the position its current state dictates.
3. **Position:** This is where a shape is drawn — entrance, queue, service or exit in this lesson's bank — changing only at events.
4. **Frame:** This is the picture after one event update, a schematic trace here, never a screenshot.

## Terms used in Proof Animation: playback
<!-- bite: 652351ae-aae0-474a-a854-8a99fc206190 -->

5. **Event-driven update:** This is a position change fired by a simulation event, such as a seizure moving a shape to the service position.
6. **Playback:** This is showing frames in sequence with speed controls and frame stepping, changing no event time.

## The paradigm: events drive shapes
<!-- bite: 7f10f0fe-5f51-4e3d-89d6-11055c6c2455 -->

1. **Events supply times and states:** arrivals, seizures, releases and departures are already computed by the model underneath ([[systems-simulation/11-discrete-event-simulation|lesson 11]], [[systems-simulation/38-arena-2|lesson 38]], [[systems-simulation/41-slx|lesson 41]]–[[systems-simulation/43-extend|lesson 43]]).
2. **Shapes take positions by state:** waiting entities sit at the queue position, served entities at the service position, finished entities leave.
3. **Updates happen only at events:** between events every shape is frozen, however fast playback runs; playback speed ([[systems-simulation/44-animating-simulation-models|lesson 44]]) only changes how quickly frames are shown.
4. **Nothing rendered here is a screenshot:** the frames in this lesson are schematic traces drawn from the asserted numbers, so a reader can verify every position against the event list.

## Worked example 1: four schematic frames of the bank
<!-- bite: 0bdbc43c-97cb-4da9-b2da-f73d9b71f4f4 -->

**Formula.** Position by state from the event trace: start $= \max(\text{arrival}, \text{previous departure})$, departure $=$ start $+$ service.

**Knowns:** arrivals $0$, $3$, $4$ minutes; service $5$ minutes; positions Entrance → Queue → Service → Exit. **Want:** each shape's position at $t = 0$, $3$, $5$, $10 \; = ?$

## Worked example 1 continued: reading the frames
<!-- bite: 20685a97-e8a2-40c9-a729-493d6da78b2b -->

**Put in the values:** departures $5$, $10$, $15$, waits $0$, $2$, $6$.

1. **$t = 0$:** shape 1 at Service (just seized); shapes 2 and 3 outside.
2. **$t = 3$:** shape 1 still at Service; shape 2 appears at Queue.
3. **$t = 5$:** shape 1 exits; shape 2 jumps Queue → Service; shape 3 (arrived $4$) waits at Queue.
4. **$t = 10$:** shape 2 exits; shape 3 at Service.

Each jump sits on an event time. A shape gliding slowly from Queue to Service between $3$ and $5$ would invent positions the calendar never scheduled.

## Seeing worked example 1
<!-- bite: 12c8904e-bdb4-43f4-b7aa-f13f77da6bf6 -->

![Four schematic Proof Animation frames for the bank of lesson 11, labelled schematic traces and not screenshots: shapes move Entrance to Queue to Service to Exit as events fire, with customer 1 at Service at t 0, customer 2 joining the Queue at t 3, customer 2 at Service with customer 3 queued at t 5, and customer 3 at Service at t 10.](images/ss-44-proof-frames.svg)

## Runnable check: customer 2's positions in Python
<!-- bite: a0d04a58-de51-464c-8ab6-1d2eff2b2cd8 -->

Proof Animation itself is not installed here. Instead, the position logic is run in Python, and its output must match the frames above. Save the code as `proof44_check.py` and run `python3 proof44_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: 2b6a0fca-dfb2-4732-82d1-5ba6d0285b1e -->

```python
def hand_sim(arrivals, services):
    rows, free_at = [], None
    for a, s in zip(arrivals, services):
        start = a if free_at is None else max(a, free_at)
        dep = start + s
        rows.append((a, start, dep))
        free_at = dep
    return rows

rows = hand_sim([0, 3, 4], [5, 5, 5])
for t in (0, 3, 5, 10):
    a, start, dep = rows[1]
    place = "outside" if t < a else "Queue location" if t < start else "Service location" if t < dep else "Exit location"
    print(f"t={t}: customer 2 at {place}")
```

## Runnable check continued: what it prints
<!-- bite: f571fb16-2f2a-4b64-b9e6-be70ac23fac3 -->

It prints:

```text
t=0: customer 2 at outside
t=3: customer 2 at Queue location
t=5: customer 2 at Service location
t=10: customer 2 at Exit location
```

Outside, queue, service, exit — customer 2's position jumps at exactly $3$, $5$, $10$, the frames' event times. The check verifies the position logic; it is not Proof Animation and claims nothing about that software.

## Worked example 2: customer 2's position as a step trace
<!-- bite: 281c703d-7d27-45fb-a546-1312cbb8db48 -->

**Formula.** Position index $0$ outside, $1$ queue, $2$ service, $3$ exit, read off the same starts and departures.

**Knowns:** customer 2 arrives $3$, starts $5$, leaves $10$. **Want:** its position at every event boundary $=?$

## Worked example 2 continued: frozen between jumps
<!-- bite: 299de21a-10b9-4034-be9f-44f6b011aad0 -->

**Put in the values:** index $0$ on $[0, 3)$, $1$ on $[3, 5)$, $2$ on $[5, 10)$, $3$ from $10$ on. The trace is flat between events — proof, in one picture, that playback speed cannot create movement the calendar did not schedule: at $5$ simulated minutes per second the flat stretches simply pass faster.

## Seeing worked example 2
<!-- bite: cfc1e574-433d-4d7d-b4ea-8afd2d602b92 -->

![Customer 2 position index over simulation time in the bank trace: outside until minute 3, Queue location from 3 to 5, Service location from 5 to 10, then Exit location; the shape jumps only at events 3, 5 and 10.](images/ss-44-position-trace.svg)

## Worked example 3: what drives the shapes, and at what speed?
<!-- bite: 10d51555-fe64-45db-a93d-332302725e64 -->

**A replay shows $45$ simulated minutes in $15$ seconds. How fast is it, and what does the speed leave alone?**

**What we know:** simulated time $= 45$ minutes, showing time $= 15$ seconds. **What we want:** playback speed $= ?$

$$\begin{aligned}
\text{Playback speed} &= \frac{\text{simulated time}}{\text{showing time}} &&\text{put the values in} \\
&= \frac{45}{15} &&\text{divide} \\
&= \mathbf{3 \text{ simulated minutes per second}}
\end{aligned}$$

Three minutes is $180$ seconds, so this is $180\times$ real speed.

## Worked example 3 continued: faster viewing, same jumps
<!-- bite: 9add9445-ade7-4f5e-99eb-35dece81b2fd -->

Every shape still jumps at its own event time: $3$, $5$ and $10$ minutes in the bank trace. Only the time that we sit and wait between two jumps gets shorter. Changing the playback speed changes the viewer's clock, never the model's.

## Seeing worked example 3
<!-- bite: db3a2676-4ff1-4a9f-b4c5-3aef714026f1 -->

![How Proof Animation-style playback is driven, schematically: simulation events supply the times and states, shape positions update only at those events, and playback frames add speed controls and frame stepping without moving any event earlier or later.](images/ss-44-playback-map.svg)

## Common pitfalls
<!-- bite: b45966e2-e85b-459c-8b11-98d296d3ae89 -->

1. **Claiming a Proof Animation run that never happened.** Proof Animation is not installed in this vault; frames here are labelled schematic traces, and the check is Python.
2. **Gliding shapes between events.** A shape sliding Queue → Service over minutes invents positions; updates jump at seizure events (worked example 2).
3. **Confusing playback speed with model speed.** Worked example 3's $3$ simulated minutes per second changes viewing only; waits in simulation minutes are untouched.
4. **Presenting schematics as screenshots.** Every picture in this lesson says schematic trace, not screenshot — keep that label attached when reusing them.
5. **Animating before the events are verified.** A shape logic written before the trace is checked can picture the wrong move beautifully ([[systems-simulation/44-animating-simulation-models|lesson 44]]'s catch).
6. **Inventing Proof Animation details.** No menu, syntax, file format or version claim is made anywhere in this lesson; only the paradigm is taught.

## Limits: paradigm taught, software not run
<!-- bite: a447b63b-b709-4b0e-82a9-3ca56d929221 -->

- **Proof Animation itself is not run here.** No installation, interface or syntax claim is made; the runnable check is Python position logic, labelled as such.
- **Schematic frames are not evidence.** They picture the asserted trace (worked examples 1–2); correctness still comes from the statistics and checks of [[systems-simulation/34-verification-and-validation-2|lesson 34]]–[[systems-simulation/36-output-analysis|lesson 36]].
- **Speed is presentation.** Playback speeds (worked example 3) must be stated beside any shown animation, or waits are misjudged by the viewing clock.

## Check your understanding
<!-- bite: 5448e029-00bc-4e9d-a7f8-d564cfc47d44 -->

Try each one before you open the answer.

1. <!-- q: mcq id="888ce1a5" -->
   In the paradigm as traced here, when does a shape change position in Proof‑style animation?

   - [ ] Continuously, gliding toward its next location
   - [x] Only at simulation events, jumping to the position the new state dictates
   - [ ] At a fixed frame rate from the playback speed
   - [ ] When the viewer presses step

   <details><summary>Answer</summary>

   Only at events: worked example 2's step trace is flat between $3$, $5$ and $10$, and playback speed above changes viewing only.

   </details>

2. <!-- q: exact id="4b255386" answer="Queue location" accept="queue|Queue" -->
   In the bank trace (arrivals $0$, $3$, $4$; service $5$), where is customer 2's shape at $t = 3$?

   <details><summary>Answer</summary>

   Queue location: it arrives at $3$ while customer 1 is in service until $5$, and the runnable check prints `t=3: customer 2 at Queue location`.

   </details>

3. <!-- q: exact id="0a2cfa21" answer="Service location" accept="service|Service|in service" -->
   Same trace: where is customer 2's shape at $t = 5$?

   <details><summary>Answer</summary>

   Service location: customer 1 departs at $5$ and customer 2 seizes the teller at the same event, jumping Queue → Service.

   </details>

4. <!-- q: gap id="b9c3acd3" answers="events|event" -->
   Shape positions in this paradigm are driven by simulation ___: a shape moves only when one fires.

   <details><summary>Answer</summary>

   Events — arrivals, seizures, releases and departures supply every jump in worked examples 1–2.

   </details>

5. <!-- q: open id="a329d5f1" -->
   This lesson shows four bank frames. A reader calls them "Proof Animation screenshots from the author's run". Correct the record in two sentences.

   <details><summary>Answer</summary>

   Proof Animation is not installed in this vault and was not run; the frames are schematic traces generated from the asserted event numbers (departures $5$, $10$, $15$) and labelled as such. What was run is a small Python check of the position logic, whose printed locations match the frames.

   </details>

## Check your understanding: worked problems
<!-- bite: 0616eefa-32a4-4004-b50e-f73a9bcce13f -->

Trace and sketch first, then type the answer, on each one.

1. <!-- q: exact id="705de4e4" answer="3" -->
   A $45$‑simulation‑minute replay is shown in $15$ wall‑clock seconds. What is the playback speed, in simulated minutes per second?

   <details><summary>Answer</summary>

   **What we know:** simulated time $= 45$ minutes, showing time $= 15$ seconds. **What we want:** playback speed $= ?$

   $$\begin{aligned}
   \text{Playback speed} &= \frac{\text{simulated time}}{\text{showing time}} &&\text{put the values in} \\
   &= \frac{45}{15} &&\text{divide} \\
   &= \mathbf{3 \text{ simulated minutes per second}}
   \end{aligned}$$

   Only the viewing clock changes.

   </details>

2. <!-- q: exact id="3264b7bc" answer="Exit location" accept="exit|Exit" -->
   In the bank trace (arrivals $0$, $3$, $4$; service $5$), where is customer 2's shape at $t = 10$?

   <details><summary>Answer</summary>

   Exit location: it departs at $10$, and the runnable check prints `t=10: customer 2 at Exit location`.

   </details>

3. <!-- q: sketch id="dad7e46c" -->
   Draw three schematic frames (labelled as traces, not screenshots) for the same bank at $t = 0$, $5$, $10$: positions Entrance–Queue–Service–Exit, customer shapes $1$, $2$, $3$ where present.

   <details><summary>Answer</summary>

   ![Answer sketch frames for the bank at t 0, 5 and 10 as schematic traces: customer 1 at Service at t 0; customer 2 at Service with customer 3 at Queue at t 5; customer 3 alone at Service at t 10.](images/ss-44-sketch-answer.svg)

   What to check:
   - $t = 0$: only shape 1, at Service;
   - $t = 5$: shape 2 at Service and shape 3 at Queue, shape 1 gone;
   - $t = 10$: only shape 3, at Service;
   - every change sits on an event time, with no gliding between frames.

   </details>

4. <!-- q: open id="067f457b" -->
   A presenter slows a Proof‑style replay to $0.5$ simulated minutes per second so a $2$‑minute wait "looks long and important". What has actually changed, and what must still be quoted beside the slowed picture?

   <details><summary>Answer</summary>

   Only the viewing clock changed: at $0.5$ simulated minutes per second each simulation minute takes $2$ wall seconds, so the wait occupies $4$ wall seconds of screen time while remaining a $2$‑minute wait in the model. The playback speed must be stated beside the picture, or the audience judges patience by the player rather than the system (worked example 3).

   </details>

## Practice — independent task
<!-- bite: 37ea725c-80c2-4ea8-a3be-c4918de86bb5 -->

Paper‑trace first, then run the check, on new numbers: one server, arrivals at $0$, $2$, $7$ minutes, services $3$, $3$, $2$ minutes, in arrival order.

1. By hand: write entity 2's position (outside / queue / service / exit) at $t = 0$, $2$, $3$, $6$, $9$.
2. In Python: reuse the runnable check's logic with these lists and sample times, printing each position.

**Done when** hand trace and program agree everywhere — entity 2 is outside at $t = 0$, at the queue at $t = 2$, in service at $t = 3$, and out by $t = 6$ — and your four schematic frames carry the words "schematic trace" rather than claiming a screenshot.

## Before moving on
<!-- bite: c2779707-db56-4b66-9181-3441098f8b95 -->

You can read schematic frames against the event trace, compute playback speeds, and say plainly that Proof Animation itself was not run. **Next:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]]: systems that change smoothly, stepped by differential equations.

## Related
<!-- bite: 7dec289a-2112-4bc1-9ea2-782d71469d6d -->

- Previous: [[systems-simulation/45-animation-software|45 — Animation Software]] — integrated, standalone and reports‑only coupling.
- [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]] — frames, speed distortion and verification catches.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 8fde8e7a-f349-47c7-82a7-24420b411f49 -->

Planned from the SSG 529 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — Proof Animation taught honestly at paradigm level (shapes, positions, event‑driven updates, playback), traced on the bank numbers of [[systems-simulation/11-discrete-event-simulation|lesson 11]] and [[systems-simulation/44-animating-simulation-models|lesson 44]] (positions outside → queue at $3$ → service $5$–$10$ → exit), with a runnable Python position check whose printed output is reproduced verbatim and every picture labelled a schematic trace, never a screenshot. Proof Animation itself is not installed or run anywhere in the lesson; that honesty is stated in the lesson, its pitfalls, its limits and a quiz question. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set including a sketch; pitfalls $6$; Practice with a Done‑when trace.
