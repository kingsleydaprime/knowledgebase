---
id: a0e26100-0fac-47d6-bb91-5c3d87fd4808
---

# Extend

**Extend (ExtendSim) is a discrete-event simulation environment where you build a model by dragging blocks from a library into a diagram and connecting them.**

## Before you start
<!-- bite: 43f3b8ef-7b20-4487-a31a-45286ad37472 -->

You should have read [[systems-simulation/42-promodel|42 — ProModel]], [[systems-simulation/41-slx|41 — SLX]] and [[systems-simulation/37-arena-1|37 — Arena 1]] for modules and blocks.

After this lesson you will be able to:

1. describe Extend's paradigm: a block library, connected blocks, and hierarchical blocks opened into sub‑blocks;
2. trace this subject's bank through source, queue, server and sink blocks and check the trace in Python;
3. say what hierarchy buys a model, and what this lesson does not claim about running Extend itself.

## What Extend is
<!-- bite: 15a8115f-6dbf-4e39-a898-a996c647d539 -->

ProModel ([[systems-simulation/42-promodel|lesson 42]]) used places and paths. But what if a whole queue were one tile you could open up? Extend goes back to blocks: entities flow from block to block, you set each block's parameters, and the event engine underneath jumps from event to event exactly as in [[systems-simulation/11-discrete-event-simulation|lesson 11]]. A block that recurs in a model — queue plus server is this subject's favourite — can be wrapped as one **hierarchical block** and opened later to reveal its sub‑blocks. This lesson teaches that paradigm and traces it on this subject's own bank numbers. Extend itself is not installed in this vault and is not run here; where a run is needed, a small Python hand‑simulation of the same model is written, run, and matched against the trace, and the lesson says so plainly each time.

## Think of it like this
<!-- bite: 0cfe45c4-5b6d-429c-b00a-fdfa4e35fdcf -->

Think of a modular kitchen built from standard units. Cupboard, cooker and fridge blocks slot together along one wall, and a whole sink‑and‑drain unit is itself a factory‑built module you can unlatch to see its pipes inside. The kitchen works as one line of units, and the interesting plumbing is one opening away.

An Extend model is that kitchen as a diagram: standard blocks along the entity path, and a hierarchical block whose insides you open when the details matter. **Where the analogy stops working.** Kitchen units are fixed sizes, while a hierarchical block's inside is your own queue and server logic with its own parameters — opening it can reveal a design choice, not just plumbing you must accept.

## Terms used in Extend modelling
<!-- bite: fb446e01-e3c2-46e3-9b5b-483393b246de -->

1. **Block library:** This is the palette of ready blocks — sources, queues, servers, sinks and decisions — dragged into diagrams.
2. **Block:** This is one tile in the diagram with connections and parameters, such as a queue block or a server block.
3. **Entity:** This is the moving token flowing block to block, created at a source and counted at a sink.

## Terms used in Extend modelling: hierarchy
<!-- bite: 10528724-8c0d-4a7c-97d9-05248ec8c61f -->

4. **Hierarchical block:** This is one tile whose inside is a whole sub‑diagram, such as Queue+Server containing a queue block feeding a server block.
5. **Server block:** This is the block seizing a resource, delaying for a drawn service time, and releasing it.
6. **Sink block:** This is the exit tile where entities leave and their waiting and service statistics are counted.

## The paradigm: library blocks, connected and nested
<!-- bite: 1a03b350-4d3e-4bb2-bcfc-a28b6998b941 -->

1. **Source blocks create entities** on a pattern, such as exponential arrivals.
2. **Queue blocks hold waiting entities**; **server blocks seize their resource**, delay, and release it — one tile doing what GPSS needed five blocks and Arena one PROCESS to say.
3. **Sink blocks count departures** and their statistics close the model.
4. **Hierarchy wraps recurring structure**: queue+server appears in lessons 11, 16, 26, 39, 41 and 42 of this subject, so it earns one hierarchical tile whose insides are opened, checked, and closed again. The paradigm is Arena's flowchart ([[systems-simulation/37-arena-1|lesson 37]]) drawn from a library, with nesting added.

## Worked example 1: the bank as four blocks
<!-- bite: 3241b9a1-1e0b-4052-8d47-c7662def4385 -->

**Formula.** Start $= \max(\text{arrival}, \text{previous departure})$, departure $=$ start $+$ service, one server block in arrival order.

**Knowns:** arrivals at $0$, $3$, $4$ minutes; service $5$ minutes. **Want:** each entity's block‑to‑block times $=?$

## Worked example 1 continued: through source, queue, server, sink
<!-- bite: baa815a3-c3af-4264-81b7-2787db9b60cd -->

**Put in the values:**

| Entity | Source (arrives) | Leaves queue (starts) | Leaves server/sink | Waited |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 5 | 0 |
| 2 | 3 | 5 | 10 | 2 |
| 3 | 4 | 10 | 15 | 6 |

Entity 1 passes source → queue → server → sink untouched. Entity 2 sits in the queue block $3$ to $5$ while the server block is seized, then is served $5$ to $10$. Entity 3 waits $4$ to $10$. The engine underneath jumps $0 \to 3 \to 4 \to 5 \to 10 \to 15$ exactly as in [[systems-simulation/11-discrete-event-simulation|lesson 11]], [[systems-simulation/41-slx|lesson 41]] and [[systems-simulation/42-promodel|lesson 42]].

## Seeing worked example 1
<!-- bite: add112e7-9f19-4612-b066-98e25aa2f496 -->

![A single-server queue as connected blocks in the Extend paradigm: a source block creates entities, they wait in a queue block, seize the server block resource for a drawn service time and release it, then leave through the sink block where their waiting and service statistics are counted.](images/ss-41-extend-blocks.svg)

![The runnable Python check of the block-model bank trace from minute 0 to 15: customer 1 is served 0 to 5, customer 2 waits 3 to 5 and is served 5 to 10, and customer 3 waits 4 to 10 and is served 10 to 15, the same departures as lessons 11, 41 and 42.](images/ss-41-entity-trace.svg)

## Runnable check: the same blocks in Python
<!-- bite: fbdc2279-63eb-4fe4-a3de-50f75c01b0d5 -->

Extend itself is not installed here. Instead, the identical queue logic is run in Python, and its output must match the table above. Save the code as `extend_bank_check.py` and run `python3 extend_bank_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: b3bc6fea-e3cb-440c-8b04-1d154d415b9b -->

```python
def hand_sim(arrivals, services):
    rows, free_at = [], None
    for a, s in zip(arrivals, services):
        start = a if free_at is None else max(a, free_at)
        dep = start + s
        rows.append((a, start, dep))
        free_at = dep
    return rows

for a, start, dep in hand_sim([0, 3, 4], [5, 5, 5]):
    print(f"arrival {a}: starts {start}, leaves {dep}")
```

## Runnable check continued: what it prints
<!-- bite: e411eadd-08e0-440d-8c3f-0311fa3b6881 -->

It prints:

```text
arrival 0: starts 0, leaves 5
arrival 3: starts 5, leaves 10
arrival 4: starts 10, leaves 15
```

Departures $5$, $10$, $15$ — the block trace's sink times, produced by running code. The check verifies the queue arithmetic of the block model; it claims nothing about Extend's library screens or syntax, which this lesson has not run.

## Worked example 2: opening the Queue+Server tile
<!-- bite: a8ff67ba-031f-49b7-986d-2faf1beb6780 -->

**Setup.** Wrap worked example 1's queue and server blocks into one hierarchical tile, then open it for customer 2.

1. **Closed tile:** source → **Queue+Server** → sink, one tile on the diagram, parameters set once.
2. **Opened tile:** inside sits the queue block feeding the server block (seize, delay, release). Customer 2 enters the tile at minute $3$, waits inside its queue sub‑block until $5$, is served by its server sub‑block until $10$, and exits the tile to the sink.
3. **Closed again:** the outside diagram is unchanged, which is the point — hierarchy organises, it does not alter the arithmetic $5$, $10$, $15$ described above.

## Seeing worked example 2
<!-- bite: 1fa1adb1-b302-492c-a367-609ec33747d7 -->

![A hierarchical block opened up: the Queue+Server block used as one tile on the diagram contains a queue sub-block feeding a server sub-block that seizes a resource, delays and releases, with the entity source outside its entrance and the sink outside its exit.](images/ss-41-hierarchy.svg)

## Worked example 3: the same bank, still 0.8 busy
<!-- bite: 171b64b7-3a40-491c-b213-e21850a7c747 -->

**Formula.** Expected utilisation $=$ mean service $/$ mean inter‑arrival time, whatever tiles or packages draw the model.

**Knowns:** [[systems-simulation/39-arena-3|lesson 39]]'s bank as block parameters: source arrivals with mean gap $5$ minutes, server service mean $4$ minutes. **Want:** the utilisation the sink statistics must show $=?$

## Worked example 3 continued: paradigms differ, arithmetic does not
<!-- bite: a1eab424-1ca9-423a-8a6d-fbe526cb4fdb -->

**Put in the values:** $4/5 = \mathbf{0.8}$ busy, with average wait near [[systems-simulation/39-arena-3|lesson 39]]'s Pollaczek‑Khinchine $8.5$ minutes for that bank. Source‑queue‑server‑sink blocks, SLX blocks and ProModel locations are three drawings of one queue ([[systems-simulation/41-slx|lesson 41]]–[[systems-simulation/42-promodel|lesson 42]]); a correct model in any of them reproduces $0.8$, and [[systems-simulation/34-verification-and-validation-2|lesson 34]]'s checks are how you would know.

## Common pitfalls
<!-- bite: f633e711-d1bd-4e5b-9d4e-1c1667617f68 -->

1. **Claiming an Extend run that never happened.** Extend is not installed in this vault; the honest check is the labelled Python hand‑simulation, as in [[systems-simulation/41-slx|lesson 41]]–[[systems-simulation/42-promodel|lesson 42]].
2. **A hierarchical tile nobody opens.** Wrapping queue+server hides its insides from checking; worked example 2 opens it before trusting it.
3. **Blocks connected without parameters.** Tiles wired together with default means are a drawing, not the bank of worked example 3.
4. **Counting at the server instead of the sink.** Departure statistics belong at the exit tile, after release; stopping the count inside double‑counts waits.
5. **Assuming the library block does your statistics.** Sink and queue counts exist only where statistics were actually collected ([[systems-simulation/36-output-analysis|lesson 36]]).
6. **Inventing library names and versions.** This lesson teaches blocks, hierarchy and traces; it claims no Extend menu, block name or release detail it has not run.

## Limits: what this lesson does not do
<!-- bite: 2659defe-8424-4485-974b-03baacdf283b -->

- **Extend itself is not run here.** No installation, library screen or syntax execution is claimed; the runnable check is Python, labelled as a hand‑simulation of the same logic.
- **Hierarchy is organisation, not validation.** Opening Queue+Server (worked example 2) shows the logic; it does not make the logic match any real system ([[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/35-verification-and-validation-3|lesson 35]]).
- **Library defaults are assumptions.** A server block's default discipline or distribution is a modelling choice to state and check, exactly as GPSS operands and Arena settings were in [[systems-simulation/25-gpss-1|lesson 25]] and [[systems-simulation/39-arena-3|lesson 39]].

## Check your understanding
<!-- bite: 1af8aa65-b1f6-4a48-86e9-d0aafee71986 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fe8090a9" -->
   In the paradigm as traced here, what does opening a hierarchical block reveal?

   - [ ] A faster animation
   - [x] Its inside sub‑blocks, such as a queue feeding a server block, with their connections and parameters
   - [ ] The source code of the whole simulator
   - [ ] A second, unrelated model

   <details><summary>Answer</summary>

   The sub‑diagram inside the tile — worked example 2 opens Queue+Server to find its queue and server sub‑blocks — while the outside of the model is unchanged.

   </details>

2. <!-- q: exact id="cb16027a" answer="0.5" accept="1/2|50%" -->
   A source block creates entities with mean gap $6$ minutes; the server block's mean service is $3$ minutes, one server. What utilisation should the sink statistics show, roughly?

   <details><summary>Answer</summary>

   Formula: utilisation $\approx$ mean service $/$ mean gap $= 3/6 = \mathbf{0.5}$.

   </details>

3. <!-- q: exact id="964f87cc" answer="12" -->
   One server block, in arrival order: arrivals at $2$, $3$, $10$ minutes with services $4$, $4$, $2$ minutes. At what minute does the third entity leave through the sink?

   <details><summary>Answer</summary>

   Entity 1: $2$ to $6$. Entity 2: starts $\max(3, 6) = 6$, leaves $10$. Entity 3: starts $\max(10, 10) = 10$, leaves $10 + 2 = \mathbf{12}$.

   </details>

4. <!-- q: gap id="db210517" answers="hierarchical" -->
   A queue and server wrapped as one tile that opens to reveal its sub‑blocks is a ___ block.

   <details><summary>Answer</summary>

   Hierarchical: one tile outside, a whole sub‑diagram inside, as in worked example 2.

   </details>

5. <!-- q: open id="21887af6" -->
   Why wrap queue+server in a hierarchical block at all, if the insides must be opened to be checked in worked example 2?

   <details><summary>Answer</summary>

   Because the queue is this subject's recurring structure — [[systems-simulation/11-discrete-event-simulation|lesson 11]], [[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]], [[systems-simulation/26-gpss-2|lesson 26]], [[systems-simulation/39-arena-3|lesson 39]], [[systems-simulation/41-slx|lesson 41]] and [[systems-simulation/42-promodel|lesson 42]] all build it — so one checked tile is reused everywhere, briefly closed for readability and opened for verification. Hierarchy organises the drawing and reuses the checked insides; it does not hide them from checking.

   </details>

## Check your understanding: worked problems
<!-- bite: 7847d400-817e-43b9-a68f-dc5794cd074b -->

Trace the blocks first, then compute, on each calculable one.

1. <!-- q: exact id="2682de71" answer="2.4" -->
   A source block in an SLX-style ([[systems-simulation/41-slx|lesson 41]]) or Extend model creates entities with a mean gap of $25$ per hour. What mean gap, in minutes, must its parameter carry?

   <details><summary>Answer</summary>

   Formula: mean gap $= 60/25 = \mathbf{2.4}$ minutes — the parameter every paradigm's source must carry, whatever tile draws it.

   </details>

2. <!-- q: exact id="e66873d8" answer="1" -->
   One server block, in arrival order: arrivals at $0$, $4$, $9$ minutes with services $5$, $2$, $3$ minutes. What is the mean wait in the queue block, in minutes?

   <details><summary>Answer</summary>

   Entity 1: $0$ to $5$, wait $0$. Entity 2: starts $\max(4, 5) = 5$, wait $1$. Entity 3: starts $\max(9, 7) = 9$, wait $0$. Mean wait $= (0 + 1 + 0)/3 = \mathbf{1}$ minute.

   </details>

3. <!-- q: mcq id="406e810c" -->
   A model shows a Queue+Server hierarchical tile, but nobody has opened it since it was built. What is the verification risk?

   - [ ] None; hierarchy guarantees correctness
   - [x] Its insides were never checked against the design, so a wrong sub‑block logic or parameter hides inside a trusted-looking tile
   - [ ] The sink block will count twice
   - [ ] Entities cannot enter hierarchical blocks

   <details><summary>Answer</summary>

   The tile's tidy outside says nothing about its inside: worked example 2 opens it precisely so the queue and server logic can be traced and checked before the tile is trusted closed.

   </details>

4. <!-- q: open id="26af4376" -->
   A teammate says: "Extend was run for this lesson and gave departures $5$, $10$, $15$." Correct the record in two sentences, naming what was actually run and what it does establish.

   <details><summary>Answer</summary>

   Extend is not installed in this vault and was not run; a small Python hand‑simulation of the same block logic was written and run, printing departures $5$, $10$, $15$. That establishes the block trace's arithmetic is executable and consistent across [[systems-simulation/11-discrete-event-simulation|lesson 11]], [[systems-simulation/41-slx|lesson 41]], [[systems-simulation/42-promodel|lesson 42]] and [[systems-simulation/43-extend|lesson 43]], not that any Extend block, library or syntax behaves that way.

   </details>

## Practice — independent task
<!-- bite: 9b298042-8a5f-46cc-a2d9-6768d4fc925b -->

Paper‑trace first, then run the check, on new numbers: source arrivals at $2$, $3$, $10$ minutes, server services $4$, $4$, $2$ minutes, in arrival order.

1. By hand: write each entity's source, queue‑until, server‑until and sink times.
2. In Python: reuse the runnable check's `hand_sim` with these lists and print the departures.

**Done when** your block trace and the program both give sink departures $6$, $10$, $12$ minutes (waits $0$, $3$, $0$), and you can point to the exact arrivals and services lists in the code that produced them — the same lists as your paper trace.

## Before moving on
<!-- bite: 2c98b26f-180b-4176-9dd4-b2428713fe3d -->

You can build a queue from library blocks, open its hierarchy to check it, and say plainly that Extend itself was not run. **Next:** [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]]: why and how a simulation is animated.

## Related
<!-- bite: bd0a12a8-a1df-4f92-ae80-3b66fba03aff -->

- Previous: [[systems-simulation/42-promodel|42 — ProModel]] — locations, entities and resources for the same bank.
- [[systems-simulation/41-slx|41 — SLX]] — entities through blocks, checked in Python.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: c5114974-399d-49ef-ae70-9d7f115119ac -->

Planned from the SSG 517 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — Extend's block‑library and hierarchical‑block paradigm traced on the bank numbers of [[systems-simulation/11-discrete-event-simulation|lesson 11]], [[systems-simulation/41-slx|lesson 41]] and [[systems-simulation/42-promodel|lesson 42]] (departures $5$, $10$, $15$) with a runnable Python hand‑simulation check whose printed output is reproduced verbatim, Queue+Server opened and closed, and the $0.8$ utilisation consistency check from [[systems-simulation/39-arena-3|lesson 39]], each pictured from `scripts/diagrams/systems_simulation.py`. Extend itself is not installed in this vault and is not run anywhere in the lesson; that honesty is stated in the lesson, its pitfalls and its limits. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set; pitfalls $6$; Practice with a Done‑when trace.
