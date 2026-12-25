---
id: 826aae60-3c5a-4a54-97ed-26370d4a6c13
---

# Introduction to Systems Simulation

**Systems simulation is building a model of a real or planned system on a computer and running it over time, so you can compare ways of running it without touching the real thing.**

## Before you start
<!-- bite: 61c0c3d4-e2ae-4801-b2b9-85c2f3afb772 -->

No background is needed beyond school mathematics and basic probability. If probability feels rusty, [[mathematics/05-probability-statistics/index|probability and statistics]] is the place to refresh it first. [[systems-simulation/01-what-simulation-is|Lesson 01]] itself needs no background.

By the end of this lesson you can:

1. say what a system, a model and a simulation are, in plain words;
2. name the broad parts of the route in order;
3. say when trying ideas on a model is better than trying them on the real thing.

## What systems simulation is
<!-- bite: b533d3d1-f662-45f3-ba60-a6e82ce36829 -->

How do you find out whether a third teller would cut a bank queue without hiring one? You build a copy and try it there. A system is a collection of elements that together produce results the elements cannot produce alone — tellers, customers and rules in a bank, for example. A model is a copy of something, real or imagined, used instead of the real thing.

The subject exists for questions that are expensive, slow or dangerous to try directly: would a third teller cut the queue, how many beds are needed on a busy night, will new traffic lights clear a junction faster? Hiring, rebuilding or closing things to find out would take time and money and could harm people. A model lets you try several answers in seconds, provided the model keeps the right features and its random inputs resemble reality. Simulation is not always the right tool — a formula or common sense may answer a simple question better — and knowing when not to simulate is part of the subject.

## Think of it like this
<!-- bite: dcdd93da-b777-4ce2-a165-37d59ce233bf -->

Think of a flight simulator. A pilot sits in a fake cockpit, moves the controls, and the instruments behave as they would in the air. She can practise bad weather, make mistakes, crash, and walk away unhurt, because nothing real is at risk. A simulation does the same kind of thing for a bank, a hospital ward or a factory: build a working copy, try changes in it, and learn there instead of on the real system.

**Where the analogy stops working.** A flight simulator copies one cockpit closely. A simulation model only ever keeps the parts you chose to keep for your question. Leave out the queue rule, the arrival pattern or a way customers give up waiting, and the copy will run smoothly while giving you the wrong answer. That is why much of this subject is about choosing inputs and checking the model, not only running it.

## What you'll learn in this subject
<!-- bite: 23de9366-a504-41a1-878d-568dd89484c2 -->

The route has nine parts, followed by exam support. Read it in order.

- **Systems and models** — what simulation is, when to simulate, systems and their components, why we model, mathematical models from first principles, and the types and components of simulation models.
- **The simulation study** — the steps of a study from problem to recommendation, the challenges every study meets, and choosing software.
- **Discrete-event simulation and queues** — how a simulation jumps from event to event, queue layouts and behaviour, how queues are measured, a hand simulation, and the laws and formulas for one and several servers.
- **Random numbers and Monte Carlo methods** — what makes a number random, making and testing generators, turning random numbers into times and values, and estimating hard quantities by repeated sampling.
- **GPSS/H in two lessons** — transactions, resources and blocks, then two complete models.
- **Building a model** — the model-building steps and questions, worked through a production-control case.
- **Input analysis and data** — why wrong inputs ruin a model, choosing a distribution for each input, handling thin, lumpy, changing or correlated data, and collecting and preparing data.
- **Verification, validation and output** — checking the model was built right and is the right model, the limits of its validity, and reading random output with replications and confidence intervals.
- **Arena and continuous systems** — building and running models in Arena, other simulation languages, animating models, and simulating systems that change smoothly.

Checkpoint papers come after the queue, first-language and data/checking parts, and there is a question bank and mock exams. Use them after the lessons they cover, not instead of them.

By the end you should be able to plan a study, simulate queues, make and test random numbers, build discrete-event models, choose input distributions, and check a model honestly.

Study route: start with [[systems-simulation/01-what-simulation-is|lesson 01]] and read in order. The early parts give the vocabulary everything else uses.

## Check your understanding
<!-- bite: eda33215-d778-4e42-a128-28dbeeae02b3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="97c11405" -->
   Why simulate a bank queue instead of simply hiring another teller and watching?

   - [x] You can try the change on a model quickly, without the cost and disruption of the real trial
   - [ ] A model always gives the exact answer for the real bank
   - [ ] Simulation removes the need to choose inputs carefully
   - [ ] The real bank cannot be observed at all

   <details><summary>Answer</summary>

   A model lets you experiment cheaply and repeatedly. It does not remove judgement: the model only keeps the features you chose, so inputs and checking still matter.

   </details>

2. <!-- q: open id="08cd7b01" -->
   In your own words, when is simulation probably not the right tool?

   <details><summary>Answer</summary>

   Model answer: when a simpler route answers the question reliably — a direct formula, a short calculation or common sense. Simulation earns its cost when the system is too complex, expensive, slow or dangerous to experiment on directly and the interactions over time are the point.

   </details>

3. <!-- q: gap id="9d11715b" answers="model" -->
   A simulation runs a ___ of a system over time, instead of experimenting on the real thing.

   <details><summary>Answer</summary>

   Model. A system is the real collection of parts; a model is the copy you run; a simulation is running that copy over time.

   </details>

## Before moving on
<!-- bite: 205ea346-a5d1-4b7d-ae09-36dfa8c0ed2c -->

Done when you can summarise this subject in your own words: what a system, a model and a simulation are, when simulation is worth it, and the broad order from systems to continuous models.

**Next:** [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]] — the words the rest of the subject uses, and the bank-teller question it answers.

## Related
<!-- bite: 1fe2e02c-b964-403e-a3df-e1bd629fe8e9 -->

- [[systems-simulation/index|Systems Simulation]] — the subject index, with the full nine-part route, checkpoints, bank and exams.
- [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]] — [[systems-simulation/01-what-simulation-is|lesson 01]], where the subject proper begins.

## About this lesson
<!-- bite: 32da75bf-70fc-455d-9d80-f8152c67ed90 -->

- **Level:** Beginner. It covers what systems simulation is, the nine-part route, and where the checkpoint and bank stops sit.
- **Sources:** the [[systems-simulation/index|subject index]] and [[systems-simulation/01-what-simulation-is|lesson 01]]. Read this first, then [[systems-simulation/01-what-simulation-is|lesson 01]].
