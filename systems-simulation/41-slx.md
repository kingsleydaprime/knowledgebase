---
id: bf2e4ab9-b3ad-4daa-8dd0-e840e2cf8815
---

# SLX

**SLX is a discrete-event simulation language in which entities flow through blocks that queue them, seize resources, delay them and release them, with an event calendar underneath.**

## Before you start
<!-- bite: c3019e14-b77c-4f46-8fe1-46179243dc57 -->

You should have read [[systems-simulation/40-arena-4|40 — Arena 4]] and [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]] for the event calendar this lesson reuses.

After this lesson you will be able to:

1. describe the SLX modelling paradigm: entities, blocks, resources and the event engine;
2. trace this subject's bank queue through an SLX-style model and check the trace in Python;
3. say what SLX adds over hand simulation, and what this lesson does not claim about running SLX itself.

## What SLX is
<!-- bite: 9311a85d-dfc5-43b6-94ae-1b136acab443 -->

[[systems-simulation/37-arena-1|Lesson 37]] to [[systems-simulation/40-arena-4|lesson 40]] built the bank in Arena. But what does the same queue look like in another simulation language? In SLX's Simulink‑integrated form the model is drawn as a block diagram, and its event calendar jumps from event to event exactly as in [[systems-simulation/11-discrete-event-simulation|lesson 11]]. This lesson teaches that paradigm honestly and traces it on this subject's own bank numbers. SLX itself is not installed in this vault and is not run here; where a run is needed, a small Python hand‑simulation of the same model is written, run, and matched against the trace, and the lesson says so plainly each time.

## Think of it like this
<!-- bite: a202f917-6cc0-4464-9fbe-80ce904eb71c -->

Think of a motorway service station drawn as a wiring diagram. Cars enter at one edge, queue at the fuel pumps drawn as boxes, seize a pump for a few minutes, release it, and exit at the far edge. The wires are the cars' paths, the boxes are the stations, and a control clock in the corner jumps to whichever arrival or departure comes next.

An SLX model is that wiring diagram with the cars replaced by entities and the pumps by resources. **Where the analogy stops working.** Inside one pump box a real station hides a second queue for the car wash, while an SLX block's inner logic is whatever statements or sub‑blocks you put there — the diagram's honesty depends on what you hide inside the boxes.

## Terms used in SLX modelling
<!-- bite: c4f08c70-ed25-4eea-b0f3-917b299eb06c -->

1. **Entity:** This is a moving thing in the model, such as a bank customer, created, served and eventually disposed of.
2. **Block:** This is one station in the diagram, such as a source, a queue, a service activity or an exit, each with its own logic.
3. **Resource:** This is a capacity entities compete for, seized for a service activity and released afterwards.
4. **Event calendar:** This is the engine's ordered list of scheduled events, jumped between exactly as in [[systems-simulation/11-discrete-event-simulation|lesson 11]].

## Terms used in SLX modelling: checking
<!-- bite: 367a3322-6b6d-41b1-afe9-4b7cca91dfd4 -->

5. **Animation:** This is the pictorial run of the model, where each entity's picture moves through its states as events fire.
6. **Hand-simulation check:** This is running the same queue logic in plain Python here, because SLX itself is not installed in this vault; it checks the trace, not a claim about SLX's interface.

## The paradigm: entities through blocks
<!-- bite: c01bdd62-a324-4c38-907f-b611eaae6118 -->

The modelling pattern is the one this subject has used all along, stated as a block diagram:

1. **Entities arrive** from source blocks or statements, each carrying attributes such as an arrival time.
2. **Entities queue** for a resource when it is busy; the queue block is where waiting is measured.
3. **Entities seize the resource**, delay for a drawn service time, and release it — the service activity.
4. **Entities leave** through exit blocks, where statistics are collected, while the event calendar jumps from the next scheduled event to the next, one entity at a time.

That is GPSS/H's path ([[systems-simulation/25-gpss-1|lesson 25]]) and Arena's flowchart ([[systems-simulation/37-arena-1|lesson 37]]) in paradigm form. What a block‑diagram language adds is that the whole model is visible as stations and flows before any run, and that the diagram can be animated so each entity's state is seen changing at its events.

## Worked example 1: the bank trace, in SLX paradigm form
<!-- bite: 0f0e7b7f-280d-40ee-863e-8609346b4ca4 -->

**Formula.** The [[systems-simulation/11-discrete-event-simulation|lesson 11]] rule: start $= \max(\text{arrival}, \text{previous departure})$, departure $=$ start $+$ service, one server in arrival order.

**Knowns:** arrivals at $0$, $3$, $4$ minutes; every service $5$ minutes. **Want:** each departure and wait $=?$

## Worked example 1 continued: three customers through the blocks
<!-- bite: 818c05c5-3e9d-4c74-b22f-bda1da4903bd -->

**Put in the values:**

| Customer | Arrives | Seizes (starts) | Leaves | Waited |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 5 | 0 |
| 2 | 3 | 5 | 10 | 2 |
| 3 | 4 | 10 | 15 | 6 |

Block by block: customer 1 flows source → queue (empty) → service → exit with no wait. Customer 2 arrives at $3$ while the resource is seized, so it sits in the queue block until minute $5$. Customer 3 arrives at $4$ into a queue of one and starts at $10$. The calendar jumps $0 \to 3 \to 4 \to 5 \to 10 \to 15$, visiting no other minute.

## Seeing worked example 1
<!-- bite: d484b8cf-b970-451e-bf3b-2dea28852c43 -->

![A discrete-event model in the SLX style drawn as a paradigm diagram: entities arrive, wait in a queue for a resource, seize it for a service activity, release it and leave, while an event calendar schedules event to event jumps exactly as in lesson 11.](images/ss-39-slx-blocks.svg)

![The runnable Python check of the SLX-paradigm bank trace from minute 0 to 15: customer 1 is served 0 to 5, customer 2 waits 3 to 5 and is served 5 to 10, and customer 3 waits 4 to 10 and is served 10 to 15, the same departures as lesson 11.](images/ss-39-event-trace.svg)

## Runnable check: the same model in Python
<!-- bite: 3136ac4b-e1ba-4b09-bdd2-05bca5d44963 -->

SLX itself is not installed here. Instead, the identical queue logic is run in Python, and its output must match the table above. Save the code as `slx_bank_check.py` and run `python3 slx_bank_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: db0d9f2a-b522-4032-92a0-351725f9bf01 -->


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
<!-- bite: 51f09495-016d-4f3a-84aa-9104e655d892 -->

It prints:

```text
arrival 0: starts 0, leaves 5
arrival 3: starts 5, leaves 10
arrival 4: starts 10, leaves 15
```

Departures $5$, $10$, $15$ and waits $0$, $2$, $6$ — the worked example's numbers, produced by running code rather than asserted by hand. That is the pattern every SLX model in this lesson is held to: paradigm traced on paper, numbers checked by an executable model of the same logic.

## Worked example 2: checking the paradigm against lesson 16's formula
<!-- bite: 0c702c37-4df2-4c1b-974d-f45ef4b02c9a -->

**Formula.** For the pharmacy case of [[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]], $\rho = \lambda/\mu$ and $W_q = \rho/(\mu - \lambda)$, with $L_q = \lambda W_q$ as the Little's‑law check.

**Knowns:** $\lambda = 1/6$ per minute, $\mu = 1/3$ per minute. **Want:** $\rho$, $W_q$ and the check $=?$

## Worked example 2 continued: what an SLX run would have to reproduce
<!-- bite: b4ef9f52-13cf-46a2-9b6e-a30d54b49a6e -->

**Put in the values:** $\rho = (1/6)/(1/3) = \mathbf{0.5}$; $W_q = 0.5/(1/3 - 1/6) = 0.5/(1/6) = \mathbf{3}$ minutes; $L_q = (1/6) \times 3 = \mathbf{0.5}$ customers.

An SLX model of this pharmacy, however its blocks are drawn, is verified the same way Arena's was in [[systems-simulation/39-arena-3|lesson 39]]: run it on this case and require utilisation near $0.5$, average wait near $3$ minutes and average queue near $0.5$, within sampling error. The paradigm changes the drawing, never the arithmetic a correct model must reproduce.

## Worked example 3: customer 2's animation states
<!-- bite: 0675b299-1514-4eb8-8967-e46cc7dd3232 -->

**Setup.** Follow only customer 2 of worked example 1, and name what an animation would show at each event.

1. **Minute 3, arrives:** the entity picture enters and joins the queue state — waiting.
2. **Minute 5, seizes:** customer 1 leaves, customer 2's picture moves to the teller — in service.
3. **Minute 10, releases and leaves:** the picture exits, counted in the statistics.

The animation adds eyes, not numbers: every state change sits exactly on a calendar event ($3$, $5$, $10$), so a wrong animation duration is a wrong model, visible at a glance.

## Seeing worked example 3
<!-- bite: 47b3313f-8d0f-4a43-b0c4-39d4c62a9de2 -->

![Animation states for customer 2 in the traced bank: the animation shows the customer entering at minute 3, standing in the queue until minute 5, at the teller in service until minute 10, then leaving, mirroring the event trace step for step.](images/ss-39-animation-states.svg)

## Common pitfalls
<!-- bite: 8492722a-21d3-4798-9c79-2df962eb57d4 -->

1. **Claiming an SLX run that never happened.** This vault does not install SLX; the honest check is the Python hand‑simulation above, labelled as such.
2. **Drawing blocks without the calendar.** Without scheduled events the diagram is a poster, not a model; every seizure and release needs its time on the calendar.
3. **Hiding a second queue inside a block.** A service block that secretly queues entities double‑counts waiting that no queue block measures.
4. **Trusting animation over statistics.** A smooth animation can still carry the wrong service distribution; worked example 2's formula check is the verdict, not the picture.
5. **Changing the numbers between paradigm and check.** The Python check must run the identical arrivals and services as the trace, or matching outputs prove nothing.
6. **Inventing interface details.** Block names, menus and versions differ across SLX forms; this lesson teaches the paradigm and traces numbers, and claims nothing about a screen it has not run.

## Limits: what this lesson does not do
<!-- bite: 7484d1be-f37e-4cf6-8ebf-542d60a14cd6 -->

- **SLX itself is not run here.** No SLX installation, syntax execution or vendor claim is made anywhere in this lesson; the runnable check is Python, labelled as a hand‑simulation of the same logic.
- **The paradigm is deliberately generic.** Source, queue, service and exit blocks teach the modelling pattern shared with GPSS/H and Arena; a real SLX enrolment would open the actual block library and run parameters.
- **Animated plausibility is not validation.** Worked example 3's states must still survive worked example 2's formula check and [[systems-simulation/34-verification-and-validation-2|lesson 34]]'s methods before any SLX model's answers are trusted.

## Check your understanding
<!-- bite: daaa33fc-2d72-4dac-834e-989636be9097 -->

Try each one before you open the answer.

1. <!-- q: mcq id="aa83fb75" -->
   In the SLX paradigm as traced here, what moves the model from one state to the next?

   - [ ] A fixed time step ticking every second of simulated time
   - [x] The event calendar jumping to the next scheduled event, one entity at a time
   - [ ] The animation frame rate
   - [ ] The longest queue in the diagram

   <details><summary>Answer</summary>

   The event calendar: exactly as in [[systems-simulation/11-discrete-event-simulation|lesson 11]], the clock jumps event to event (worked example 1 visited only $0, 3, 4, 5, 10, 15$), and the animation merely pictures those jumps.

   </details>

2. <!-- q: exact id="996bcee9" answer="11" -->
   One server, in arrival order: customers arrive at minutes $1$, $2$ and $9$ with service times $3$, $3$ and $2$ minutes. At what minute does the third customer leave?

   <details><summary>Answer</summary>

   Customer 1: $1$ to $4$. Customer 2: starts at $\max(2, 4) = 4$, leaves $7$. Customer 3: starts at $\max(9, 7) = 9$, leaves $9 + 2 = \mathbf{11}$.

   </details>

3. <!-- q: exact id="5af3a24c" answer="0.5" accept="1/2" -->
   A pharmacy queue has $\lambda = 1/6$ per minute and $\mu = 1/3$ per minute. What utilisation must a correct model of it reproduce?

   <details><summary>Answer</summary>

   Formula: $\rho = \lambda/\mu = (1/6)/(1/3) = \mathbf{0.5}$ — worked example 2's check, which any SLX run of this case would have to match within sampling error.

   </details>

4. <!-- q: gap id="2a2a8df2" answers="waiting;in service;leaves" -->
   In worked example 3's animation, customer 2 is first shown ___ in the queue, then ___ at the teller, and finally ___ at minute $10$.

   <details><summary>Answer</summary>

   Waiting, in service, leaves — each state change pinned to a calendar event at minutes $3$, $5$ and $10$.

   </details>

5. <!-- q: open id="bf1ed25f" -->
   This lesson ran a Python check instead of SLX. What exactly does a matching Python output prove, and what does it still not prove?

   <details><summary>Answer</summary>

   It proves the traced queue logic and numbers are internally consistent and executable: the same arrivals and services give departures $5$, $10$, $15$ by hand and by code. It does not prove anything about SLX itself — no SLX block was executed, no syntax or interface was tested — and it does not validate the model against any real bank, which is [[systems-simulation/34-verification-and-validation-2|lesson 34]]'s work.

   </details>

## Check your understanding: worked problems
<!-- bite: 6aa923e4-eec8-487b-a2bc-1ef9d03a9a11 -->

Trace first, then type the answer, on each calculable one.

1. <!-- q: exact id="1c7ef632" answer="10" -->
   One server, in arrival order: the previous customer leaves at minute $10$; the next arrived at minute $6$. At what minute does the next start service?

   <details><summary>Answer</summary>

   Formula: start $= \max(6, 10) = \mathbf{10}$ minutes. The queue block held them from $6$ to $10$.

   </details>

2. <!-- q: exact id="1e3f093d" answer="1" -->
   One server, in arrival order: arrivals at $2$, $3$, $10$ minutes with service times $4$, $2$, $5$ minutes. What is the mean delay, in minutes?

   <details><summary>Answer</summary>

   Customer 1: $2$ to $6$, delay $0$. Customer 2: starts $\max(3, 6) = 6$, delay $3$. Customer 3: starts $\max(10, 8) = 10$, delay $0$. Mean delay $= (0 + 3 + 0)/3 = \mathbf{1}$ minute.

   </details>

3. <!-- q: mcq id="9b1e28c4" -->
   An animated SLX‑style run looks perfectly smooth, with customers flowing through the bank in an even stream. Why is that not yet evidence the model is right?

   - [ ] Animations are always drawn at the wrong speed
   - [x] Animation shows state changes, not correctness: the drawn service times and arrival pattern could still be wrong, which only checks like worked example 2's formula comparison catch
   - [ ] Smooth flow means the event calendar has stopped
   - [ ] Entities in an animation carry no statistics

   <details><summary>Answer</summary>

   Animation pictures whatever logic and distributions were entered, right or wrong. Validation compares outputs with formulas and real data ([[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/34-verification-and-validation-2|lesson 34]]); a pretty run proves only that it ran.

   </details>

4. <!-- q: open id="45452e5f" -->
   A classmate says: "SLX was run for this lesson and gave departures $5$, $10$, $15$." Correct the record in two sentences, naming what was actually run and what it does establish.

   <details><summary>Answer</summary>

   SLX is not installed in this vault and was not run; a small Python hand‑simulation of the same queue logic was written and run, printing departures $5$, $10$, $15$. That establishes the trace's arithmetic is executable and consistent, not that any SLX block, syntax or interface behaves that way.

   </details>

## Practice — independent task
<!-- bite: 7880a452-56a6-4c9a-8618-00d0b238274b -->

Paper‑trace first, then run the check, on new numbers: one server, arrivals at $0$, $2$, $7$ minutes, services $3$, $3$, $2$ minutes, in arrival order.

1. By hand: write each start, departure and wait, showing the calendar jumps.
2. In Python: reuse the runnable check's `hand_sim` with these lists and print the departures.

**Done when** your hand trace and the program both give departures $3$, $6$, $9$ minutes (waits $0$, $1$, $0$), and you can point to the exact arrivals and services lists in the code that produced them — the same lists as your paper trace.

## Before moving on
<!-- bite: 00553419-116e-43c4-8044-2d5be06290a5 -->

You can describe the SLX paradigm, trace a queue through its blocks, and check the trace with executable code while saying plainly that SLX itself was not run. **Next:** [[systems-simulation/42-promodel|42 — ProModel]]: the same queue traced through locations, entities and resources.

## Related
<!-- bite: c0df760b-8298-4502-bfde-047068b0ed2f -->

- Previous: [[systems-simulation/40-arena-4|40 — Arena 4]] — branching models and Arena's analysers, the last Arena lesson.
- [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]] — the event calendar and hand trace reused here.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: e8b27e99-d015-4096-914f-acc4efb26635 -->

Planned from the SSG 517 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — the SLX paradigm traced on [[systems-simulation/11-discrete-event-simulation|lesson 11]]'s bank numbers (departures $5$, $10$, $15$) with a runnable Python hand‑simulation check whose printed output is reproduced verbatim in the lesson, a lesson‑14 formula consistency check, and an animation‑states trace, each pictured from `scripts/diagrams/systems_simulation.py`. SLX itself is not installed in this vault and is not run anywhere in the lesson; that honesty is stated in the lesson, its pitfalls and its limits. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set; pitfalls $6$; Practice with a Done‑when trace.
