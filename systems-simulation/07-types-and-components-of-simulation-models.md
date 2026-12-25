---
id: 96e4c1a0-0c5b-4c4b-8745-72e0c8b518c8
---

# Types and Components of Simulation Models

**A simulation model is a model of a system that you run over time on a computer, so you can watch its state change.**

## Before you start
<!-- bite: 2d964f8e-647f-41b8-a1f2-c8a49fdd55dc -->

You should have read [[systems-simulation/05-modelling-2|05 — Modelling 2]].

After this lesson you will be able to:

1. name the five types of simulation model and match each to a problem;
2. list the components of a simulation model;
3. name common tools for building simulation models.

## What a simulation model is
<!-- bite: 37f9cfe2-bb27-441a-9e58-590177f3f65c -->

[[systems-simulation/03-systems-and-their-components|Lesson 03]] to [[systems-simulation/05-modelling-2|lesson 05]] were about systems and models in general. But is every simulation model built the same way: discrete, continuous, or a crowd of agents? This lesson is the map of the five types and the components they are all made of. Part 2 of the course (SSG 517) mostly uses one type, discrete-event simulation, so that one gets the most space later.

## Think of it like this
<!-- bite: ed7cadda-5321-4bac-8dfe-68e7fb226588 -->

Think of watching a junction three ways. You can count the cars that arrive and leave, event by event, and know the queue length at every moment. You can also watch the river under the bridge and note how smoothly its level rises. And you can watch the drivers themselves, each deciding to brake, overtake or give way, and see a jam form from their choices.

Those are three different models of traffic, and none is the "real" one. Each keeps a different thing: the events, the smooth flow, or the individuals. **Where the analogy stops working.** One system can need all three at once, which is why the fifth type in this lesson, hybrid, exists.

## Terms used in simulation models
<!-- bite: 57311664-65f5-456c-8167-48c3b6463dce -->

1. **Discrete-event model:** This is a model in which the system changes only at specific moments, such as a customer arriving or a machine breaking.
2. **Continuous model:** This is a model in which quantities change smoothly with time, described by differential equations.
3. **Agent-based model:** This is a model of many autonomous agents, each following its own rules and reacting to the others and its surroundings.
4. **Monte Carlo model:** This is repeated random sampling to get a numerical answer, usually where time does not matter.
5. **Hybrid model:** This is a mix of the other types, for a system with both discrete and continuous parts.

## The five types
<!-- bite: ee50be98-13c9-4728-8dac-4dfeb5d01b61 -->

1. **Discrete-event:** the system changes only at specific moments, such as a customer arriving or a machine breaking. Used for hospitals, queues and assembly lines. This is the main type in this subject, from [[systems-simulation/11-discrete-event-simulation|lesson 11]] on.
2. **Continuous:** the system changes smoothly with time and is described by differential equations, like the RC filter in [[systems-simulation/05-modelling-2|lesson 05]]. Used for fluids, heat and chemical reactions.
3. **Agent-based:** the system is many autonomous agents, each following its own rules and reacting to the others and its surroundings. Used for markets, social systems and epidemics.
4. **Monte Carlo:** repeated random sampling to get a numerical answer, usually where time doesn't matter. Used for risk assessment, or estimating an area or a profit. [[systems-simulation/24-monte-carlo-simulation|Lesson 24]] builds one.
5. **Hybrid:** a mix of the above, for a system with both discrete and continuous parts. The author's class notes mark it "not included most times".

## Choosing the type
<!-- bite: 5a61b793-a6a8-4023-8a88-c184a9e76bc7 -->

Ask what changes, and how.

1. Things happen at instants, and you care about queues and waiting? **Discrete-event.**
2. Quantities flow smoothly, like temperature or level? **Continuous.**
3. The interesting behaviour comes from many individuals reacting to each other? **Agent-based.**
4. There is no clock, just uncertainty to average over? **Monte Carlo.**
5. Both instants and smooth flows matter? **Hybrid.**

## The components of a simulation model
<!-- bite: cccad0f7-46df-4767-9fca-81d47a5d7032 -->

Every simulation model is built from these parts. They extend the five components of [[systems-simulation/03-systems-and-their-components|lesson 03]].

1. **Entities:** These are the dynamic objects that move through the system, such as customers or parts.
2. **Attributes:** These are properties of one entity, such as a part's type.
3. **Events:** These are instants that change the state, such as an arrival.
4. **States:** A state is a snapshot of the whole system at one moment.
5. **Variables:** These describe the system at large, not tied to any one entity, such as the number in the queue.
## The components of a simulation model: measures, resources and logic
<!-- bite: 2ae7de26-730f-40a3-a425-6f0891f8124d -->

The last four components say how the model is judged and how it runs.

6. **Performance measures:** These are the numbers you judge the system by, such as waiting time, utilisation and throughput.
7. **Resources:** These provide service or capacity to entities, such as a teller or a machine, and have an availability and a utilisation.
8. **Queues:** These hold entities waiting for a resource.
9. **Activities and logic:** Activities are work that takes time. The logic, or functional relationships, are the rules saying how the parts interact and how entities flow.

The model also needs a **boundary**: what is inside the system, and what is outside in its environment.

## Worked example 1: a clinic, in components
<!-- bite: 11290442-64bc-4e0b-aa47-357506c2e43f -->

A small clinic, described with the list:

| Component | In the clinic |
| --- | --- |
| Entities | Patients |
| Attributes | Age, illness, arrival time |
| Events | Patient arrives, consultation starts, patient leaves |
| Variables | Number waiting, doctor busy or free |
| Resources | Doctor, consulting room |
| Queues | The waiting room |
| Activities | Consultation |
| Logic | Serve in order of arrival, but emergencies first |
| Performance measures | Average wait, doctor utilisation |
| Boundary | Inside: reception to exit. Outside: the pharmacy down the road |

## Seeing worked example 1
<!-- bite: 5f243a6f-4688-4156-9b59-afbc0edcfe8c -->

![A clinic as a simulation model: a patient arrives with attributes such as age and illness, waits in the waiting room queue, is consulted by the doctor resource, then leaves under a rule serving emergencies first, judged by average wait and doctor utilisation.](images/ss-06-clinic-flow.svg)

## Worked example 2: choosing the type for three systems
<!-- bite: 8558ccb6-4526-4bfb-ab7d-6698900013a4 -->

**Setup.** Use the choosing questions from the lesson on three systems: a dam's water level, a bank queue, and flu spreading through a town.

1. **Dam level:** the level flows smoothly with no instants to list. **Continuous.** A discrete-event model would have nothing to jump between.
2. **Bank queue:** everything that matters happens at arrivals, service starts and departures. **Discrete-event.**

## Worked example 2 continued: the crowd case
<!-- bite: a7bd30ce-cffa-4720-a4a0-43a2d6ff980b -->

3. **Flu in a town:** each person meets others, may get infected, and reacts to them. The interesting behaviour comes from individuals interacting. **Agent-based.**

The rule behind all three: ask what changes, and how, then pick the type that changes that way. Software comes after, never before.

## Seeing worked example 2
<!-- bite: fdbad719-1bd5-4a96-955c-cb6c218c175f -->

![Choosing a simulation model type by what changes and how: changes at instants with queues are discrete-event, smooth flows are continuous, many individuals reacting are agent-based, uncertainty with no clock is Monte Carlo, and both together are hybrid.](images/ss-06-choose-type.svg)

## Worked example 3: a supermarket checkout, in components
<!-- bite: 2641b063-524b-4373-a26b-6148d587ff22 -->

**Setup.** Fill the components list for supermarket checkouts, where the question is whether another till should open at peak time.

1. **Entities and attributes:** shoppers, each with a basket size.
2. **Resources and queues:** tills as resources, with a line held at each till.

## Worked example 3 continued: activity, logic and measures
<!-- bite: c89c90eb-eb11-4d36-af21-fe850d78d4dd -->

3. **Activity and events:** scanning and payment last for a time; shopper arrives and shopper leaves are its instants.
4. **Logic, boundary and measures:** serve each line in order, inside the boundary from entrance to exit; judge by average waiting time and till utilisation.

## Seeing worked example 3
<!-- bite: 915805bb-a9f1-43d5-a5a4-d02e819793ba -->

![A supermarket checkout as a simulation model: a shopper arrives with a basket, waits in a till line, is served by the till resource, then leaves, judged by the average wait and till utilisation.](images/ss-06-supermarket-flow.svg)

## Tools
<!-- bite: 3d3a8457-0aa7-4631-9e51-8118cb9950b9 -->

Common tools for building and running simulation models: **Arena**, **AnyLogic**, **Simulink**, **NetLogo** and **Python** (for example with the SimPy library). [[systems-simulation/37-arena-1|Lesson 37]] to [[systems-simulation/40-arena-4|lesson 40]] use Arena, and [[systems-simulation/10-the-simulation-study-2|lesson 10]] says how to choose a tool.

## Common pitfalls
<!-- bite: 86cce1b2-8200-4f71-955b-a573a4291f2d -->

1. **Using discrete-event for everything.** A dam's water level is continuous; an epidemic driven by individual contacts may need agent-based.
2. **Forgetting resources and queues.** In a queueing model they are where the waiting happens.
3. **No boundary.** Without one, the model keeps growing.
4. **Choosing the type by software habit.** The type follows how the system changes; the software is chosen afterwards to match.
5. **Leaving out the performance measures.** Without them there are no numbers to judge one alternative against another.
6. **Reaching for hybrid by default.** Mixing types is for systems with both kinds of change, not a shortcut around choosing.

We know what a simulation model is made of. Next lesson is about the *process* of a simulation study: the twelve steps from stating the problem to putting the answer into practice.

## Limits: five ideal types, one messy world
<!-- bite: 103b2c88-4d60-4aea-a9a7-66ecd1bb42ed -->

- **Real systems mix the types.** A hospital has discrete patients, continuous drug levels and reacting staff in one building, so a pure type may be only an approximation.
- **The components list does not choose for you.** It names the parts every model needs, but the purpose still decides which parts matter and how much detail they get.
- **The boundary excludes effects.** Putting the pharmacy outside the clinic boundary, as in worked example 1, means its queues cannot explain the clinic's results.

## Check your understanding
<!-- bite: a2c327d0-a764-4fbf-8d53-c4559e423350 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c8becc63" -->
   A health agency wants to see how a flu spreads through a town, where each person meets others and may get infected. Which type of simulation fits best?

   - [ ] Continuous
   - [x] Agent-based
   - [ ] Monte Carlo
   - [ ] Hybrid

   <details><summary>Answer</summary>

   Agent-based. The spread comes from individuals interacting, each following simple rules, which is what agent-based models capture.

   </details>

2. <!-- q: mcq id="ef3853d5" -->
   An insurer wants the probability that total claims next year exceed ₦2 billion, by sampling possible claims thousands of times. There is no clock in the model. Which type is this?

   - [ ] Discrete-event
   - [ ] Continuous
   - [x] Monte Carlo
   - [ ] Agent-based

   <details><summary>Answer</summary>

   Monte Carlo: repeated random sampling with no role for time.

   </details>

3. <!-- q: gap id="6b78f533" answers="resources|resource;queues|queue" -->
   In a simulation model, ___ give service or capacity to entities and have a utilisation, and ___ hold the entities waiting for them.

   <details><summary>Answer</summary>

   Resources, then queues. A teller is a resource; the line in front of the teller is a queue.

   </details>

4. <!-- q: open id="86838952" -->
   For a car wash with two washing bays, name the entities, one resource, one queue, one activity and two performance measures.

   <details><summary>Answer</summary>

   Entities: cars. Resource: a washing bay (or the staff). Queue: the line of cars waiting at the entrance. Activity: washing a car. Performance measures: average waiting time, bay utilisation, or cars washed per hour.

   </details>

5. <!-- q: mcq id="d1fbd132" -->
   Which tool is most associated with drag-and-drop discrete-event models built from modules like CREATE, PROCESS and DISPOSE?

   - [x] Arena
   - [ ] NetLogo
   - [ ] Simulink
   - [ ] A spreadsheet

   <details><summary>Answer</summary>

   Arena. NetLogo is mainly agent-based, and Simulink mainly continuous.

   </details>

## Check your understanding: worked problems
<!-- bite: 82f3ccb3-1bd1-4bc7-a0a1-5c47d903af4c -->

Choose from the case itself before you open the answer.

1. <!-- q: mcq id="77a14092" -->
   A warehouse study asks how long forklifts wait when parts arrive at a packing station. Forklift arrivals, service starts and departures are the whole story. Which type fits?

   - [x] Discrete-event
   - [ ] Continuous
   - [ ] Agent-based
   - [ ] Monte Carlo

   <details><summary>Answer</summary>

   Discrete-event. The system changes at instants — a forklift arrives, packing starts, packing ends — and between them nothing changes.

   </details>

2. <!-- q: mcq id="c0d1546c" -->
   A chemical reactor's concentration rises smoothly as reagents are fed in, and the question is about the level over time. Which type fits?

   - [ ] Discrete-event
   - [x] Continuous
   - [ ] Agent-based
   - [ ] Monte Carlo

   <details><summary>Answer</summary>

   Continuous. Concentration flows smoothly with time and is described by differential equations, with no instants to jump between.

   </details>

3. <!-- q: gap id="26de9fea" answers="agent-based;Monte Carlo" -->
   Traders in a market each react to the prices the others set, so that model is ___. Estimating next year's total claims by sampling them thousands of times, with no clock, is a ___ model.

   <details><summary>Answer</summary>

   Agent-based, then Monte Carlo. The market behaviour comes from individuals reacting; the claims estimate averages random sampling with no role for time.

   </details>

4. <!-- q: open id="103b1608" -->
   For a library loan desk, name the entities, one resource, one queue, one activity and two performance measures.

   <details><summary>Answer</summary>

   Entities: borrowers. Resource: the loan desk staff (or the desk itself). Queue: the line of borrowers waiting to borrow or return. Activity: issuing or returning a book. Performance measures: average waiting time at the desk, and desk utilisation (or books issued per hour as a throughput).

   </details>

## Before moving on
<!-- bite: 1496d764-8dab-4f63-adf6-5c9de43874ef -->

You can name the five types of simulation model, choose between them, and list the components. **Next:** [[systems-simulation/08-system-dynamics-and-causal-loops|08 — System Dynamics]] models totals and feedback loops: stocks, flows and causal loop diagrams.

## Related
<!-- bite: 05da7ebc-4494-40c4-8abf-839059fec633 -->

- Previous: [[systems-simulation/05-modelling-2|05 — Modelling 2]] — mathematical models built from balance equations and constitutive relations.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 2b644eb0-0cdd-4739-af40-689ae0b52797 -->

**Level:** Beginner. **Covers:** the five types of simulation model and how to choose, the components of a simulation model, and common tools.

**Where it sits:** in part 1 (systems and models).

**Source:** the author's own SSG 418 and SSG 517 study notes, section 1 and the class 1 review. The clinic and car wash examples are added for this lesson.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, three traced worked examples (a clinic filled in with components, the type chosen for a dam, a bank queue and flu, and a supermarket checkout filled in with components) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
