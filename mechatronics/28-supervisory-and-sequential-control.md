---
id: 4c1126b4-c208-4428-87e9-31f69bbfe82a
---

# Supervisory and Sequential Control

**Sequential control runs a process as a ladder of states — fill, heat, hold, drain — each entered on a sensor condition and each driving outputs, timed by timers and trimmed by a PLC's scan cycle, all under a supervisor that watches the whole sequence.**

[[mechatronics/24-solenoids-and-relays|Lesson 24]]–[[mechatronics/27-designing-an-actuator-system|lesson 27]] built the hands; this lesson is the choreography. A batch process, a washing cycle, a bottling line: each is a sequence of states with entry conditions, dwell times and interlocks, executed by a programmable logic controller (PLC) under a supervisory computer that logs, alarms and intervenes. Everything here is traced on paper — state tables and timing diagrams with teaching numbers — because sequence design is verified exactly this way before anything moves.

## Before you start
<!-- bite: da71c63a-e831-42a1-b8ca-40276e296b4e -->

You should know counters/timers ([[mechatronics/22-counters-and-timers|Counters and Timers]]), actuators ([[mechatronics/24-solenoids-and-relays|Solenoids and Relays]], [[mechatronics/25-hydraulic-and-pneumatic-actuators|Hydraulic and Pneumatic Actuators]]) and Boolean conditions ([[mechatronics/20-karnaugh-maps|Karnaugh Maps and Boolean Minimisation]] — interlocks are Boolean functions of sensor states). You need addition of durations and reading tables.

After this lesson you will be able to:

1. write a process as states, entry conditions and outputs (a state table);
2. trace a sequence on a timing diagram and compute cycle time, including overlaps;
3. explain a PLC scan cycle and a supervisor's role above it.

**Honesty box:** paper sequences only. Timings and thresholds are teaching values; no PLC is programmed or run here, and ladder-diagram instruction lists are intentionally not invented — the state/timing logic is the transferable content.

## What sequential and supervisory control are
<!-- bite: 11a3b13c-7593-47b6-985c-7139bae33260 -->

**Sequential control** divides a process into *states* (fill, heat, hold, drain), each state lasting until its *transition condition* (a sensor reading, a timer expiring) lets the sequence advance, 
## Outputs per state
<!-- bite: 9fd451ea-68e0-4abe-b45f-48cbc7c79ab1 -->

With prescribed *outputs* active in each state (valve open, heater on).

## The supervisor and the PLC
<!-- bite: 077d0603-62a2-4821-99b6-44a22a3d5049 -->

**Supervisory control** sits above: a computer that sets recipes and setpoints, watches the same sensor data from farther away, logs trends, raises alarms, and can pause or override the sequence — while the PLC (programmable logic controller), the rugged real-time executor at the bottom, actually drives valves and heaters through its scan cycle: read inputs, execute logic, write outputs, repeat, thousands of times a second. Three layers, three jobs: supervisor decides *what batch*, PLC decides *what now*, timers and interlocks decide *when exactly*.

## Think of it like this
<!-- bite: 1fe7c627-0617-4894-8c96-f8b642d8c1d6 -->

Think of a washing-machine programme run by a very literal stage manager. “Soak until the drum sensor says full; wash for ten minutes; spin while the lid switch agrees.” Each instruction waits on a condition, not just the clock; the manager also watches the whole show from the booth (supervisor) while stagehands (PLC outputs) move props. A skipped cue — lid open during spin — and the stage manager holds the sequence (interlock) instead of improvising.

**Where the analogy stops working.** A stage manager can judge intent. A PLC knows only its inputs at scan instants and its logic table: a sensor lying mid-state holds or advances the sequence exactly as wired, with no common sense. That literalness is why state tables are written down and traced — the table *is* the judgement, made in advance.

## Terms used in sequential control
<!-- bite: 67295e94-dd7a-4f1b-9686-f064357df9a3 -->

1. **State**: this is one phase of a sequence with defined outputs and a defined exit condition (fill until level-high, then heat).
2. **Transition condition**: this is the sensor/timer Boolean that allows leaving a state. “Level ≥ high” and “timer done” are transition conditions.
3. **Interlock**: this is a safety/permissive condition that must hold for an output or transition: lid closed before spin, level present before heater.
4. **PLC (programmable logic controller)**: this is the rugged industrial controller executing logic cyclically: read inputs → execute program → write outputs → repeat (the scan cycle).
5. **Scan cycle**: this is one pass of read–execute–write. Scan time bounds response latency: an input arriving just after the read waits almost a full scan.

## More terms used in sequential and supervisory control
<!-- bite: 6a235b64-fdf0-48f9-8deb-5904b84290c1 -->

6. **Cycle time**: this is the total time for one full sequence pass, back to the start state. Sequential states add; overlapping states take the later finish (worked examples 1–2).
7. **Supervisor (SCADA-style)**: this is the higher computer setting recipes/setpoints, trending and alarming over the PLC. (SCADA: supervisory control and data acquisition.) The PLC still protects the process scan-by-scan if the supervisor link dies.
8. **State table**: this is the written contract: per state, its outputs, entry/exit conditions and interlocks. Traced before coding, tested after.

## Worked example 1: the state table for a batch tank
<!-- bite: dc5eb66b-1ea6-43f4-b387-f4eba34fa127 -->

A teaching batch: fill a tank, heat its contents, hold, drain. Sensors: level-high (level-high), level-low (level-low), temperature-ok (T-OK from a lesson-9-style sensor). Outputs: fill valve, heater, drain valve, stirrer.

**Formula (the table is the method).** Per state: outputs on, exit condition.

## Worked example 1 continued: the state table
<!-- bite: ac05504c-e801-4fed-87b3-7af816bb2f36 -->

| State | Outputs on | Exit when |
| --- | --- | --- |
| Fill | Fill valve | level-high true |
| Heat | Heater (+ fill valve off) | T-OK true, interlock level-low still true |
| Hold | Stirrer | Timer (10 s teaching) done |
| Drain | Drain valve | level-low false (empty) → back to Fill |

**Put in the values:** the interlock row is the safety content: heater permitted only while level-low true (liquid present) — dry-heating is the classic batch fire. Written here, before any code, the table can be *argued with*: every output has a state, every state has an exit, every exit names its sensor. A state with no exit is a hung process; a heater without the level-low interlock is an incident report.

## Seeing the state diagram
<!-- bite: ebaac2eb-b1ce-4375-aa59-9c6ddc5c4030 -->

![Worked example 1: state diagram Fill to Heat on level high, Heat to Hold on temperature reached, Hold to Drain on timer done, Drain back to Fill on level low](images/logic-seq-state.svg)

## Worked example 2: timing trace and cycle time (sequential)
<!-- bite: 7d0c6e71-b93f-4099-bcb5-ccdf99620b56 -->

**Formula.** Sequential (non-overlapping) cycle time $=$ sum of state durations.

**Knowns:** Fill $20\ \text{s}$, Heat $15\ \text{s}$, Hold $10\ \text{s}$, Drain $8\ \text{s}$. **Want:** cycle time $= ?$

**Put in the values:** $20 + 15 + 10 + 8 = \mathbf{53\ \text{s}}$. The runnable check below prints the same ladder (Fill 0–20, Heat 20–35, Hold 35–45, Drain 45–53). Sequential arithmetic is addition — until overlaps are allowed, which is worked example 3, where addition becomes the slip.

![Worked example 2: state durations fill 20, heat 15, hold 10, drain 8 seconds sum to a 53 second sequential cycle](images/logic-seq-cycle.svg)

## Worked example 3: overlap — cycle time is the later finish, not the sum
<!-- bite: 68796357-1594-4fde-a25d-9ad7e0e7e131 -->

**Formula.** With a permitted overlap, cycle time $=$ (sum of durations) $-$ (overlap), the overlap justified only if the interlock still holds (heater on only once level ≥ 80 %, sensed at $16\ \text{s}$).

**Knowns:** worked example 2's durations; heater starts at $16\ \text{s}$, i.e. $4\ \text{s}$ before fill completes at $20\ \text{s}$. **Want:** cycle time $= ?$

**Put in the values:** $53 - 4 = \mathbf{49\ \text{s}}$. The trace shows it: Heat bar starts at 16 s while Fill still runs to 20 s; Hold still waits for temperature, so nothing else moves earlier. The slip is adding durations blindly after allowing an overlap (reporting 53 s for a 49 s cycle) — or worse, overlapping a pair the interlock forbids (heat before level-low). Overlap is earned by a condition, then subtracted once.

## Seeing worked example 3
<!-- bite: ff29e690-d8ca-4429-a01e-797ca0b61d0c -->

![Worked example 3 timing trace: fill valve 0-20 s, heater from 16 s, hold to 41 s, drain to 49 s, cycle 49 seconds with a 4 second overlap](images/logic-seq-timing.svg)

## Worked example 4: PLC scan latency (a traced bound)
<!-- bite: 4472804f-4b34-4d04-b4a1-d4716d20b2ef -->

**Formula.** Worst-case input-to-output latency $\approx$ one full scan (just missed the read) + execution/write remainder; teaching bound: $\le 2 \times t_{scan}$ for an input sampled asynchronously.

**Knowns:** scan time $10\ \text{ms}$ (teaching). **Want:** worst-case latency bound $= ?$

**Put in the values:** $\le 2 \times 10 = \mathbf{20\ \text{ms}}$. An interlock that must react within $5\ \text{ms}$ cannot ride this PLC's scan alone — it needs hardwired logic or a faster task. Scan arithmetic is the timing budget of sequential control, the same honesty as [[mechatronics/12-designing-a-sensor-system|lesson 12]]'s sampling budget: the controller is itself a sampled system.

## Runnable check
<!-- bite: d6882e4c-6ac8-4d31-957c-91c3d9ad50ad -->

The sequential trace and both cycle times. Save it as `sequence_check.py` and run `python3 sequence_check.py`:

```python
# sequence_check.py — run: python3 sequence_check.py

states = [("Fill", 20), ("Heat", 15), ("Hold", 10), ("Drain", 8)]
t = 0
for name, dur in states:
    print(f"{name}: {t} s to {t + dur} s")
    t += dur
print(f"sequential cycle: {t} s")
print(f"with 4 s heat overlap: {t - 4} s")
```

You should see Fill 0–20, Heat 20–35, Hold 35–45, Drain 45–53, `sequential cycle: 53 s`, and `with 4 s heat overlap: 49 s` — worked examples 2–3 recomputed.

## Common pitfalls and traps
<!-- bite: f7d63871-5f75-490e-bc78-6d8caab70f6d -->

1. **A state with no exit.** Every state needs a condition (sensor or timer) that leaves it, or the sequence hangs forever mid-batch.
2. **Heater without level.** Interlocks are written in the table (level-low before heat), not remembered by the operator. Dry-fire is the textbook incident.
3. **Adding overlapped durations.** Cycle time with overlap is later-finish arithmetic (worked example 3), not a sum.
4. **Overlapping past an interlock.** Starting heat at 80 % level is earned by that sensor condition; starting it at 0 % repeats the incident with a smaller number.
5. **Forgetting scan latency.** A $10\ \text{ms}$ scan cannot promise $5\ \text{ms}$ interlock response. Sampled controllers need sampled-system budgets (worked example 4).
6. **Supervisor in the safety loop.** If the supervisory link dies, the PLC must still hold safe states. Supervision sets recipes and watches; protection stays at the bottom layer.

## Limits: traced sequences, unbuilt plants
<!-- bite: d59870b8-0fa4-4c1a-b1b1-98f151c689e5 -->

- **No PLC was programmed.** Ladder instruction lists, vendor tags and download procedures are deliberately absent (not invented). The state table and timing trace are the portable, testable content — they become ladder logic state by state on real hardware.
- **Teaching timings.** $20/15/10/8\ \text{s}$ and the $10\ \text{ms}$ scan are round teaching values. Real batches add transfer delays, sensor lags ([[mechatronics/09-measuring-temperature|lesson 9]]'s sheathed probes) and valve travel times ([[mechatronics/25-hydraulic-and-pneumatic-actuators|lesson 25]]) to every arrow.
- **Single sequence shown.** Real plants nest sequences (sub-states, faults, restarts). Fault states — timeout with no transition, sensor disagreement — belong in the table from the first draft, a habit this lesson's interlock row begins.
- **Supervisor ≠ safety.** Trends, recipes and alarms live upstairs; interlocks that prevent damage live in the PLC (or hardwired). Layering them wrongly is the classic supervisory design error.

## Check your understanding
<!-- bite: 537ee20e-b503-4e9a-b3b1-c48cb6e833d3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3e9f8205" -->
   What ends a state in sequential control?

   - [x] Its transition condition — a sensor state or a timer expiring
   - [ ] The supervisor pressing a button every time
   - [ ] The PLC scan reaching the end of its program

   <details><summary>Answer</summary>

   The condition written for that state in the table (level-high for Fill, T-OK for Heat…). The scan cycle merely evaluates conditions faster than the process moves.

   </details>

2. <!-- q: gap id="a7a979e6" answers="read;execute;write" -->
   A PLC scan cycle repeats: ___ inputs, ___ its logic, ___ outputs.

   <details><summary>Answer</summary>

   Read, execute, write. Worst-case latency is therefore about a scan or two (worked example 4), never zero.

   </details>

3. <!-- q: mcq id="c961952a" -->
   Fill 20 s, Heat 15 s, Hold 10 s, Drain 8 s run strictly in sequence. Cycle time?

   - [x] $53\ \text{s}$ (durations add)
   - [ ] $20\ \text{s}$ (the longest state)
   - [ ] $8\ \text{s}$ (the last state)

   <details><summary>Answer</summary>

   Sequential cycle time is the sum: $20+15+10+8 = 53\ \text{s}$ (worked example 2). Only a permitted overlap (example 3) subtracts.

   </details>

4. <!-- q: open id="43ad9b49" -->
   The supervisor computer loses its link to the PLC mid-batch. What should still be true, and what must the design have ensured?

   <details><summary>Answer</summary>

   The PLC must keep executing its state table safely scan-by-scan — holding or advancing states on local sensors/timers, interlocks intact — because protection lives at the bottom layer. The design must have made interlocks and transitions local to the PLC, with the supervisor restricted to recipes, setpoints, trending and alarms. A sequence that needs the supervisor to be safe was layered wrongly.

   </details>

5. <!-- q: mcq id="65ddd438" -->
   Heater interlock “level-low must be true” belongs:

   - [x] In the state table/PLC logic, gating the heater output in Heat
   - [ ] Only in the operator manual
   - [ ] Only in the supervisor's trend display

   <details><summary>Answer</summary>

   Interlocks are executable conditions at the layer that drives the output. Manuals and displays inform; the PLC enforces, every scan.

   </details>

## Check your understanding: worked problems
<!-- bite: e6f72bf5-d577-4811-af01-2841887cca22 -->

Fresh numbers, paper sequences.

1. <!-- q: exact id="0f0ed756" answer="49" tolerance="0.01" -->
   Durations are Fill $20\ \text{s}$, Heat $15\ \text{s}$, Hold $10\ \text{s}$, Drain $8\ \text{s}$. A permitted $4\ \text{s}$ overlap (heater starting at 80 % level) is introduced. What is the resulting cycle time, in seconds?

   <details><summary>Answer</summary>

   Sequential sum $= 20 + 15 + 10 + 8 = 53\ \text{s}$; minus the earned overlap: $53 - 4 = \mathbf{49\ \text{s}}$.

   </details>

2. <!-- q: exact id="2db412b1" answer="20" tolerance="0.01" -->
   A PLC scan takes $10\ \text{ms}$. Using the teaching bound of two scans (worked example 4), what worst-case input-to-output latency, in milliseconds, must a safety calculation assume?

   <details><summary>Answer</summary>

   $2 \times 10 = \mathbf{20\ \text{ms}}$.

   </details>

3. <!-- q: exact id="e66bd321" answer="70" tolerance="0.01" -->
   A sequence runs states of $25\ \text{s}$, $20\ \text{s}$, $15\ \text{s}$ and $10\ \text{s}$ strictly in order. What is its cycle time in seconds?

   <details><summary>Answer</summary>

   $25 + 20 + 15 + 10 = \mathbf{70\ \text{s}}$.

   </details>

4. <!-- q: open id="e1425666" -->
   Write the state-table row (outputs + exit + interlock) for a Rinse state that follows Drain in the worked example, refills to level-high, then exits on a $30\ \text{s}$ timer with the drain valve forced closed by interlock. Keep it to table entries, no code.

   <details><summary>Answer</summary>

   Rinse: outputs — fill valve on, drain valve off (forced by interlock: drain permitted only in Drain), heater off. Exit — timer done ($30\ \text{s}$) *and* level-high true; then advance to Fill (or end-of-batch flag to supervisor). Interlock — fill inhibited if level-low was never reached... precisely: entry requires Drain-complete (level-low false seen), so a fresh batch cannot rinse before draining. Any table with outputs, a timed+level exit, and the drain-closed interlock stated earns the marks.

   </details>

## Practice — independent task
<!-- bite: 7876871f-32b7-42cf-a3a9-0dff874a096a -->

Paper sequence only (a simulated trace in the runnable check's style — no PLC is programmed).

1. **Table first.** Write the full state table (outputs, exits, interlocks) for: fill → wash (stirrer 60 s, lid interlock) → rinse (fill to level-high, timer 30 s) → spin (drain open, lid interlock, 45 s) → done.
2. **Trace it.** Using durations Fill 25 s, Wash 60 s, Rinse 30 s, Spin 45 s sequential, compute cycle time; then state which single overlap (earned by which sensor condition) saves the most, and recompute.
3. **Scan audit.** Your lid interlock must react within $15\ \text{ms}$. With a $10\ \text{ms}$ scan, does the PLC alone satisfy it under the two-scan bound? State the fix if not.

**Done when** the table has an exit and interlock per state, cycle arithmetic shows sum-then-overlap explicitly, and the scan audit ends in a pass/fail number against $15\ \text{ms}$.

## Before moving on
<!-- bite: 6fa7f340-6bd6-4583-baf1-0b1bf6e98821 -->

You are done when you can write a state table with exits and interlocks, trace it, compute cycle time with and without a justified overlap, and bound PLC latency — keeping protection at the bottom layer.

Recap: states advance on conditions; sequential cycle $=$ sum, overlapped cycle $=$ sum $-$ earned overlap; PLC scans read–execute–write (latency ≈ up to two scans); supervisor watches and sets recipes, PLC protects.

**Next:** [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]] opens section G, the SSG 515/519 robotics follow-on — the arms these sequenced actuators can now be commanded to move. Its Before needs only [[mechatronics/02-the-five-elements-of-mechatronics|lesson 2]], so it fits straight after this section.

## Related
<!-- bite: 7ff052dc-f1d9-44ff-aecb-14c75782700e -->

- Previous: [[mechatronics/27-designing-an-actuator-system|27 — Designing an Actuator System]] — the sized actuators sequenced here.
- [[mechatronics/22-counters-and-timers|Counters and Timers]]: the timers inside every transition.
- [[mechatronics/20-karnaugh-maps|Karnaugh Maps and Boolean Minimisation]]: interlock conditions as Boolean functions.

## About this lesson
<!-- bite: f9ecb578-17a1-47ab-ba31-3b03abaaee24 -->

**Level:** introductory, tables and addition. It covers supervisory computers, sequences and PLCs — state tables, timing traces, cycle-time arithmetic (sequential and overlapped), scan latency and layering — each traced on paper with a runnable trace check, no PLC programmed or claimed. It is lesson 28, closing section F, before [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]] opens section G.

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (supervisory computers, sequences and PLCs). Teaching timings/thresholds are stated as such; every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`.
