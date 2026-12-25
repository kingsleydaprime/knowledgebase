---
id: 36321a70-9da7-4d43-94d5-4d6c38b8c655
---

# GPSS/H 1: Transactions, Resources and Blocks

**GPSS/H is a language for discrete-event simulation in which you build a model by describing the path a moving thing follows through a series of blocks.**

## Before you start
<!-- bite: 55ba7ec1-eb93-49e3-b9ca-18020d5d70fe -->

You should have read [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]], and [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]] for events and the clock.

After this lesson you will be able to:

1. name the elements of a GPSS/H model: transactions, resources, blocks, control statements and the rest;
2. tell a facility from a storage;
3. say what each main block does, and read a GENERATE or ADVANCE operand.

## What GPSS/H is
<!-- bite: 48290022-ddb9-4bb6-98fb-81d450716f37 -->

[[systems-simulation/24-monte-carlo-simulation|Lesson 24]] had no clock at all. But what if a discrete-event model were a conveyor belt of blocks? **GPSS** (General Purpose Simulation System) works that way, and GPSS/H is a widely taught version of it. The moving thing's **path** reads like a story: it is created, it joins a queue, it grabs a server, it is delayed, it lets go, it leaves.

You don't write the clock or the event list; GPSS handles them, as [[systems-simulation/11-discrete-event-simulation|lesson 11]] described. This lesson gives the vocabulary. [[systems-simulation/26-gpss-2|Lesson 26]] puts it together into two complete models.

## Think of it like this
<!-- bite: 29788cc4-2d45-4ec6-bccc-5fca6db176a7 -->

Think of luggage on an airport conveyor. A bag appears at check‑in, waits for the scanner, gets grabbed by a handler, travels the belt, and disappears into the hold. Each bag follows the same stations in the same order, and the only question at each station is whether it is free.

GPSS/H is that conveyor drawn as resting places called blocks: transactions are the bags, stations are blocks, and handlers are resources. **Where the analogy stops working.** Bags do not decide anything, while GPSS/H transactions can be routed, gated and counted by tables, and a block can hold a transaction for a drawn service time rather than a fixed belt ride.

## Terms used in GPSS/H
<!-- bite: dd95f123-c067-4901-9c98-3f2eba073cef -->

1. **Transaction:** This is a moving entity in the model, such as a shopper or a casting, created, served and eventually destroyed.
2. **Resource:** This is a static, permanent thing transactions compete for, either a facility or a storage.
3. **Block:** This is one statement in the model's logic, such as `SEIZE`, drawn as a box in a block diagram.
4. **Facility:** This is a single‑unit resource, captured with `SEIZE` and freed with `RELEASE`.
5. **Storage:** This is a group of identical parallel units, taken with `ENTER` and freed with `LEAVE`.
6. **SNA:** This is a standard numerical attribute, a value GPSS keeps for each entity, such as a queue's current length.

## The elements of a GPSS/H model
<!-- bite: 07124800-8b08-46ef-a3bb-d6e3ee5947bd -->

1. **Transactions:** These are the moving entities, such as a shopper, a car on an assembly line or a casting. Most are temporary: created, do their job, destroyed. A transaction has attributes, some built in and some you define, such as a shopper's number of items.
2. **Resources:** These are static, permanent entities that transactions compete for. There are two types, below.
3. **Blocks:** These are the statements that say how a transaction moves. The whole set is the model's logic, and drawn as a picture it is a **block diagram**.
## The elements of a GPSS/H model: control and bookkeeping
<!-- bite: 1b72ac68-8b85-47b7-8442-a473823119c7 -->

The other three elements control the run and keep its numbers.

4. **Control statements:** These tell GPSS how to run, such as `START 100` (stop after 100 transactions have left). They also define entities and give looping and if-then logic. They have no picture.
5. **Compiler directives:** These give information needed to compile the model but cause nothing to happen when it runs, such as declaring a variable an integer.
6. **Standard numerical attributes (SNAs):** These are values GPSS keeps for each entity, such as a queue's current length, which the model's logic can read.

There are also **computational entities** (variables and functions) and **statistical entities** (queues and tables). When several transactions wait for the same thing, GPSS serves the **highest priority first, then first in first out**.

## Facility and storage
<!-- bite: 6d8fcc2e-57a0-4586-97e1-880ff258f34c -->

The two kinds of resource:

1. **Facility:** a single-unit resource, such as one cashier or one drill. A transaction **SEIZE**s it and **RELEASE**s it.
2. **Storage:** a group of identical parallel resources, such as three identical machines, defined as a storage of capacity 3. A transaction **ENTER**s it (taking one unit) and **LEAVE**s it.

## The main blocks
<!-- bite: 0f667127-2419-47f4-972f-2cc0b358292b -->

| Block | What it does |
| --- | --- |
| GENERATE | Creates transactions. Its operands give the inter-arrival time |
| QUEUE | The transaction joins a named queue, so waiting statistics are collected |
| SEIZE | The transaction captures a facility, or waits if it is busy |
| DEPART | The transaction leaves the queue |
| ADVANCE | Delays the transaction for a time, such as a service time |
| RELEASE | The transaction gives up the facility |
| TERMINATE | Destroys the transaction; `TERMINATE 1` counts one towards the START count |
| ENTER / LEAVE | Take and give back a unit of a storage |
| GATE | Lets a transaction through only if a condition holds, such as a storage not being full |
| TRANSFER | Sends the transaction to another block |
| TABULATE | Adds a value to a table, which builds a histogram |

## Worked example 1: reading A,B operands on the drill
<!-- bite: 48105aac-ded4-4c32-ae3c-4020b50bb4d5 -->

**Formula.** `GENERATE A,B` and `ADVANCE A,B` both mean a time uniform between $A - B$ and $A + B$, with mean $A$.

**Knowns:** `GENERATE 15,4.5` for arrivals; `ADVANCE 13.5,3` for drilling. **Want:** each time range $=?$

## Worked example 1 continued: reading the operands
<!-- bite: 2c08054f-d594-41bb-8a84-5c8aafacd730 -->

GENERATE and ADVANCE take two operands, **A,B**, meaning a time **uniform between A − B and A + B**.

1. `GENERATE 15,4.5` means arrivals every 10.5 to 19.5 time units, evenly spread.
2. `ADVANCE 13.5,3` means a delay of 10.5 to 16.5.

## Seeing worked example 1
<!-- bite: 4944f861-9435-44db-8db6-516e833a849f -->

![Operand ranges for the drill model: GENERATE 15,4.5 spreads arrivals uniformly from 10.5 to 19.5 minutes around the mean 15, and ADVANCE 13.5,3 spreads drilling uniformly from 10.5 to 16.5 around the mean 13.5.](images/ss-23-operand-ranges.svg)

## Worked example 2: one casting through the heart of the queue
<!-- bite: 3a2f872b-6612-4f5f-a34f-74ed8ccdc22b -->

The order **QUEUE, SEIZE, DEPART, ADVANCE, RELEASE** is the core of every one-server queue:

1. QUEUE: start counting the wait.
2. SEIZE: get the server (waiting here if it's busy).
3. DEPART: stop counting the wait; the transaction has the server.
4. ADVANCE: the service time.
5. RELEASE: free the server for the next one.

So the **wait** is measured between QUEUE and DEPART, and the **service** between SEIZE and RELEASE.

## Seeing worked example 2
<!-- bite: b2776f8b-add8-4d22-9db2-426dcc35823b -->

![The heart of a single-server queue in GPSS/H: a transaction is generated, joins the named queue so waiting is counted, seizes the facility, departs the queue so waiting stops, advances through the service time, releases the facility, and terminates.](images/ss-23-heart-blocks.svg)

Read the wait off the diagram: it is measured from QUEUE to DEPART, because SEIZE is where the wait ends. The service sits inside ADVANCE, between SEIZE capturing the server and RELEASE freeing it.

## Worked example 3: one drill against four bays
<!-- bite: 44a043e6-8318-4082-b74d-a96a0fe9f4ad -->

**Setup.** Trace two resources. A single drill is a facility. Four identical repair bays are a storage of capacity $4$. Cars arrive one after another.

1. **Drill (facility):** car 1 `SEIZE`s it and holds it through `ADVANCE`; car 2 reaching `SEIZE` while car 1 is drilling must wait there, however long the drill takes.
2. **Bays (storage):** cars `ENTER` one bay each, so occupancy climbs $0 \to 1 \to 2 \to 3 \to 4$ as four cars arrive; the blocks hold up only the fifth car, which waits for a `LEAVE` to free a bay.
3. **The test:** would using a second unit at the same time be legal? One drill says no (facility); four bays say yes four times (storage).

## Seeing worked example 3
<!-- bite: 64b39563-0315-4443-9dd6-a93ab14ffd25 -->

![The two GPSS/H resource kinds: a facility is one unit captured with SEIZE and freed with RELEASE, while a storage is a capacity of identical parallel units taken with ENTER and freed with LEAVE, such as four repair bays, where a fifth transaction must wait.](images/ss-23-facility-storage.svg)

## Common pitfalls
<!-- bite: f9d21911-7fda-4f53-9219-006f7dccd0f3 -->

1. **Reading A,B as "mean A, standard deviation B".** It is uniform from A − B to A + B.
2. **Using SEIZE with a storage.** Storages use ENTER and LEAVE.
3. **DEPART before SEIZE.** The transaction must hold the server before it stops being counted as waiting.
4. **Forgetting START.** Without it the model doesn't know when to stop.
5. **Measuring the wait from SEIZE.** The queue is entered at QUEUE and left at DEPART; SEIZE is the moment waiting ends, not where it starts.
6. **Treating a storage as several facilities with different names.** One storage of capacity $4$ with `ENTER`/`LEAVE` is not four `SEIZE`/`RELEASE` facilities; the next lesson's telephone model depends on the storage form.

Next lesson writes two complete GPSS/H models, a drill and a telephone exchange, and reads the report one produces.

## Limits: blocks move transactions, GPSS keeps the clock
<!-- bite: afb6ed2c-4be4-4793-bf65-70cf67c799ae -->

- **GPSS owns the event list.** You describe each transaction's path through blocks, and the language handles simulation time, priorities and statistics behind the scenes.
- **A,B is only uniform.** The two‑operand form always spreads evenly between $A-B$ and $A+B$; a skewed or normal time needs a different device, as later lessons take up.
- **Priority can break FIFO.** Waiting transactions are served highest priority first, then first in first out, so a model with priorities will not behave like the plain queue of worked example 2.

## Check your understanding
<!-- bite: 2f2c3310-b891-4ee8-893d-93bf6906dba9 -->

Try each one before you open the answer.

1. <!-- q: open id="2de314c1" -->
   A GPSS/H model has the block `GENERATE 20,5`. Between what times do transactions arrive?

   <details><summary>Answer</summary>

   Uniformly between 15 and 25 time units apart: A − B = 15 and A + B = 25.

   </details>

2. <!-- q: mcq id="2cf9bdc2" -->
   A garage has four identical repair bays. How should they be defined in GPSS/H?

   - [ ] As four separate facilities used with SEIZE
   - [x] As a storage of capacity 4, used with ENTER and LEAVE
   - [ ] As a queue
   - [ ] As a table

   <details><summary>Answer</summary>

   A storage of capacity 4. A facility is a single unit; a storage is a group of identical parallel units.

   </details>

3. <!-- q: mcq id="7ba1ea09" -->
   In a one-server GPSS model, between which two blocks is the waiting time measured?

   - [ ] SEIZE and RELEASE
   - [x] QUEUE and DEPART
   - [ ] GENERATE and TERMINATE
   - [ ] ADVANCE and RELEASE

   <details><summary>Answer</summary>

   QUEUE and DEPART. The service time sits between SEIZE and RELEASE.

   </details>

4. <!-- q: gap id="aa2183ed" answers="transactions|transaction;resources|resource" -->
   In GPSS/H, the moving entities such as shoppers or castings are ___, and the permanent things they compete for, such as a cashier, are ___.

   <details><summary>Answer</summary>

   Transactions, then resources (facilities and storages).

   </details>

5. <!-- q: open id="07f15461" -->
   Put these blocks in the right order for a single-server queue: RELEASE, QUEUE, ADVANCE, SEIZE, DEPART.

   <details><summary>Answer</summary>

   QUEUE, SEIZE, DEPART, ADVANCE, RELEASE. Join the queue, capture the server, leave the queue, be served, free the server.

   </details>

## Check your understanding: worked problems
<!-- bite: c9a75237-b51f-44fe-a261-4f9b04185a99 -->

Subtract and add the second operand on each calculable one.

1. <!-- q: exact id="ba6cccca" answer="9" -->
   A model has `GENERATE 12,3`. What is the smallest possible gap between arrivals, in time units?

   <details><summary>Answer</summary>

   Formula: lower bound $= A - B = 12 - 3 = \mathbf{9}$ time units. Arrivals are uniform between $9$ and $15$.

   </details>

2. <!-- q: exact id="05208f8d" answer="11.5" sigfigs="3" -->
   A model has `ADVANCE 9,2.5`. What is the largest possible delay, in time units?

   <details><summary>Answer</summary>

   Formula: upper bound $= A + B = 9 + 2.5 = \mathbf{11.5}$ time units. Delays are uniform between $6.5$ and $11.5$.

   </details>

3. <!-- q: mcq id="a3b821c3" -->
   A workshop has three identical presses that any job can use. How should they be defined in GPSS/H?

   - [ ] As one facility, seized by one job at a time
   - [x] As a storage of capacity 3, entered with ENTER and left with LEAVE
   - [ ] As three queues named P1, P2 and P3
   - [ ] As a single ADVANCE block

   <details><summary>Answer</summary>

   A storage of capacity $3$: three identical parallel units. A facility would wrongly serialise the presses to one job at a time.

   </details>

4. <!-- q: open id="f2f6b977" -->
   Trace one car through a one‑bay car wash written as GENERATE, QUEUE, SEIZE, DEPART, ADVANCE, RELEASE, TERMINATE. Name the two spans GPSS measures (waiting and service) and the blocks that bound each.

   <details><summary>Answer</summary>

   Waiting is measured from `QUEUE` to `DEPART`: the car joins the named queue, then waits at `SEIZE` if the bay is busy, and stops being counted when it `DEPART`s with the bay captured. Service is the `ADVANCE` between `SEIZE` and `RELEASE`. `GENERATE` created the car and `TERMINATE` destroys it after `RELEASE` frees the bay.

   </details>

## Before moving on
<!-- bite: ccd34370-ce56-4cdf-bc3b-fd87e5d825d9 -->

You can name GPSS/H's elements, tell a facility from a storage and say what each block does. **Next:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]]: two complete models.

## Related
<!-- bite: 2c96f8ee-f05e-4470-8f7c-67e14dff816a -->

- Previous: [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]] — sampling with no clock, the bridge into discrete‑event languages.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 0a8b2df5-c7c5-444e-88cf-7e714ede41d7 -->

**Level:** Beginner. **Covers:** GPSS/H's elements, facilities and storages, the main blocks, reading A,B operands, and the core single-server sequence.

**Where it sits:** part 1 of 2 on GPSS/H.

**Source:** the author's own SSG 418 study notes, section F.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; three worked examples (drill operand ranges, one casting through the QUEUE–SEIZE–DEPART–ADVANCE–RELEASE heart, and facility‑against‑storage occupancy) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
