---
id: 7821b634-632a-47a4-9979-11073dd7003c
---

# Modelling 1: Why We Model and How Purpose Shapes the Model

**Modelling is the process of abstracting a real system: organising what you know about it into a form useful for science and engineering.**

## Before you start
<!-- bite: 2a9deb0d-e222-4b2a-8699-1befc67657fe -->

You should have read [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]].

After this lesson you will be able to:

1. explain why models are needed, with examples of questions you can't answer by measuring;
2. describe the trade-off between simplicity and accuracy;
3. show how the same object gets different models for different purposes, and classify a model.

## What modelling is
<!-- bite: 104c4899-8889-4508-9985-722c61d97dc6 -->

[[systems-simulation/03-systems-and-their-components|Lesson 03]] described a system in words. But can we measure it directly, or must we model it? The word *modelling* comes from the Latin for a mould or pattern.

This lesson is about the thinking behind a model, before any equations. Why build one at all, what pulls a model in two directions at once, and how to pick the right kind of model for your question. [[systems-simulation/05-modelling-2|Lesson 05]] then builds mathematical models from physical laws.

## Think of it like this
<!-- bite: 04ff7a0d-3def-4daa-9daa-51df92554a69 -->

Think of deciding how to drive across a town you do not know. A line on a map showing the route is enough to plan the journey: you do not need the height of every kerb, shop sign and parked car along the way. But the closer you get to the last street, the more detail you need, until you need the actual turning.

A model works the same way. Start with the line that answers your question, and add detail only where the question needs it. **Where the analogy stops working.** A map's detail is fixed by scale, while a model's detail changes its equations and its cost: every extra detail in an aircraft model is extra physics to check and extra data to find.

## Terms used in modelling
<!-- bite: a4a9309c-ccba-4810-aef7-b51ad0722e91 -->

1. **Modelling:** This is abstracting a real system into a form useful for science and engineering, organised around what you know about it.
2. **Abstract (to):** This is taking a real system apart in your head and keeping only the features the question needs.
3. **Simplicity:** This is how quick a model is to build, how easy to understand, and how cheap to run.
4. **Accuracy:** This is also called faithfulness. It is how well the model behaves like the real system in more situations.
5. **Physical model:** This is a model you can touch, such as a prototype or a scale model.
6. **Abstract model:** This is a model held in symbols or words, such as equations, a flow chart, or a drawing.

## Why we need models
<!-- bite: d9fa928f-0a6f-4f3b-9649-ba239961c033 -->

Some questions can't be answered by direct measurement. Here are some examples:

1. How tall is that tower, without climbing it?
2. How wide is the river, without crossing it?
3. What is the mass of the Earth?
4. What is the temperature at the centre of the sun?
5. What will Nigeria's population be in 2050?
6. What would a 30% income tax cut do?
7. How long does a light bulb last on average?
8. How many insurance claims will come in next year?

You can't put the Earth on a scale or wait until 2050. A model lets you answer anyway: trigonometry for the tower, gravity equations for the Earth, a population growth model for 2050.

## Simplicity against accuracy
<!-- bite: 4fd0ab46-cd88-4d87-9195-4815d3c2842d -->

Every model is a balance between two things that pull against each other:

1. **Simplicity:** a simple model is quick to build, easy to understand and cheap to run.
2. **Accuracy (faithfulness):** an accurate model behaves like the real system in more situations.

Add detail and the model gets more faithful, but slower, harder to check and more hungry for data. Strip detail and it gets easier, but may miss the very effect you care about. The skill is keeping just enough detail to answer the question.

## The purpose decides the model
<!-- bite: 26dbbe99-a694-401e-98da-47c1f164122b -->

The same aircraft can be modelled three ways, depending on what you want to know.

1. **As a particle,** a single point with mass, if you only want its flight path to work out fuel use. Simple, and enough.
2. **As a system of rigid bodies,** if you want flight stability: how it reacts to small disturbances such as a gust.
3. **As a system of deformable bodies,** for flutter analysis: finding the critical speed at which the wings start to vibrate dangerously.

None of the three is "the" model of an aircraft. Each is right for its question, and the other two would be either too crude or wastefully detailed.

What goes into developing a model: the system and its boundaries, the purpose, the level of detail, the performance measure, and the design alternatives you want to compare.

## Classifying models
<!-- bite: 689ecbc3-631f-4419-8759-0843592f84ea -->

Models split first into two families.

1. **Physical models:** prototypes, models at reduced scale, real models you can touch.
2. **Abstract models:** mathematical, descriptive, logical and neural network models.

Mathematical models are then split in five ways: static or dynamic, continuous or discrete, ordinary or partial differential equations (ODE or PDE), linear or nonlinear, and deterministic or stochastic. These are the same labels [[systems-simulation/03-systems-and-their-components|lesson 03]] used for systems.

## How kinds of model compare
<!-- bite: 20dcd223-8c71-408b-9793-a2e307e1a703 -->

Different kinds of model suit different jobs.

| Kind | Good at describing? | Ambiguous? | Used for |
| --- | --- | --- | --- |
| English text | Well | Very | Explanations and directions |
| Drawings and block diagrams | Well | No | Design and assembly |
| Flow charts and decision tables | Fairly | Not much | Turning into computer programs |
| Curves, tables, nomographs | Fairly | Not much | Simple relations between a few variables |
| Mathematical models | Poorly, in words | No | Solving problems and optimising |

A mathematical model is hard to read like prose, but it has one meaning only and you can manipulate it, which is why simulation is built on it.

## Worked example 1: fuel use, the aircraft as a particle
<!-- bite: e5c7e327-f02c-4d4a-80c4-183db29f4d02 -->

**Setup.** An engineer only wants to estimate how much fuel an aircraft uses on a flight. What must the model keep?

1. **Question first:** fuel used along the route, not how the aircraft behaves in a gust.
2. **Keep:** the flight path and the mass, as a single point moving along that path.
3. **Leave out:** rotation, stability and wing bending. None of them changes the path enough to matter here.

## Seeing worked example 1
<!-- bite: 41492785-a037-4aef-b3ca-e31ed60932d4 -->

![An aircraft modelled as a particle: a single point with mass m follows the flight path curve, which is enough when only fuel use along the path is wanted.](images/ss-04-aircraft-particle.svg)

## Worked example 2: stability, the aircraft as rigid bodies
<!-- bite: 99a5a661-0296-473e-a59a-96d4548d29d3 -->

**Setup.** Now the question changes: how does the aircraft react to a small disturbance such as a gust?

1. **Question first:** stability, meaning how the whole aircraft rotates and recovers. A point has no rotation to study.
2. **Keep:** the aircraft as rigid bodies, parts that move together and keep their shape.
3. **Leave out:** wing bending. For small gusts the shape barely changes, so the extra detail would only slow the work.

## Seeing worked example 2
<!-- bite: 7b014b2d-5844-4de1-9a32-714025dd251a -->

![An aircraft modelled as a rigid body: the whole aircraft keeps its shape and rotates as a gust hits it, which is the model wanted for flight stability in small disturbances.](images/ss-04-aircraft-rigid.svg)

## Worked example 3: flutter, the deformable aircraft
<!-- bite: af692590-243a-4752-b54a-82e45fe8b9d8 -->

**Setup.** The question changes again: find the critical speed at which the wings start to vibrate dangerously, the flutter speed.

1. **Question first:** wing vibration. A rigid wing cannot vibrate, so the rigid model is blind to this question.
2. **Keep:** the wings as deformable bodies that bend and vibrate.
3. **Leave out:** everything the flutter speed does not depend on, such as the route and the fuel load along it.

## Seeing worked example 3
<!-- bite: be156c10-b082-4754-a555-0ea1855a25dd -->

![An aircraft wing modelled as a deformable body: the wing bends and vibrates, drawn wavy against its straight position, which is the model wanted to find the critical flutter speed.](images/ss-04-aircraft-deformable.svg)

## Worked example 4: an extra traffic lane, detail on purpose
<!-- bite: 9793bbdc-44c2-4871-8bee-e9846c807b5d -->

**Setup.** A city wants to model traffic to decide whether to add a lane on one road. The simplicity–accuracy balance decides the detail.

1. **Purpose and measure first:** average journey time, with and without the lane. Without a measure, "enough detail" means nothing.
2. **Coarse model:** traffic as flows per minute past the road. Quick to build and check, and enough for an average journey time.
3. **Detail only where needed:** individual cars become necessary only if queues spilling back through junctions are part of the question.

## Seeing worked example 4
<!-- bite: a8718574-6f73-48b1-94ea-b6aa25db30c6 -->

![A traffic lane decision traced through the simplicity and accuracy balance: fix the purpose and the journey-time measure first, start with flows per minute, move to individual cars only if junction spillback matters, and keep only the detail the question needs.](images/ss-04-traffic-detail.svg)

None of the three aircraft models is "the" model; each is right for its question. The next section of the lesson sorts these model kinds into families.

## Common pitfalls
<!-- bite: cb4130cd-caab-4097-b96e-c3c484b884e3 -->

1. **Thinking more detail is always better.** Detail costs time, data and checking. Keep only what the question needs.
2. **Picking the model before the question.** Decide the purpose first; the purpose picks the model.
3. **Treating "model" as only equations.** Drawings, flow charts and scale prototypes are models too.
4. **Judging a model against reality instead of the question.** A particle aircraft is not "wrong" for fuel use; it is wrong for flutter.
5. **Adding detail everywhere.** Detail costs time, data and checking, so add it only where it can change the answer.
6. **Forgetting the performance measure.** Without one, there is no test for whether the detail you kept is enough.

So far the model is an idea. Next lesson turns it into equations: how to build a mathematical model from physical laws, and when a simple linear version is good enough.

## Limits: the purpose is not a detail you can add later
<!-- bite: 9fcef95e-9fa2-4ae8-ae7e-a28d82bd70b7 -->

- **A model outside its purpose misleads.** The particle model that is perfect for fuel says nothing about stability, however accurate its path is.
- **Detail is not free.** More faithful means more data to find, more to check, and slower runs, so accuracy has to be bought only where it matters.
- **A physical scale model may not scale.** A small model in a wind tunnel need not behave exactly like the full-size thing in every respect.

## Check your understanding
<!-- bite: 1b4aaafd-775c-4ef1-9474-fe65c408a25c -->

Try each one before you open the answer.

1. <!-- q: gap id="054a4114" answers="simplicity|simple;accuracy|faithfulness|accurate" -->
   When building a model you must balance two things that pull against each other: ___ and ___.

   <details><summary>Answer</summary>

   Simplicity and accuracy (faithfulness). More detail makes a model more faithful but slower and harder to check.

   </details>

2. <!-- q: mcq id="887dff4d" -->
   An engineer only wants to estimate how much fuel an aircraft uses on a flight. Which model is enough?

   - [x] A particle: a single point with mass following the flight path
   - [ ] A system of rigid bodies
   - [ ] A system of deformable bodies
   - [ ] A full-size prototype

   <details><summary>Answer</summary>

   A particle. The flight path is all fuel use needs. Rigid bodies are for stability and deformable bodies for flutter.

   </details>

3. <!-- q: mcq id="7e6a7efc" -->
   Which of these is a physical model rather than an abstract one?

   - [ ] A set of equations for heat flow
   - [ ] A flow chart of a hospital's triage
   - [x] A one-tenth scale model of a bridge tested in a wind tunnel
   - [ ] A neural network that predicts demand

   <details><summary>Answer</summary>

   The scale bridge. Equations, flow charts and neural networks are all abstract models.

   </details>

4. <!-- q: mcq id="d4b6cda9" -->
   Which kind of model is poor at describing a system in words, but not ambiguous and excellent to manipulate?

   - [ ] English text
   - [ ] Drawings
   - [ ] Curves and nomographs
   - [x] Mathematical models

   <details><summary>Answer</summary>

   Mathematical models. That is why they are used for solving problems and optimising, and why simulation is built on them.

   </details>

5. <!-- q: open id="e78c8ab2" -->
   A city wants to model traffic to decide whether to add a lane on one road. Name two things that should go into developing this model, using the list from this lesson.

   <details><summary>Answer</summary>

   Any two of: the system and its boundaries (which roads and junctions are inside), the purpose (decide on the extra lane), the level of detail (individual cars, or flows per minute), the performance measure (average journey time or queue length), and the design alternatives (with and without the lane).

   </details>

## Check your understanding: worked problems
<!-- bite: 46ec2331-921b-4b59-b25d-d03f3242baf2 -->

Match each question to its model before you open the answer.

1. <!-- q: mcq id="f4938609" -->
   A satellite operator only needs the fuel its satellite uses to follow a planned orbit. Which aircraft-style model is enough?

   - [x] A particle: one point with mass on the orbit path
   - [ ] A system of rigid bodies
   - [ ] A system of deformable bodies
   - [ ] A full-size satellite built for testing

   <details><summary>Answer</summary>

   A particle. Fuel use along a path needs the path and the mass; rotation and flexing are detail this question does not use.

   </details>

2. <!-- q: mcq id="7574b82c" -->
   An engineer must find the speed at which a drone's arms start to vibrate dangerously in flight. Which model can even show that?

   - [ ] A particle on the flight path
   - [ ] Rigid bodies that keep their shape
   - [x] Deformable bodies whose arms bend and vibrate
   - [ ] An English-text description of the drone

   <details><summary>Answer</summary>

   Deformable bodies. Vibration is bending over time, and neither a point nor a rigid shape can bend, so those models are blind to this question.

   </details>

3. <!-- q: open id="7c07b17f" -->
   A hospital wants a model to decide whether its emergency department needs a fourth doctor at night. Using the list of what goes into developing a model, name the system boundary, the performance measure, and the design alternatives for this model.

   <details><summary>Answer</summary>

   System and boundary: patients from arrival at the department to leaving it, inside; the wards they go to afterwards, outside. Performance measure: average waiting time before treatment, or the longest wait. Design alternatives: three doctors at night against four, compared on that measure. Purpose and level of detail sit behind all three: the question is night waiting, so individual patients matter, not the hospital's whole year.

   </details>

4. <!-- q: gap id="9b525572" answers="physical;abstract" -->
   A one-tenth scale submarine tested in a towing tank is a ___ model. The equations of its drag are an ___ model.

   <details><summary>Answer</summary>

   Physical, then abstract. The tank model can be touched; the drag equations live in symbols.

   </details>

## Before moving on
<!-- bite: 2dd38b68-a5e7-4256-a12d-f0736411ef75 -->

You can say why we model, describe the simplicity–accuracy balance, and match a model to its purpose. **Next:** [[systems-simulation/05-modelling-2|05 — Modelling 2]]: building mathematical models from physical laws.

## Related
<!-- bite: edc3e1e8-b90a-418f-82d5-31a796ac8c13 -->

- Previous: [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]] — sorting a system into types and describing it with five components.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 792aa187-e547-4e2c-95ca-c179e309dd43 -->

**Level:** Beginner. **Covers:** why models are needed, what modelling is, simplicity versus accuracy, the three aircraft models, classifying models, and how kinds of model compare.

**Where it sits:** part 1 of 2 on modelling.

**Source:** the author's own SSG 418 and SSG 517 study notes, section C.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, four traced worked examples (the aircraft as a particle, as rigid bodies and as deformable bodies, and an extra traffic lane traced through the simplicity–accuracy balance) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
