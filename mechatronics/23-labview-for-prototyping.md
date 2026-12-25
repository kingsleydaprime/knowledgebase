---
id: 83cfd0b5-f950-48f5-a517-71fa6e68e92b
---

# LabVIEW for Prototyping

**LabVIEW builds a prototype's measurement and control program as a virtual instrument: a front panel the user sees, wired by dataflow on a block diagram so that each node runs the moment its input data arrives.**

This lesson teaches that idea honestly. LabVIEW itself is **not installed and not required** here: no menus, palettes or screenshots are invented, and no LabVIEW program is claimed to have been run. Instead you trace one small virtual instrument (VI) by hand — data flowing node to node — and then run the *same logic* as a short, verified Python program. What transfers to real LabVIEW work is the dataflow thinking; what does not transfer is button-hunting, which this lesson deliberately does not teach.

## Before you start
<!-- bite: 652e934f-06e1-466a-ac92-b8fc6aa010ec -->

You should know data acquisition's chain ([[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]), conditioning ([[mechatronics/21-analogue-signal-processing|Analogue Signal Processing]]) and counting pulses/timing ([[mechatronics/22-counters-and-timers|Counters and Timers]]). No LabVIEW experience is assumed or needed.

After this lesson you will be able to:

1. explain a VI's two faces — front panel and block diagram — and what each is for;
2. trace dataflow execution node by node, including a loop accumulating a running average;
3. state what a Python equivalent does and does not prove about a LabVIEW program.

**Honesty box:** LabVIEW is not installed in this course environment and nothing here requires it. The Python check below is an equivalent of the *logic* (read, accumulate, average, stop), run and verified; it is not a LabVIEW program and makes no claim about any LabVIEW UI.

## What a virtual instrument is
<!-- bite: 57479fac-3bf8-4a98-8439-de55ba4e0c6f -->

A traditional instrument is knobs glued to a box. A **virtual instrument (VI)** separates the two: the **front panel** is the user-facing surface — controls a person sets (a target temperature dial) and indicators that show results (a computed average) — while the **block diagram** behind it is the program, drawn as nodes joined by wires. 
## Two faces, one instrument
<!-- bite: 7d1643b9-16a5-4e59-9bdb-95fc622f5e1c -->

The front panel is what the prototype's operator sees; the block diagram is how measurement and control happen. Building a prototype in LabVIEW means wiring the second so the first behaves like the instrument you wanted.

## Dataflow: nodes wait for data
<!-- bite: 3911d24c-1c26-432d-bfde-fc2b57aa3de2 -->

The execution model is the idea to carry away: **dataflow**. A node (a function block on the diagram) does not run because the program reached its line; it runs when data has arrived on *all* its input wires. Execution order therefore follows data dependencies, not the order you happen to read the diagram. Loops repeat their nodes while their stop condition is unmet, carrying values from one iteration to the next — exactly the running-average loop traced below.

## Think of it like this
<!-- bite: 975bd76c-9605-4161-bc92-52ef6489cc95 -->

Think of a kitchen recipe laid out as stations instead of steps. The chopping station cannot start until onions arrive on its counter; the pan station waits for both chopped onion *and* oil; the serving station waits for the pan. Stations run in parallel wherever their ingredients allow, and the cook (you, reading a step list) would do it in a different order entirely. Dataflow wiring is the station layout; each node is a station that starts when its ingredients (wires) have arrived.

**Where the analogy stops working.** Ingredients are consumed once. Wires in a VI can fan out — one sensor reading can feed an average, a chart and a comparison at once — and loop-carried wires deliberately feed one iteration's result into the next. Dataflow with feedback wires is richer than a one-pass kitchen line.

## Terms used in LabVIEW prototyping
<!-- bite: e7964a3c-b841-41fe-9bf5-fe22566c72bd -->

1. **Virtual instrument (VI)**: this is a LabVIEW program unit that behaves like an instrument: inputs from its front-panel controls, outputs to its indicators, wired logic behind.
2. **Front panel**: this is the user-facing surface of a VI: controls (set by the user) and indicators (displaying results). It is the instrument face, not the program.
3. **Block diagram**: this is the program surface: nodes and wires implementing the measurement/control logic behind the front panel.
4. **Node**: this is a block on the block diagram — a function, structure or sub-VI — that executes when data arrives on all its input wires.
5. **Wire**: this is a data path between nodes. Data travels along wires; a fan-out wire copies the same value to several nodes.

## More terms used in prototyping with VIs
<!-- bite: f7abd53c-3d54-49d2-80da-e09d84f1eac3 -->

6. **Dataflow execution**: this is the rule that a node runs once all its inputs have data, in dependency order — not top-to-bottom reading order.
7. **Loop (iteration)**: this is a structure that repeats its enclosed nodes while a stop condition is unmet, carrying values between iterations on loop-carried wires.
8. **Running average**: this is the accumulated sum divided by the count so far, updated each iteration — the traced example below.

## Worked example 1: reading the wiring (dataflow, traced)
<!-- bite: 19a51fcc-a5b3-40a3-ba8d-ed78937ee2cf -->

The VI: a front-panel target (a temperature), a loop that reads a sensor each iteration, averages the readings so far, compares, and shows the average on an indicator.

**Trace it node by node.** (1) The loop's read node waits for the loop to iterate, then takes the newest sensor value. (2) The averaging node cannot run until it holds *both* the new reading and the running total carried from the previous iteration — dataflow, not line order, is what releases it. (3) The compare node waits for the new average. (4) The indicator displays whenever its wire delivers. If the sensor read were slow, every downstream node waits with it; nothing downstream can “run ahead” on stale data, because a node with a missing input simply has not executed yet. That waiting is the whole execution model in one sentence.

## Seeing worked example 1
<!-- bite: a283fc1c-03ed-4b5d-8891-069867e5546c -->

![Worked example 1: dataflow wiring from front panel target through a loop read node, an averaging and compare node, to an indicator; each node runs when its input data arrives](images/logic-vi-block.svg)

## Worked example 2: trace the loop, iteration by iteration
<!-- bite: 27fad1bc-5b54-428c-9539-83b37b9809ad -->

**Formula.** Running average after $k$ readings: $\text{average}_k = (\text{sum of readings})/k$, updated each iteration.

**Knowns:** readings $24, 25, 26, 27, 28\ ^\circ\text{C}$; stop after 5 readings. **Want:** the average shown after each iteration $= ?$

## Worked example 2 continued: the trace table
<!-- bite: f5025355-98bc-4936-b9a9-9a41628be349 -->

**Put in the values:**

| Iteration | Reading | Running sum | Average shown |
| --- | --- | --- | --- |
| 1 | 24 | 24 | 24.0 |
| 2 | 25 | 49 | 24.5 |
| 3 | 26 | 75 | 25.0 |
| 4 | 27 | 102 | 25.5 |
| 5 | 28 | 130 | **26.0** |

The loop-carried wires are the sum and the count: each iteration adds the new reading, divides, displays, and carries both forward. At iteration 5 the stop condition (count reached 5) ends the loop with $26.0\ ^\circ\text{C}$ displayed. Hand-tracing is not busywork: it is how you predict a VI before trusting it on hardware.

## Seeing worked example 2
<!-- bite: 5fe85e1e-e940-4405-8528-a20564781fba -->

![Worked example 2: running average traced over five readings, 24, 24.5, 25, 25.5, 26.0 degrees, stopping at the fifth iteration](images/logic-vi-trace.svg)

## Worked example 3: the same logic in Python (run and verified)
<!-- bite: e9b9da68-db2f-49b8-94b6-f03a21ec0850 -->

**Formula.** Same loop, same arithmetic: accumulate, divide by count, repeat 5 times.

**Knowns:** the same five readings. **Want:** final average $= ?$

**Put in the values:** $(24 + 25 + 26 + 27 + 28)/5 = 130/5 = \mathbf{26.0\ ^\circ\text{C}}$, matching the trace. The Python below is the lesson's checkable equivalent: it proves the *logic values*, and proves nothing about LabVIEW itself — no VI was built, opened or run for this lesson.

![Worked example 3: the Python equivalent computes the same final average, 26.0 degrees, with no LabVIEW installed or required](images/logic-vi-python.svg)

## Runnable check
<!-- bite: f50ad236-9d74-42b5-9ae3-799b4c716387 -->

The equivalent program — plain Python, run it with `python3 vi_equivalent.py`:

```python
# vi_equivalent.py — run: python3 vi_equivalent.py
# Plain-Python equivalent of the lesson's dataflow loop. LabVIEW is not used.

readings = [24.0, 25.0, 26.0, 27.0, 28.0]
total = 0.0
for i, reading in enumerate(readings, start=1):
    total += reading
    average = total / i
    print(f"read {i}: {reading:.1f} deg, running average {average:.1f} deg")
print(f"final average: {total / len(readings):.1f} deg")
```

You should see five `read … running average …` lines matching worked example 2's table exactly, then `final average: 26.0 deg`. If your trace and this output ever disagreed, the trace — or the program — would be wrong in a findable way. That is the discipline dataflow prototyping inherits from hand calculation.

## Common pitfalls and traps
<!-- bite: fdfede02-341d-4b41-8619-549fa3f146f3 -->

1. **Reading a block diagram top-to-bottom.** Execution follows wires (dependencies), not visual order. The averaging node runs when its inputs arrive, wherever it sits on the page.
2. **Forgetting loop-carried state.** Sum and count must be carried between iterations; recomputing from scratch each pass (or not carrying) breaks the running average silently.
3. **Confusing front panel with program.** Controls/indicators are the instrument face. Changing a front-panel value changes data, not logic.
4. **Claiming LabVIEW was run when it was not.** This lesson's honesty rule: Python equivalent ≠ LabVIEW execution. Say which one you actually ran.
5. **Stopping on time instead of data.** “Run 5 iterations” and “run until the average crosses target” are different stop conditions with different traces. State yours.
6. **Unbounded loops in prototypes.** A while-style loop with no reachable stop condition hangs the prototype. Every loop needs a stop its data can actually reach.

## Limits: what this lesson does not teach
<!-- bite: 5ec9df29-866b-4b7d-bd60-da57ce2d0558 -->

- **No LabVIEW UI is taught.** Palettes, menus, property dialogs and project windows are deliberately absent: they were not used, and inventing click-paths would teach falsehoods. On a machine with LabVIEW, the dataflow traced here is the transferable part.
- **The Python equivalent proves logic values only.** It shares the loop arithmetic; it says nothing about LabVIEW compilation, VI server behaviour, or hardware drivers (a real read node talks to DAQ hardware whose timing this lesson does not model).
- **Sampled readings, assumed clean.** The trace treats the five sensor values as given. Real acquisition adds the conditioning, counting and timing realities of [[mechatronics/21-analogue-signal-processing|lesson 21]]–[[mechatronics/22-counters-and-timers|lesson 22]] before data may flow anywhere.
- **Prototyping speed has a price.** Graphical dataflow is superb for instrument prototypes and slower to scale into large software systems; [[mechatronics/28-supervisory-and-sequential-control|lesson 28]]'s supervisory layer is where that trade-off lives.

## Check your understanding
<!-- bite: 52cc6379-b6f6-43f9-9870-4545f8fa6dce -->

Try each one before you open the answer.

1. <!-- q: mcq id="149912bc" -->
   In dataflow execution, when does a node run?

   - [x] When data has arrived on all its input wires
   - [ ] When the program counter reaches its line, reading top to bottom
   - [ ] When the front panel is redrawn

   <details><summary>Answer</summary>

   Data arrival releases the node. Visual position on the diagram does not dictate order; dependencies do — which is why downstream nodes wait for slow sensor reads.

   </details>

2. <!-- q: gap id="7eef68ad" answers="front panel;block diagram" -->
   The user-facing controls and indicators live on the ___, while the wired logic lives on the ___.

   <details><summary>Answer</summary>

   Front panel, then block diagram. The first is the instrument face; the second is the program.

   </details>

3. <!-- q: mcq id="947fc33d" -->
   A VI loop averages readings but the displayed average never changes after iteration 1. Most likely cause in dataflow terms?

   - [x] The running sum/count are not carried between iterations, so each pass restarts from the single new reading
   - [ ] The front panel is the wrong colour
   - [ ] Dataflow cannot do loops

   <details><summary>Answer</summary>

   Without loop-carried sum and count wires, every iteration averages only its own reading. State must travel the loop boundary explicitly.

   </details>

4. <!-- q: open id="990b42b7" -->
   A colleague says: “The Python ran and printed 26.0, so the LabVIEW prototype is verified.” What is right and what is wrong in that sentence?

   <details><summary>Answer</summary>

   Right: the shared loop logic (accumulate, average, stop at 5) is verified, values included. Wrong: no LabVIEW program was built or executed — the Python proves nothing about VI wiring, front-panel behaviour or hardware interfacing. The honest claim is “the algorithm is verified; the VI remains to be built and run on a LabVIEW machine.”

   </details>

5. <!-- q: mcq id="5607fa62" -->
   Why does a downstream compare node “wait” instead of acting on last iteration’s average?

   - [x] It has no data for this iteration until the averaging node executes; nodes without complete inputs do not run
   - [ ] LabVIEW sleeps nodes deliberately
   - [ ] The wire is broken

   <details><summary>Answer</summary>

   Dataflow: incomplete inputs, no execution. That waiting is a feature — it is what keeps every displayed value consistent with the current iteration’s data.

   </details>

## Check your understanding: worked problems
<!-- bite: fef69458-8d2b-45b0-b5d4-4163d4298dc6 -->

Fresh numbers, same loop logic.

1. <!-- q: exact id="b81251f8" answer="22.5" tolerance="0.01" -->
   A loop reads $18, 21, 24, 27\ ^\circ\text{C}$ and stops after 4 readings. What running average does it display at the end, in degrees Celsius?

   <details><summary>Answer</summary>

   $(18 + 21 + 24 + 27)/4 = 90/4 = \mathbf{22.5\ ^\circ\text{C}}$.

   </details>

2. <!-- q: exact id="32087c52" answer="40" tolerance="0.01" -->
   A dataflow loop samples a sensor at $20\ \text{Hz}$ for $2\ \text{s}$. How many iterations (samples) does it execute?

   <details><summary>Answer</summary>

   $20 \times 2 = \mathbf{40}$ iterations — the loop-carried count reaches 40, where the stop condition fires.

   </details>

3. <!-- q: exact id="e1d200a4" answer="15" tolerance="0.01" -->
   Readings arrive $10, 20, 15\ ^\circ\text{C}$. What is the running average after the third reading, in degrees Celsius?

   <details><summary>Answer</summary>

   $(10 + 20 + 15)/3 = 45/3 = \mathbf{15\ ^\circ\text{C}}$.

   </details>

4. <!-- q: open id="869656f6" -->
   Trace, in words, which nodes execute in iteration 3 of worked example 2 and what data each is waiting for. Why can the indicator not show iteration 3’s average before the read node finishes?

   <details><summary>Answer</summary>

   Read node executes first (new sensor value $26$); the averaging node then has both its inputs (new reading + carried sum $49$ from iteration 2) and produces average $25.0$; compare and indicator follow. The indicator's wire is fed by the averaging node, which has no iteration-3 data until the read completes — dataflow forbids displaying a value whose producer has not run.

   </details>

## Practice — independent task
<!-- bite: 30ffca6f-c08c-4578-90c9-ad6897553f53 -->

Simulated only — no LabVIEW is installed or required, and no hardware is read.

1. **Trace it first.** A loop reads $30, 28, 26, 24\ ^\circ\text{C}$ and stops after 4. Tabulate the running average after each iteration by hand, before running anything.
2. **Run the equivalent.** Adapt `vi_equivalent.py` (copy its structure) to those four readings. Your printed averages must match your table line for line; if they do not, find which is wrong before touching the code.
3. **Change the stop.** Modify the equivalent to stop when the running average first reaches $27\ ^\circ\text{C}$ or above, using readings $24, 26, 28, 30, 32$. State how many iterations execute and the final average.

**Done when** the hand trace and the program output agree exactly, the stop-condition change is stated as a condition (not just “it stopped”), and your write-up says plainly that Python — not LabVIEW — was run.

## Before moving on
<!-- bite: 3a58d0f6-56a3-4dd9-907e-5438c7b57c0f -->

You are done when you can trace a VI's dataflow node by node, predict a loop's running state iteration by iteration, and state precisely what a Python equivalent does and does not verify.

Recap: front panel = instrument face; block diagram = wired logic; nodes run when input data arrives; loops carry state across iterations; hand-trace first, then run the equivalent.

**Next:** [[mechatronics/24-solenoids-and-relays|Solenoids and Relays]] leaves software for the electromagnetic muscle: coils that pull, and contacts that switch, with the current and force arithmetic that sizes them.

## Related
<!-- bite: 503cabf7-2ae6-4241-90ed-8a9b2a7e6338 -->

- Previous: [[mechatronics/22-counters-and-timers|22 — Counters and Timers]] — the counting and timing a VI loop relies on.
- [[mechatronics/05-sensors-and-transducers|Sensors and Transducers]]: the acquisition chain a VI front panel completes.
- [[mechatronics/28-supervisory-and-sequential-control|Supervisory and Sequential Control]]: where prototype VIs meet supervisory control.

## About this lesson
<!-- bite: 4ad60f8e-9398-4c3b-85f4-c03088300f53 -->

**Level:** introductory (no LabVIEW assumed or installed). It covers the virtual-instrument idea, front panel vs block diagram, dataflow execution and loop state — taught by hand traces plus a verified Python equivalent, with LabVIEW's absence stated plainly throughout and no UI invented. It is in section F, after [[mechatronics/22-counters-and-timers|Counters and Timers]].

**Source:** planned from the SSG 415 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (building a mechatronic prototype's measurement and control in LabVIEW). Every pictured number is asserted in `scripts/diagrams/mechatronics_logic.py`; the Python equivalent in the lesson was extracted and run, output matching the traced table.
