---
id: fe672927-b46b-4dc8-8d59-f548c4cc104e
---

# Systems and Their Components

**Describing a system means naming its type, which tells you what kind of model it needs, and filling in its five components: entities, attributes, state, activities and events.**

## Before you start
<!-- bite: 32fa1ffb-9e6a-4731-a95e-1875d0ee10ba -->

You should have read [[systems-simulation/02-when-to-simulate|02 — When to Simulate]].

After this lesson you will be able to:

1. tell a discrete system from a continuous one, and classify a system in five other ways;
2. name the five components of a system and give an example of each;
3. explain the difference between an attribute and a state variable, and between an activity and an event.

## What describing a system involves
<!-- bite: f2fe8329-8d70-4a57-9433-e393cf541b75 -->

[[systems-simulation/02-when-to-simulate|Lesson 02]] said when to simulate. But how do we describe a system before modelling it? The type labels come first. Then the five components work as a checklist you fill in for any system, whether it is a railway, a factory or a hospital. The same checklist comes back in every case question in the exam.

## Think of it like this
<!-- bite: 36fbcbf3-6b83-4efb-a8a9-6c1cfd9cb002 -->

Think of people in a supermarket. The number of shoppers in the store is 40, then 41 when one more walks in, then 39 when two leave together. It is never 40.5 shoppers. Now think of the tap filling a bucket: the water level rises a little every second, passing through every value in between.

That is the first split in this lesson: counts that jump from whole number to whole number, and levels that flow smoothly. **Where the analogy stops working.** One real system can hold both: the shoppers are a count, but how long each one has been waiting is a smooth quantity. Which one you call the system depends on the variable you are tracking.

## Terms used in describing a system
<!-- bite: e83c28ab-e2df-4e87-bed2-e02128611e9d -->

1. **System:** This is a collection of different elements that together produce results the elements cannot produce alone.
2. **Discrete system:** This is a system whose variables change instantly, at separate points in time, like the number of people in a queue.
3. **Continuous system:** This is a system whose variables change smoothly with time, like the water level behind a dam.
4. **Open system:** This is a system that exchanges inputs and outputs with its surroundings, unlike a closed system that does not.
5. **Deterministic system:** This is a system whose output is fully predictable from its input.
6. **Stochastic system:** This is a system whose output is partly or wholly random, so the same input need not give the same output.

## Discrete and continuous systems
<!-- bite: 620558da-f22d-437f-9e69-c93ed7dda86b -->

The most important split, because it decides the kind of simulation you build:

1. **Discrete system:** variables change instantly, at separate points in time. The number of people in a bank queue jumps from 3 to 4 the moment someone walks in; it is never 3.5.
2. **Continuous system:** variables change smoothly with time. The water level behind a dam rises a little every second while it rains.

Discrete systems are simulated by jumping from one change to the next ([[systems-simulation/11-discrete-event-simulation|lesson 11]]). Continuous systems are simulated with equations that describe the rate of change ([[systems-simulation/05-modelling-2|lesson 05]]).

## Five more ways to classify a system
<!-- bite: dde68323-f012-4e9d-83b1-7e52bc933aec -->

1. **By nature:** physical, biological, social or engineering.
2. **By boundary:** an **open** system exchanges inputs and outputs with its surroundings; a **closed** system doesn't.
3. **By behaviour:** a **static** system doesn't change over time; a **dynamic** one does.
4. **By structure:** in a **linear** system the output is proportional to the input; in a **nonlinear** one it isn't.
5. **By uncertainty:** a **deterministic** system's output is fully predictable from its input; a **stochastic** system is partly or wholly random.

A bank is a social, open, dynamic, nonlinear, stochastic and discrete system. Customers come and go (open), the queue changes (dynamic), doubling arrivals more than doubles the wait (nonlinear), and arrival times are random (stochastic).

## The five components
<!-- bite: 26390d85-ec3f-4065-babf-0125ec6c3bf5 -->

Any system is described with the same five components.

1. **Entity:** This is an object of interest in the system, such as a customer in a bank.
2. **Attribute:** This is a property of one entity, such as the customer's account type.
3. **State:** This is the collection of variables needed to describe the whole system at one moment, for the purpose of the study, such as the number of customers waiting and whether each teller is busy.
4. **Activity:** This is an action that lasts a stated length of time and changes the state, such as a teller serving a customer.
5. **Event:** This is an instant that may change the state, such as a customer arriving or leaving.

## Four systems, described
<!-- bite: c0b39d69-6d4e-47da-ade0-07109580a58c -->

Here the five components are filled in for four systems. The table is worth learning, because exam questions give you a new system and ask you to fill in exactly these columns.

| System | Entities | Attributes | Activities | Events | State variables |
| --- | --- | --- | --- | --- | --- |
| Railway | Passengers | Origin, destination | Travelling | Arrival at station, arrival at destination | Number waiting at each station |
| Production | Machines | Speed, capacity, breakdown rate | Welding, stamping | Breakdown | Each machine busy, idle or shut down |
| Communications | Messages | Length, destination | Transmitting | Arrival at destination | Number of packets waiting to send |
| Inventory | Warehouse | Capacity | Withdrawal | Demand | Level of inventory |

## The two differences exams ask about
<!-- bite: bc3a7db2-4c9a-4e40-9218-ba5fd9a006a6 -->

Two pairs are easy to confuse.

1. **Attribute versus state variable.** An attribute belongs to *one* entity: this passenger's flight number. A state variable describes the *whole system* at a moment: how many passengers are waiting.
2. **Activity versus event.** An activity *lasts* for a length of time: serving a customer for 4 minutes. An event happens at an *instant*, and marks the start or end of an activity: service starts, service ends.

So in a bank, "serving" is an activity, while "service starts" and "service ends" are its two events.

## Worked example 1: a bank, component by component
<!-- bite: 9350578c-d5eb-4a9a-9c49-ee0eb3422804 -->

**Setup.** Fill in the five components for the bank from [[systems-simulation/01-what-simulation-is|lesson 01]], for a study of its queue.

1. **Entity:** a customer.
2. **Attribute:** that customer's account type, which belongs to one customer only.
3. **State:** the number of customers waiting, and whether each teller is busy. These describe the whole bank at one moment.

## Worked example 1 continued: the action and its instants
<!-- bite: 2dcb74ea-9917-4105-8594-eb8074c9d8d5 -->

4. **Activity:** a teller serving a customer, which lasts for the service time.
5. **Events:** a customer arriving, service starting, and service ending. Each is an instant.

Notice the pairing: serving is the activity, and its start and end are events. That difference is the second pair exams ask about, after attribute against state variable.

## Seeing worked example 1
<!-- bite: e9bbaa92-a9cb-4f2f-9a24-cdca9e52dd53 -->

![The five components filled in for a bank: the entity is a customer, its attribute is account type, the state is the number waiting and whether tellers are busy, the activity is serving a customer, and the events are arrival and service ending.](images/ss-03-bank-components.svg)

## Worked example 2: a queue count against a dam level
<!-- bite: 38b7013b-f235-4372-9972-137c9ab12ef8 -->

**Setup.** Trace two variables over four to six minutes. First, the number of people in a bank queue: it starts at 3, stays at 3 for a minute, jumps to 4, stays there, then jumps to 5. Second, the water level behind a dam in rain: 2.0 metres, then rising steadily to 5.6 metres over six minutes.

1. **Queue count:** whole numbers only, changed at instants. This variable is discrete.
2. **Water level:** every value in between is passed through. This variable is continuous.

## Seeing worked example 2
<!-- bite: daa5cc48-0548-424a-92eb-190233f6da43 -->

![Two traces side by side: on the left the number of people in a bank queue jumps from 3 to 4 to 5 at separate instants, a discrete system; on the right the water level behind a dam rises smoothly from 2 to 5.6 metres, a continuous system.](images/ss-03-discrete-continuous.svg)

## Worked example 3: a railway, in the five components
<!-- bite: a4711276-b4e2-4e99-8d54-44ab3ee81e8d -->

**Setup.** Now fill the checklist for passengers on a railway, as the exam will ask for a new system.

1. **Entity:** a passenger. **Attribute:** the origin and destination of that passenger's journey.
2. **State:** how many passengers are waiting at each station, for the whole network at one moment.

## Worked example 3 continued: travelling and arriving
<!-- bite: 1515b8cf-6bbb-4df8-9de6-6e9d63a83ad0 -->

3. **Activity:** travelling, which lasts for the journey time.
4. **Events:** arriving at a station, and arriving at the destination. Each is an instant on the passenger's journey.

The state needs one variable per station, because "passengers waiting" at the terminus alone would not describe the network.

## Seeing worked example 3
<!-- bite: b048e9b0-2058-495d-9141-8a01ad9164f8 -->

![The five components filled in for a railway: the entity is a passenger, its attributes are origin and destination, the state is the number waiting at each station, the activity is travelling, and the events are arrival at a station and arrival at the destination.](images/ss-03-railway-components.svg)

The table above is this same checklist filled in for four systems at once, so you can read new cases against it.

## Common pitfalls
<!-- bite: a1d92fb9-455a-43c4-bd73-930801d824c9 -->

1. **Calling a state variable an attribute.** "Number of customers waiting" belongs to the system, not to any one customer.
2. **Calling an activity an event.** If it takes time, it is an activity. If it happens in an instant, it is an event.
3. **Leaving out the purpose.** The state is "the variables needed for the aim of the study". A queue study doesn't need the temperature in the bank.
4. **Listing attributes as the state.** A customer's account type is one entity's property; the state is whole-system variables, like how many are waiting.
5. **Treating the type labels as exclusive.** A bank is discrete, open, dynamic and stochastic at once; each label answers a different question.
6. **Forgetting the state variables that change.** A petrol station state needs pumps busy as well as cars waiting, or the model cannot tell who will be served next.

We can now describe a system. Next lesson looks at modelling itself: why we need models, and how the purpose of a study decides what the model looks like.

## Limits: a checklist is not a model
<!-- bite: 310b3cc6-3427-4c1b-9447-8831eb4bf50f -->

- **The five components describe, they do not predict.** Filling them in tells you what to model; the behaviour still has to be built and run.
- **Discrete or continuous depends on the variable.** A queue count is discrete while waiting times in the same queue are smooth quantities.
- **The state is only as good as its purpose.** Leave out a variable the study needs and the model cannot answer its own question.

## Check your understanding
<!-- bite: 94652e99-5ca2-463c-9539-20afc1a3976c -->

Try each one before you open the answer.

1. <!-- q: mcq id="6aba2534" -->
   Which of these is a continuous system?

   - [ ] The number of cars waiting at a traffic light
   - [ ] The number of patients in a clinic
   - [x] The temperature of water in a heating tank
   - [ ] The number of parts in a warehouse

   <details><summary>Answer</summary>

   The water temperature, which changes smoothly with time. The others are counts that jump from one whole number to the next.

   </details>

2. <!-- q: open id="a9817bac" -->
   For a petrol station, name the entities, one attribute, one activity, two events and one state variable.

   <details><summary>Answer</summary>

   Entities: cars. Attribute: fuel type, or litres wanted. Activity: refuelling. Events: a car arrives, a car leaves (or refuelling starts and ends). State variable: number of cars waiting, or how many pumps are busy.

   </details>

3. <!-- q: mcq id="96aa4b46" -->
   In a hospital model, which of these is a state variable rather than an attribute?

   - [ ] A patient's age
   - [ ] A patient's illness
   - [x] The number of beds occupied
   - [ ] A patient's expected length of stay

   <details><summary>Answer</summary>

   The number of beds occupied describes the whole system at a moment. The others belong to one patient, so they are attributes.

   </details>

4. <!-- q: mcq id="b8e63966" -->
   A machine drills a part for 6 minutes. Which of these is an event?

   - [ ] Drilling the part
   - [x] The drilling finishes
   - [ ] The 6 minutes of work
   - [ ] The machine's speed

   <details><summary>Answer</summary>

   "The drilling finishes" happens at an instant, so it is an event. Drilling for 6 minutes is the activity, and the machine's speed is an attribute.

   </details>

5. <!-- q: gap id="29ac85ec" answers="deterministic;stochastic" -->
   A ___ system's output is fully predictable from its input. A ___ system is partly or wholly random.

   <details><summary>Answer</summary>

   Deterministic, then stochastic. Most systems worth simulating are stochastic, because randomness is what makes formulas hard.

   </details>

## Check your understanding: worked problems
<!-- bite: 0b8cbc45-d7ba-4e9c-b47d-a8c1c2be42ba -->

Fill each checklist in from the case itself before you open the answer.

1. <!-- q: mcq id="b16f9e66" -->
   A library study counts books on loan. Which of these is a state variable for the whole library at one moment?

   - [ ] One borrower's membership type
   - [x] The number of books currently on loan
   - [ ] The day a particular book is due back
   - [ ] A borrower's favourite subject

   <details><summary>Answer</summary>

   The number of books on loan describes the whole library at one moment. The others belong to one borrower or one book, so they are attributes.

   </details>

2. <!-- q: exact id="4f6f6eb3" answer="3" -->
   A clinic waiting area starts with 2 patients in the system. Then, in order: a patient arrives, a patient arrives, and a patient finishes and leaves. How many patients are in the system now?

   <details><summary>Answer</summary>

   3: start at 2, plus 1 for the first arrival is 3, plus 1 for the second is 4, minus 1 for the departure is 3. The count is the state variable, changing only at those events.

   </details>

3. <!-- q: gap id="ff5d93e3" answers="continuous;discrete" -->
   The level of water in a reservoir rises smoothly as rain falls, so that variable is ___. The number of patients in a clinic jumps from whole number to whole number, so that variable is ___.

   <details><summary>Answer</summary>

   Continuous, then discrete. The level passes through every value in between; the patient count is never a fraction of a patient.

   </details>

4. <!-- q: open id="ef1e19e3" -->
   For a multi-storey car park, name the entities, one attribute, one activity, two events and one state variable.

   <details><summary>Answer</summary>

   Entities: cars. Attribute: vehicle size, or length of stay wanted by the driver. Activity: parking or leaving a space. Events: a car enters, a car leaves the car park (or parking starts). State variable: number of free spaces, or cars waiting at the barrier.

   </details>

## Before moving on
<!-- bite: a6c6ff67-0727-42b0-9094-7bae3c65d60b -->

You can classify a system and describe it with the five components. **Next:** [[systems-simulation/04-modelling-1|04 — Modelling 1]]: why we need models, and how the purpose decides the model.

## Related
<!-- bite: e6efe21f-5396-4cc5-9dcc-18d9f04246d1 -->

- Previous: [[systems-simulation/02-when-to-simulate|02 — When to Simulate]] — the seven reasons real experiments fail, and when simulation is the wrong tool.
- [[systems-simulation/index|Systems simulation map]]
- [[systems-engineering/index|Systems Engineering]]: managing big systems through their whole life.

## About this lesson
<!-- bite: 121eb65f-a7e3-4174-b1bd-a8d7a8c881fb -->

**Level:** Beginner. **Covers:** discrete and continuous systems, five other ways to classify a system, the five components, the four-system table, and the attribute/state and activity/event differences.

**Where it sits:** in part 1 (systems and models).

**Source:** the author's own SSG 418 and SSG 517 study notes, section B.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, three traced worked examples (a bank and a railway filled in with the five components, and a discrete queue count traced against a continuous dam level) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
