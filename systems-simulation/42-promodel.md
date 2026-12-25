---
id: dec4d5c0-1bec-41f8-9b06-7e74dde51fa2
---

# ProModel

**ProModel is a discrete-event simulation package built around places and paths: entities move between locations along paths and seize resources while they are processed.**

## Before you start
<!-- bite: 9c95d435-dd0e-4380-bd65-098c2677af7b -->

You should have read [[systems-simulation/41-slx|41 — SLX]] and [[systems-simulation/25-gpss-1|25 — GPSS/H 1]] for transactions, facilities and storages.

After this lesson you will be able to:

1. describe ProModel's paradigm: locations, entities, resources and entity paths;
2. trace this subject's bank through locations and check the trace in Python;
3. say what importing input data and exporting output reports means for input and output analysis.

## What ProModel is
<!-- bite: 13ce818b-578a-458e-9963-b425230b5701 -->

SLX ([[systems-simulation/41-slx|lesson 41]]) drew the model as a block diagram. But what if the model were a map of places instead? In ProModel you define **locations** (places in the system), **entities** (things that move), **resources** (capacities entities seize while being processed), and the **paths** entities follow between locations; processing at a location then seizes resources for drawn times while the event calendar underneath jumps exactly as in [[systems-simulation/11-discrete-event-simulation|lesson 11]]. This lesson teaches that paradigm and traces it on this subject's own bank numbers. ProModel itself is not installed in this vault and is not run here; where a run is needed, a small Python hand‑simulation of the same model is written, run, and matched against the trace, and the lesson says so plainly each time.

## Think of it like this
<!-- bite: 9b769a72-014b-496d-a552-e6abe29af875 -->

Think of a hospital drawn as a floor plan. A patient enters at reception, waits in the waiting‑room chairs, is called into a consulting room, sees the doctor, and leaves by the exit — every stage is a place, and the patient is a token walking the plan from room to room. Staff and rooms are resources that must be free before the next step can start.

A ProModel model is that floor plan with clocks: locations are rooms, entities are patients, resources are what must be seized, and paths are the corridors. **Where the analogy stops working.** A real floor plan's rooms sit still while patients walk, but in the model an entity's processing at a location *is* time passing — seizing the doctor for a drawn consultation time is an event on the calendar, not a walk across a room.

## Terms used in ProModel
<!-- bite: 2310d28c-70ea-427f-a66f-5bd7a0f93a9e -->

1. **Location:** This is a place in the model, such as an entrance, a queue area, a service desk or an exit.
2. **Entity:** This is a moving thing following a path between locations, such as a bank customer.
3. **Resource:** This is a capacity seized while an entity is processed, such as the teller, counted busy during the seizure.

## Terms used in ProModel: paths and data
<!-- bite: 37b8a7d5-e6ff-4638-8314-63b32db20243 -->

4. **Path:** This is the route an entity follows from location to location, in order, through its processing steps.
5. **Import:** This is bringing input data tables, such as arrival and service‑time lists, into the model.
6. **Export:** This is writing the output report out of the model — waits, utilisation, queue lengths — for analysis as in [[systems-simulation/36-output-analysis|lesson 36]].

## The paradigm: places, paths and seized resources
<!-- bite: ea4e83db-2cce-46ca-b5a9-de25788f8e98 -->

1. **Define locations** for every place an entity can be: source, queue, service, exit.
2. **Define entities and their paths** through those locations in order, with the processing each location performs.
3. **Seize resources** during processing and release them afterwards; an entity that cannot seize waits at its location.
4. **Import the input data** (arrival patterns, service expressions) and **export the output report** afterwards. The locations map is Arena's flowchart ([[systems-simulation/37-arena-1|lesson 37]]) redrawn as places: CREATE is the entrance location, PROCESS the service location, DISPOSE the exit, and the queue is a location of its own rather than a module's insides.

## Worked example 1: the bank as four locations
<!-- bite: b7fe1bbe-1a03-4df8-900c-67124193fc4d -->

**Formula.** Attendance at the service location starts at the later of arrival and the previous departure: start $= \max(\text{arrival}, \text{previous departure})$, departure $=$ start $+$ service.

**Knowns:** arrivals at $0$, $3$, $4$ minutes; service $5$ minutes at the single service location. **Want:** each entity's location times and departure $=?$

## Worked example 1 continued: three entities walk the plan
<!-- bite: cb5a5c30-78fe-45c7-aa4c-1c618b2abc96 -->

**Put in the values:**

| Entity | Entrance (arrives) | Queue location until | Service location until | Exit |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 5 | 5 |
| 2 | 3 | 5 | 10 | 10 |
| 3 | 4 | 10 | 15 | 15 |

Entity 1 walks entrance → service → exit with no queue time. Entity 2 waits at the queue location from $3$ to $5$ because the teller resource is seized, then is processed $5$ to $10$. Entity 3 waits $4$ to $10$. The calendar underneath jumps $0 \to 3 \to 4 \to 5 \to 10 \to 15$, as in [[systems-simulation/11-discrete-event-simulation|lesson 11]] and [[systems-simulation/41-slx|lesson 41]].

## Seeing worked example 1
<!-- bite: 284f4dab-5b5b-4f20-a48f-686d8e3b88ff -->

![A ProModel-paradigm service system as locations connected by entity paths: an entity arrives at the entrance location, waits at the queue location, is processed at the service location seizing the teller resource, and leaves at the exit location where its waiting and service statistics are counted.](images/ss-40-locations.svg)

## Runnable check: the same locations in Python
<!-- bite: 801ae7a1-0858-434a-a4dc-b960c17ca310 -->

ProModel itself is not installed here. Instead, the identical queue logic is run in Python, and its output must match the table above. Save the code as `promodel_bank_check.py` and run `python3 promodel_bank_check.py`; the code is the next bite, its output the one after.

## Runnable check continued: the code
<!-- bite: 246cc925-35c2-4c04-b72d-040ccab55745 -->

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
<!-- bite: de3fb2f8-f42c-4e8c-8aed-31d462010f9a -->

It prints:

```text
arrival 0: starts 0, leaves 5
arrival 3: starts 5, leaves 10
arrival 4: starts 10, leaves 15
```

Departures $5$, $10$, $15$ — the location trace's exit times, produced by running code. The check verifies the queue arithmetic of the locations model; it says nothing about ProModel's own screens or syntax, which this lesson does not claim.

## Worked example 2: importing lesson 39's bank, exporting its check
<!-- bite: aaa863c7-1e7a-4273-ad2a-bcf68183d6a5 -->

**Formula.** Expected utilisation $=$ mean service $/$ mean inter‑arrival time, the input the import step carries.

**Knowns:** the Arena bank of [[systems-simulation/39-arena-3|lesson 39]] as input data: arrivals with mean gap $5$ minutes (EXPO(5)‑style), service NORM$(4, 1)$ with mean $4$. **Want:** the utilisation the exported report must show $=?$

## Worked example 2 continued: 0.8 busy, whichever paradigm
<!-- bite: 48c41af6-8ed5-45dd-ad8e-d251060bbe46 -->

**Put in the values:** $4/5 = \mathbf{0.8}$. Imported as arrival and service data into the locations model, the exported report's teller utilisation should sit near $0.8$ within its half‑width, and its average wait near the Pollaczek‑Khinchine $8.5$ minutes of [[systems-simulation/39-arena-3|lesson 39]]. Import and export are where [[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/36-output-analysis|lesson 36]] meet the package: distributions in, an analysed report out.

## Seeing worked example 2
<!-- bite: 36f65637-14e1-4021-9a93-982d18d020c6 -->

![Importing and exporting around a ProModel-paradigm model: input data tables for arrivals and service times are imported into the locations-entities-resources model, and the output report of waiting times, utilisation and queue lengths is exported for analysis in the style of lesson 36.](images/ss-40-import-export.svg)

## Worked example 3: one entity's route, location by location
<!-- bite: e25feb05-1a71-4479-acce-c82d4a3fb9d2 -->

**Setup.** Follow only entity 2 of worked example 1 along its path.

1. **Entrance at minute $3$:** the entity is created and moves to the queue location.
2. **Queue location until minute $5$:** the teller resource is seized by entity 1, so entity 2 waits — its waiting statistic accrues here.
3. **Service location, minutes $5$ to $10$:** it seizes the teller, is processed for $5$ minutes, releases, and moves to the exit location, counted at $10$.

## Seeing worked example 3
<!-- bite: 59131a74-c755-41b1-9881-44eaa5f8a997 -->

![One entity route through the ProModel locations in the traced bank: customer 2 enters at the entrance location at minute 3, waits at the queue location until minute 5, is processed at the service location with the teller seized until minute 10, and leaves at the exit location.](images/ss-40-entity-route.svg)

## Common pitfalls
<!-- bite: b8057b7d-5db2-44c6-b1b5-a7ba51756289 -->

1. **Claiming a ProModel run that never happened.** ProModel is not installed in this vault; the honest check is the labelled Python hand‑simulation, as in [[systems-simulation/41-slx|lesson 41]].
2. **Locations without paths.** Places entities never travel between do nothing; every location needs its incoming and outgoing path steps.
3. **Processing without seizing.** An entity processed at a location while its resource is busy elsewhere double‑books the teller; the seizure is the processing's gate.
4. **Importing outputs as inputs.** Waiting times are exported performance data, not importable arrival data ([[systems-simulation/28-model-building-2|lesson 28]]'s rule), however the tables are named.
5. **Reading the floor plan as the run.** Locations show where entities may be; the calendar underneath decides when they move (worked example 1).
6. **Inventing screens and syntax.** This lesson teaches the locations‑entities‑resources paradigm and traces numbers; it claims no ProModel menu, statement or version detail it has not run.

## Limits: what this lesson does not do
<!-- bite: 1ccf48c4-a392-4a12-967d-84fc8d65e747 -->

- **ProModel itself is not run here.** No installation, interface or syntax claim is made; the runnable check is Python, labelled as a hand‑simulation of the same logic.
- **The trace is deterministic.** Worked example 1's lists stand in for drawn arrival and service times; a real model imports distributions (worked example 2) and many replications ([[systems-simulation/36-output-analysis|lesson 36]]).
- **Import/export does not validate.** Exporting a report near $0.8$ utilisation (worked example 2) is one check among [[systems-simulation/34-verification-and-validation-2|lesson 34]]'s methods, not a certificate for other purposes ([[systems-simulation/35-verification-and-validation-3|lesson 35]]).

## Check your understanding
<!-- bite: 878bd6a7-1621-4942-943f-83e48c4ac7a3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="67052561" -->
   In the paradigm as traced here, what is a location?

   - [ ] A random-number stream
   - [x] A place in the system an entity occupies, such as the queue or the service desk
   - [ ] The total simulation clock
   - [ ] A capacity seized during processing

   <details><summary>Answer</summary>

   A place: entrance, queue, service and exit locations are where entities are, while resources are the capacities seized at them during processing.

   </details>

2. <!-- q: exact id="3b2b49a6" answer="0.8" accept="4/5|80%" -->
   A bank model imports arrivals with mean gap $5$ minutes and service with mean $4$ minutes, one teller. What utilisation should its exported report show, roughly?

   <details><summary>Answer</summary>

   Formula: utilisation $\approx$ mean service $/$ mean gap $= 4/5 = \mathbf{0.8}$ — worked example 2's check against [[systems-simulation/39-arena-3|lesson 39]].

   </details>

3. <!-- q: exact id="b7beba17" answer="9" -->
   One server, in arrival order: arrivals at $0$, $5$, $6$ minutes with services $4$, $2$, $2$ minutes. At what minute does the third customer leave?

   <details><summary>Answer</summary>

   Customer 1: $0$ to $4$. Customer 2: starts $\max(5, 4) = 5$, leaves $7$. Customer 3: starts $\max(6, 7) = 7$, leaves $7 + 2 = \mathbf{9}$.

   </details>

4. <!-- q: gap id="0778d894" answers="import;export" -->
   Arrival and service tables are brought ___ into the model, and the report of waits and utilisation is sent ___ out of it for analysis.

   <details><summary>Answer</summary>

   Import, then export: input distributions in ([[systems-simulation/29-input-analysis-1|lesson 29]]'s step 2), analysed output out ([[systems-simulation/36-output-analysis|lesson 36]]'s reading).

   </details>

5. <!-- q: open id="a8f901bf" -->
   A classmate sketches four locations for a car wash but never connects them with entity paths. What will the model do, and what fixes it?

   <details><summary>Answer</summary>

   Nothing moves: locations alone hold no entities in motion, so no customer ever reaches the wash. Defining each entity's path — entrance to queue to wash to exit, with processing times and the bay seized during washing — is what turns the floor plan into a simulation.

   </details>

## Check your understanding: worked problems
<!-- bite: fae90848-0495-4649-9c8e-94799ca3d38f -->

Trace the path first, then compute, on each calculable one.

1. <!-- q: exact id="7adfcece" answer="EXPO(12)" accept="EXPO(12.0)|expo(12)" -->
   Entities enter a location with a mean gap of $12$ minutes between arrivals, as a Poisson stream. Write the Arena-style expression for the imported inter-arrival input, in minutes.

   <details><summary>Answer</summary>

   Formula: EXPO takes the mean gap itself, so `EXPO(12)` minutes. (For contrast, $12$ arrivals per hour would be a mean gap of $60/12 = 5$ minutes and hence EXPO(5); this question fixes the gap at $12$ minutes.)

   </details>

2. <!-- q: exact id="66eb9726" answer="0.5" accept="1/2" -->
   A location is staffed by one resource with mean service $3$ minutes; entities arrive with mean gap $6$ minutes. What utilisation should the exported report show?

   <details><summary>Answer</summary>

   Formula: utilisation $\approx 3/6 = \mathbf{0.5}$.

   </details>

3. <!-- q: mcq id="ba8c6e8c" -->
   An entity waits at the queue location because the single resource is seized elsewhere. In this subject's earlier language, which access is it waiting for?

   - [ ] A time‑delayed event on the calendar
   - [x] A free resource — the condition that releases it to the service location
   - [ ] The export step
   - [ ] A second entity to batch with it

   <details><summary>Answer</summary>

   A free resource: the wait ends when the seized capacity is released, which is the condition‑delayed state of [[systems-simulation/38-arena-2|lesson 38]] in locations clothing.

   </details>

4. <!-- q: open id="fd05d30c" -->
   Why can importing waiting‑time data recorded from the real bank not serve as the model's arrival input, even though the numbers look relevant?

   <details><summary>Answer</summary>

   Waiting time is performance data — an output the model must predict ([[systems-simulation/28-model-building-2|lesson 28]]) — produced by the real arrivals and services. Feeding waits back as inputs would bake the answer in and double‑count the queue; import arrivals and service times instead, then export waits for comparison.

   </details>

## Practice — independent task
<!-- bite: 38308541-6a6b-4ab5-8960-7e1f6038abe6 -->

Paper‑trace first, then run the check, on new numbers: one service location, arrivals at $1$, $2$, $9$ minutes, services $4$, $4$, $2$ minutes, in arrival order.

1. By hand: write each entity's entrance, queue‑until, service‑until and exit times.
2. In Python: reuse the runnable check's `hand_sim` with these lists and print the departures.

**Done when** your location trace and the program both give exits at $5$, $9$, $11$ minutes (waits $0$, $3$, $0$), and you can name the location each entity occupied at minute $6$ in your trace — the second entity, in service.

## Before moving on
<!-- bite: e724c5ca-3bec-437d-8cf8-d97f04625da5 -->

You can build a locations‑paths‑resources model on paper, check it in Python, and say plainly that ProModel itself was not run. **Next:** [[systems-simulation/43-extend|43 — Extend]]: the same queue built from a hierarchical block library.

## Related
<!-- bite: 1170cbdc-bbae-47ed-8844-063195cabac9 -->

- Previous: [[systems-simulation/41-slx|41 — SLX]] — entities through blocks, checked in Python.
- [[systems-simulation/25-gpss-1|25 — GPSS/H 1]] — transactions, facilities and storages behind the locations.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: aad7acbf-9664-4eab-b72f-78516ef141f4 -->

Planned from the SSG 517 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.

Brought to standard on 2026-12-14: written in full from the stub — ProModel's locations/entities/resources/path paradigm traced on the bank numbers of [[systems-simulation/11-discrete-event-simulation|lesson 11]] and [[systems-simulation/39-arena-3|lesson 39]] (departures $5$, $10$, $15$; utilisation $0.8$) with a runnable Python hand‑simulation check whose printed output is reproduced verbatim, import/export placed as [[systems-simulation/29-input-analysis-1|lesson 29]] and [[systems-simulation/36-output-analysis|lesson 36]]'s meeting point, each example pictured from `scripts/diagrams/systems_simulation.py`. ProModel itself is not installed in this vault and is not run anywhere in the lesson; that honesty is stated in the lesson, its pitfalls and its limits. Stub `id` and About bite preserved verbatim; quizzes $9$ questions with a worked‑problems set; pitfalls $6$; Practice with a Done‑when trace.
