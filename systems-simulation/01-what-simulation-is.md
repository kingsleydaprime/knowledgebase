---
id: fa0bbf80-8a8c-461e-9b04-9c67a31110e8
---

# What Simulation Is

**Simulation is running a model of a system over time, so you can watch how the system behaves without touching the real thing.**

## Before you start
<!-- bite: 0c788b9d-3ea9-4dca-ad8c-cfe33f55f520 -->

No background is needed. This is the first lesson.

After this lesson you will be able to:

1. say what a system is, and why its value comes from how its parts connect;
2. list the ways to study a system, from experimenting on the real thing to simulating a model;
3. define a model and a simulation in your own words.

## What simulation is
<!-- bite: 3d0f4882-f3fb-4a3c-9c60-d359ed5817e9 -->

The introduction gave the big picture. But would a third teller actually cut the bank queue? Imagine a bank manager who wants to know. She could hire one and see, but that costs money and upsets customers if it goes wrong. Or she could build a model of the bank on a computer, add the teller there, and run a week of customers through it in a few seconds.

That second option is simulation. You build a model of a real or planned system, run experiments on the model, and use what you see to decide what to do with the real system.

This lesson sets up the words the rest of the subject uses: system, model and simulation. [[systems-simulation/02-when-to-simulate|Lesson 02]] then covers when simulation is worth it and when it isn't.

## Think of it like this
<!-- bite: 507e44e0-6459-4bfd-8cd6-6f84b60c9447 -->

Think of a flight simulator. The pilot sits in a fake cockpit in a hangar, moves the controls, and the screens and instruments behave as they would in the air. She can practise landing in bad weather a hundred times, crash as often as she likes, and walk away unhurt, because nothing real is at risk.

Simulation does the same for a bank, a hospital or a factory: you build a working copy, try changes in it, and learn from what happens there instead of on the real thing. **Where the analogy stops working.** A flight simulator is built to copy one real cockpit closely, while a simulation model is only ever the parts you chose to keep. Leave the queue rule out of a bank model and the copy will happily give you the wrong waiting time, however smoothly it runs.

## Terms used in simulation
<!-- bite: f1653f74-3700-45ee-a424-248d0078225d -->

1. **System:** This is a collection of different elements that together produce results the elements cannot produce on their own, such as the tellers, customers and rules of a bank.
2. **Model:** This is also known as a representation. It is a copy of something, real or imagined, that you use in place of the real thing to understand it better.
3. **Simulation:** This is the imitation of how a real-world process or system operates over a period of time. You can also say it is carrying out a model over time, or experimenting on a model instead of on the real system.
## Terms used in simulation: the branches
<!-- bite: 0d0405f3-eb94-4f06-8575-d775d3e24ee1 -->

4. **Abstract (to):** This is to keep the parts and relationships that matter for your question and leave out everything else.
5. **Physical model:** This is a model you can touch, such as a prototype or a scale model.
6. **Mathematical model:** This is a model written in equations and symbols instead of being built, like a description of arrival and service rates.
7. **Analytical solution:** This is a formula that gives the answer for a mathematical model directly, without running anything.

## What a system is
<!-- bite: dbeb947e-0a20-4857-8af4-bcfcf652892c -->

A **system** is a collection of different elements that together produce results the elements cannot produce on their own.

The elements can be people, hardware, software, facilities, policies and documents. A bank is tellers, customers, a counter, opening hours and a rule that says "first come, first served". None of those serves a customer alone.

The important point is that **the value of the whole comes from the relationships between the parts**, not from the parts by themselves. That is why you can't study a system by studying each part separately: the interesting behaviour, like a queue building up, only appears when the parts work together.

## Ways to study a system
<!-- bite: c2229627-8537-4d36-9b07-98b28833c175 -->

There is a tree of choices for studying a system, and it is a favourite exam question.

1. You can experiment with the **actual system**, or with a **model** of the system.
2. If you use a model, it can be a **physical model** (a prototype or a scale model) or a **mathematical model** (equations and symbols).
3. A mathematical model can be solved by an **analytical solution** (a formula that gives the answer) or by **simulation** (run the model and watch what happens).

![A tree of the ways to study a system: the system splits into experimenting with the actual system or with a model; the model splits into a physical model or a mathematical model; the mathematical model splits into an analytical solution or a simulation.](images/ss-ways-to-study.svg)

Follow the tree from the top. Simulation sits at the bottom right: it is what you fall back on when the formula is too hard to work out, or doesn't exist at all.

## Model and simulation: the definitions
<!-- bite: 17318562-ab38-4eb8-b476-3b51bf23e26c -->

These two words carry the whole subject, so here they are carefully.

1. **Model:** A model is a representation of something, real or imagined, used in place of the real thing to understand it better. To make one you **abstract** the system: you keep the parts that matter for your question and leave out the rest.
2. **Simulation:** A simulation is the imitation of how a real-world process or system operates over a period of time. You can also say it is a way of carrying out a model over time, or an experiment done on a model instead of on the real system.

So the model is the thing you build, and the simulation is what you do with it: you set it running and watch. The bank model is a description of tellers, customers and rules; the simulation is a week of customers arriving, waiting and leaving inside it.

## Worked example 1: the bank, through the tree
<!-- bite: a95da26a-a4dd-47e8-9973-6d915ac3cb7c -->

Take the bank manager's question, "will a third teller cut the queue?", and walk it down the tree.

1. **Actual system:** hire a teller for a month and measure. Possible, but slow and costly.
2. **Model:** describe the bank instead.
3. **Physical model:** a scale model of a bank doesn't help here; the question is about time and people, not shape.
## Worked example 1 continued: the bank, the mathematical branch
<!-- bite: 445dc473-5d9e-4c59-93eb-9958c8eb17b9 -->

The mathematical model then has two ways forward.

4. **Mathematical model:** customers arrive at some rate, each teller serves at some rate.
5. **Analytical solution:** if arrivals and service follow neat patterns, a queueing formula ([[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]]) gives the average wait directly.

## Worked example 1 continued: the messy bank goes to simulation
<!-- bite: 89f0b96e-adf2-40a6-9a4e-80613f8511d1 -->

6. **Simulation:** if customers bunch up at lunchtime, some leave when the line is long, and service times are irregular, the formula no longer fits. You run the model and measure the wait.

Real systems are usually messy in exactly that way, which is why simulation is so widely used.

## Seeing worked example 1
<!-- bite: 3c36527a-fbe1-43c5-9f20-2cff2b79730e -->

![The bank question walked down the tree from the actual system to a model, then to a mathematical model, where the formula branch needs neat patterns and the simulation branch runs the messy bank.](images/ss-01-bank-trace.svg)

## Worked example 2: a hospital emergency department
<!-- bite: b25c66a6-e91b-41f2-8fe4-82a8b161e843 -->

**Setup.** A hospital wants to know how long patients wait in its emergency department. Arrivals bunch up in the evening, some patients leave before being seen, and treatment times vary a lot. Walk the same tree again:

1. **Actual system:** closing a ward to run an experiment is risky and disruptive, so no.
2. **Physical model:** a scale model of the building shows rooms, not patient flow, so no.
3. **Mathematical model:** arrival and treatment rates for the department.

## Worked example 2 continued: why the formula branch fails
<!-- bite: ed2b1e63-976c-4f6c-9a13-2d7b59f0497a -->

4. **Analytical solution:** a formula needs neat patterns, and bunching arrivals plus patients leaving break them, so no.
5. **Simulation:** run the model with the bunching and leaving in it, and measure the wait.

## Seeing worked example 2
<!-- bite: b4958e19-e726-4965-8d18-67ba234c7afb -->

![The hospital question walked down the tree: a risky ward experiment and a scale building are rejected, bunching arrivals and patients leaving break the neat patterns a formula needs, and the model is run as a simulation.](images/ss-01-hospital-trace.svg)

## Worked example 3: neat cashier patterns, the formula branch
<!-- bite: d73a4ba0-a53e-4d0e-a9d0-b5b462c13682 -->

**Setup.** A shop asks whether a second cashier would cut the wait. This time arrivals and service follow the neat patterns a standard queueing formula needs.

1. **Actual system:** hire a cashier and measure, slow and costly.
2. **Physical model:** a scale shop shows the layout, not the waiting time.
3. **Mathematical model:** arrival and service rates at the tills.

## Worked example 3 continued: the formula gives the answer
<!-- bite: b094951e-32b1-4756-b761-c389de6c1e0f -->

4. **Analytical solution:** the formula gives the average wait directly, with no sampling error.
5. **Simulation:** unnecessary here, and it would only add sampling error on top of work the formula already does.

## Seeing worked example 3
<!-- bite: 552f8399-f17c-477e-b80a-88919338dfc3 -->

![The shop question walked down the tree: with neat arrival and service patterns the mathematical model is solved by an analytical formula that gives the average wait directly, so simulation is unnecessary.](images/ss-01-shop-trace.svg)

The branch you land on depends on how messy the real system is, not on how clever the computer is. That is the next lesson's question.

## Common pitfalls
<!-- bite: 38fb4fe2-7b3f-4035-b5bc-c90e2554995b -->

1. **Mixing up model and simulation.** The model is the representation. The simulation is running it over time.
2. **Thinking simulation is the first choice.** If a formula answers the question, use the formula. Simulation is for when the analytical route fails.
3. **Studying parts on their own.** A system's behaviour comes from how the parts connect, so a model must keep those connections.
4. **Calling every computer model a simulation.** The model is what you build; the simulation is running it over time.
5. **Abstracting away the relationships.** Dropping the first-come rule changes the queue behaviour you wanted to study.
6. **Using a physical model for a time question.** A scale bank shows shape, not waiting time.

We know what simulation is. Next lesson asks the practical question: when is it better than just trying things on the real system, and when is it a waste of effort?

## Limits: what a simulation cannot promise
<!-- bite: 144ea8c9-393e-46a8-a5b4-6163dd581912 -->

- **A model is an abstraction, so it can omit what matters.** Whatever you leave out when you abstract the system cannot affect the results, even if it affects the real queue.
- **The output is only as good as the inputs and assumptions.** Wrong arrival rates or a wrong service rule give a confident, wrong answer.
- **Simulation is the fallback, not the first resort.** Where a formula fits the patterns, it is quicker and has no sampling error, as worked example 3 showed.

## Check your understanding
<!-- bite: db6e52c9-cb13-46b4-986c-da4ee7f4ba16 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e994ccf8" -->
   In the tree of ways to study a system, a mathematical model can be solved in two ways. Which two?

   - [ ] A physical model or a prototype
   - [x] An analytical solution or a simulation
   - [ ] An experiment or a survey
   - [ ] A scale model or a drawing

   <details><summary>Answer</summary>

   An analytical solution (a formula) or a simulation (running the model). Physical models and prototypes are the other branch, under "model".

   </details>

2. <!-- q: gap id="7e200114" answers="model;simulation" -->
   A ___ is a representation of a system used in place of the real thing. A ___ is the imitation of how that system operates over a period of time.

   <details><summary>Answer</summary>

   Model, then simulation. The model is what you build; the simulation is running it over time.

   </details>

3. <!-- q: mcq id="55ffb6b4" -->
   A hospital wants to know how long patients wait in its emergency department. Arrivals bunch up in the evening, some patients leave before being seen, and treatment times vary a lot. Which route on the tree fits best?

   - [ ] Experiment on the actual system by closing a ward
   - [ ] A physical scale model of the building
   - [ ] An analytical formula
   - [x] A simulation of a mathematical model

   <details><summary>Answer</summary>

   Simulation. Bunched arrivals, patients leaving and irregular treatment times break the neat assumptions a formula needs, and experimenting on a real emergency department is risky.

   </details>

4. <!-- q: open id="8bf732f3" -->
   Why can't you understand a system just by studying each of its parts separately?

   <details><summary>Answer</summary>

   A system's results come from the relationships between its parts, not from the parts alone. A queue, for example, only appears when customers, tellers and the service rule work together. Study each part on its own and that behaviour never shows up, so a model has to keep the connections.

   </details>

5. <!-- q: open id="1bf61dca" -->
   What does it mean to "abstract" a system when you build a model?

   <details><summary>Answer</summary>

   You keep the parts and relationships that matter for your question and leave out everything else. A bank model for queue length keeps arrivals, tellers and service times, and leaves out the colour of the walls.

   </details>

## Check your understanding: worked problems
<!-- bite: 4c70972c-21ca-4710-825a-1c38008f1828 -->

Work each scenario down the tree before you open the answer.

1. <!-- q: mcq id="9182f827" -->
   Engineers test a one-tenth scale bridge in a wind tunnel to see how the wind loads it. Which branch of the tree is this?

   - [x] A physical model
   - [ ] An analytical solution
   - [ ] A simulation of a mathematical model
   - [ ] Experimenting on the actual bridge

   <details><summary>Answer</summary>

   A physical model: a reduced-scale model you can touch, tested in place of the real bridge.

   </details>

2. <!-- q: mcq id="fda0572c" -->
   An airport security hall gets flight-load surges, passengers bunch at peak times, some give up and leave the line, and screening times vary a lot. Which route fits best for deciding whether to open another lane?

   - [ ] A physical scale model of the hall
   - [ ] An analytical formula with constant service times
   - [x] A simulation of a mathematical model of the hall
   - [ ] Closing the hall and measuring the real queues

   <details><summary>Answer</summary>

   Simulation. Surging, bunching arrivals, people leaving and irregular screening break the neat patterns a formula needs, and closing a real security hall to experiment would disrupt everyone.

   </details>

3. <!-- q: gap id="b0589e0b" answers="analytical solution;simulation" -->
   A mathematical model solved directly by a table or formula is an ___; the same model run and watched over time is a ___.

   <details><summary>Answer</summary>

   An analytical solution, then a simulation. The formula gives the average directly; simulation runs customers through the model and measures what happens.

   </details>

4. <!-- q: open id="7f767a77" -->
   A bakery is deciding whether a second oven would cut the morning queue. A scale model of the bakery would not help, and orders arrive in a lunchtime bunch with some customers leaving when the line is long. Walk this question down the tree and say where it lands.

   <details><summary>Answer</summary>

   Actual system: baking with a second oven for a month and measuring is slow and costly. Physical model: a scale bakery shows shelves, not waiting over time. Mathematical model: order arrival rates and baking times, with the lunchtime bunch and customers leaving built in. Analytical solution: no, because bunched arrivals and customers leaving break the neat patterns a formula needs. Simulation: yes, run the model through a busy morning with one oven and with two, and compare the waits.

   </details>

## Before moving on
<!-- bite: 36ae03c7-75dd-469e-a9f6-0f88280355dd -->

You can say what a system, a model and a simulation are, and walk a problem down the tree of ways to study a system. **Next:** [[systems-simulation/02-when-to-simulate|02 — When to Simulate]]: why experimenting on the real thing is often impossible, and what simulation costs you.

## Related
<!-- bite: 7c2d3e84-034d-4ed7-9577-73626aa277a7 -->

- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 7040f9ac-e8c0-44ed-83f5-5af3736b9961 -->

**Level:** Beginner. **Covers:** what a system is, the tree of ways to study a system, and the definitions of model and simulation.

**Where it sits:** lesson 01 of 49, the start of part 1 (systems and models).

**Source:** the author's own SSG 418 and SSG 517 study notes, section A. The diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, the bank example rebuilt as worked example 1 with two further traced tree walks (a hospital emergency department and neat cashier patterns), each example pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, and a worked-problems quiz taking the lesson from 5 to 9 questions.
