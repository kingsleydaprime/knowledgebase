# Systems Simulation

## What systems simulation is

Systems simulation is building a model of a real or planned system on a computer and running it over time, so you can see how the system behaves and compare ways of running it without touching the real thing.

You've seen the questions it answers. Would a third teller cut the bank queue? How many beds does the hospital need on a busy night? Will the new traffic lights clear the junction faster? Trying each idea on the real bank, hospital or road would be slow, costly or dangerous. A simulation tries them on a model instead, in seconds.

## What you'll be able to do

By the end you will be able to:
- say what a system, a model and a simulation are, and when simulation is the right tool;
- plan a simulation study from the problem to the recommendation;
- simulate a queue by hand, and use the formulas for one and several servers;
- make random numbers, test them, and turn them into the times a model needs;
- build discrete-event models in GPSS/H and in Arena;
- choose input distributions from real data, including messy data;
- check that a model is built right and is the right model, and read its random output properly.

## Where to start

No background is needed beyond school maths and basic probability. **Start with 01** and read in order. Parts 1 and 2 (lessons 01 to 10) give the vocabulary for everything else. Part 3 (queues) and part 4 (random numbers) are the core of the calculation questions. Parts 7 and 8 (input analysis and verification and validation) are the core of the case questions.

If you're revising for the SSG 418 or SSG 517 exam, the [[systems-simulation/ssg-517-question-bank|question bank]] points each past question to its lesson.

### Part 1: Systems and models

0. [[systems-simulation/00-introduction|00 — Introduction to Systems Simulation]]: what systems simulation is, when a model beats trying the real thing, the nine-part route, and what to have ready before 01.
1. [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]]: what a system, a model and a simulation are, and the ways to study a system.
2. [[systems-simulation/02-when-to-simulate|02 — When to Simulate]]: why experimenting on the real thing often fails, and what simulation gives and costs.
3. [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]: the types of system, and the five parts used to describe any system.
4. [[systems-simulation/04-modelling-1|04 — Modelling 1: Why We Model and How Purpose Shapes the Model]]: why we build models, and why the question decides what the model keeps.
5. [[systems-simulation/05-modelling-2|05 — Modelling 2: Mathematical Models From First Principles]]: writing a model as equations from physical laws.
6. [[systems-simulation/06-models-of-technical-systems|06 — Models of Technical Systems]]: second-order RLC circuits, the pendulum on a moving support, damping, and linearising a tank.
7. [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]]: the five kinds of simulation model and what they are built from.
8. [[systems-simulation/08-system-dynamics-and-causal-loops|08 — System Dynamics: Stocks, Flows and Causal Loops]]: causal loop diagrams, reinforcing and balancing loops, stocks and flows, and Euler steps by hand.


### Part 2: The simulation study

9. [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1: The Twelve Steps]]: the twelve steps of a study, from the problem to putting the answer into practice.
10. [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2: The Ten Steps, the Challenges and the Tools]]: the ten-step class version, the challenges every study meets, and choosing software.

### Part 3: Discrete-event simulation and queues

11. [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]]: how a simulation jumps from one event to the next.
12. [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1: Configurations and Characteristics]]: what a queue is, its layouts and its characteristics.
13. [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2: Behaviour, Discipline and Kendall's Notation]]: customers who leave or switch lines, who goes next, and a short code for any queue.
14. [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1: The Performance Measures]]: the numbers a queue is judged by, and how to work them out.
- [[systems-simulation/checkpoint-1|Checkpoint 1: Systems, Models and Measuring a Queue]]: a 1-hour test on everything in lessons 01 to 14.
15. [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2: A Hand Simulation]]: a full queue simulated by hand on paper.
16. [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]]: the law linking crowd size to waiting time, and the formulas for one server.
17. [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]]: the formulas when several servers share one line.

### Part 4: Random numbers and Monte Carlo

18. [[systems-simulation/18-random-numbers-1|18 — Random Numbers 1: What Makes a Number Random]]: what makes a number random, and what a good generator needs.
19. [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2: The Linear Congruential Method]]: making random numbers with one multiply, one add and a remainder.
20. [[systems-simulation/20-random-numbers-3|20 — Random Numbers 3: Period, Combined Generators and Streams]]: how long a generator runs before repeating, and separate streams for fair comparisons.
21. [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1: Hypothesis Tests and the Kolmogorov-Smirnov Test]]: checking random numbers with a hypothesis test, starting with Kolmogorov-Smirnov.
22. [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2: Chi-Square and Autocorrelation]]: two more checks: chi-square for spread and autocorrelation for patterns.
23. [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]]: turning random numbers into exponential times or values from a table.
24. [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]]: estimating hard quantities by sampling many times and averaging.

### Part 5: GPSS/H

25. [[systems-simulation/25-gpss-1|25 — GPSS/H 1: Transactions, Resources and Blocks]]: the SSG 418 simulation language: moving transactions, resources and blocks.
- [[systems-simulation/checkpoint-2|Checkpoint 2: Queues, Random Numbers and GPSS/H Begins]]: a 1-hour test on everything in lessons 01 to 25.
26. [[systems-simulation/26-gpss-2|26 — GPSS/H 2: Two Complete Models]]: two complete GPSS/H models, a drill and a telephone exchange.
27. [[systems-simulation/50-gpss-3|50 — GPSS/H 3: Priorities, Interruptions and a Timer]]: who goes first, who may barge in, and stopping by the clock.

### Part 6: Building a model

28. [[systems-simulation/27-model-building-1|27 — Model Building 1: The Eight Steps and the Questions to Ask]]: the eight model-building steps, and the questions to ask first.
29. [[systems-simulation/28-model-building-2|28 — Model Building 2: The Production Control Case]]: a packaging-and-warehouse case worked through.

### Part 7: Input analysis and data

30. [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1: Garbage In, Garbage Out, and the Four Steps]]: why wrong inputs ruin a model, and the four steps for getting them right.
31. [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2: Choosing a Distribution]]: choosing the right distribution for each random input.
32. [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3: Four Common Data Challenges]]: handling data that is thin, lumpy, changing over time or correlated.
33. [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]: where the data comes from, and cleaning it before you use it.

### Part 8: Verification, validation and output

34. [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1: Built Right, and the Right Model]]: checking the model was built as designed.
35. [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2: Validation Methods and Calibration]]: checking the model matches reality, and adjusting it until it does.
36. [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3: Errors, Bounds of Validity and Credibility]]: the ways a decision about a model can go wrong, and why a model is valid only over a range.
37. [[systems-simulation/36-output-analysis|36 — Output Analysis]]: reading random results with replications and confidence intervals.

### Part 9: Arena

38. [[systems-simulation/37-arena-1|37 — Arena 1: The Environment, Modules and Functions]]: the Arena screen, its modules and its functions.
- [[systems-simulation/checkpoint-3|Checkpoint 3: Data, V&V, Output and Arena Begins]]: a 1-hour test on everything in lessons 01 to 37.
39. [[systems-simulation/38-arena-2|38 — Arena 2: How Time Works and the Activity Diagram]]: how Arena moves time, and sketching a model before building it.
40. [[systems-simulation/39-arena-3|39 — Arena 3: Building and Running a Single-Server Queue]]: building and running a one-teller bank, and checking it against theory.
41. [[systems-simulation/40-arena-4|40 — Arena 4: Branching, Balking and Arena's Other Tools]]: branching paths, customers who give up, and Arena's analysis tools.
42. [[systems-simulation/41-slx|41 — SLX]]: the SLX simulation language.
43. [[systems-simulation/42-promodel|42 — ProModel]]: building a model in ProModel.
44. [[systems-simulation/43-extend|43 — Extend]]: building a model in Extend (ExtendSim).
45. [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]]: why and how a simulation is animated.
46. [[systems-simulation/45-animation-software|45 — Animation Software]]: the software used to animate a system model.
47. [[systems-simulation/46-proof-animation|46 — Proof Animation]]: animating a simulation in Proof Animation.
48. [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]]: simulating systems that change smoothly, with differential equations.
49. [[systems-simulation/48-continuous-system-simulation-languages|48 — Continuous System Simulation Languages]]: CSMP and other languages for continuous models.
50. [[systems-simulation/49-simulation-with-anylogic|49 — Simulation with AnyLogic]]: building and running a model in AnyLogic. *Coming soon.*

### Exam support (SSG 418 and SSG 517)

- [[systems-simulation/ssg-517-question-bank|SSG 418 and SSG 517 question bank]]: the 2025/26 and 2024/25 SSG 517 papers, the SSG 418 practice questions and likely questions, unsolved, each pointing to the lesson that teaches it.

## Test yourself

- **Question bank**: [[systems-simulation/ssg-517-question-bank|SSG 418 and SSG 517 Question Bank]]: the collected past papers and practice questions, unsolved, plus new solved practice for every part of the subject, each pointing to the lesson that teaches it.
- **Checkpoint exams**: 1-hour papers after lessons 14, 25 and 37, each covering everything so far. Each sits in the lesson list above at the end of its lessons: [[systems-simulation/checkpoint-1|Checkpoint 1]], [[systems-simulation/checkpoint-2|Checkpoint 2]] and [[systems-simulation/checkpoint-3|Checkpoint 3]].

The mock exams are on the course pages, because they follow each course's paper: 3 for [[old-unilag-systems-engineering/400l/ssg-418-systems-simulation-i|SSG 418 Systems Simulation I]] (the real 2023/24 paper, then 2 of ours) and 4 for [[old-unilag-systems-engineering/500l/ssg-517-systems-simulation-ii|SSG 517 Systems Simulation II]] (the real 2025/26 and 2024/25 papers, then 2 of ours).

The 3 mocks of [[old-unilag-systems-engineering/500l/ssg-529-systems-animation|SSG 529 Systems Animation]] test the animation lessons.

## Key ideas to remember

Once you've read the lessons, these are the points worth keeping. Each links to where it's explained.

1. **Simulate only when simpler routes fail.** If a formula or common sense answers it, use that. → [[systems-simulation/02-when-to-simulate|02]]
2. **An attribute belongs to one entity; a state variable describes the whole system.** → [[systems-simulation/03-systems-and-their-components|03]]
3. **The clock jumps from event to event.** Nothing happens in between. → [[systems-simulation/11-discrete-event-simulation|11]]
4. **A customer starts service at the later of their arrival and the previous departure.** → [[systems-simulation/14-measuring-a-queue-1|14]]
5. **L = λW holds for almost any queue,** and queues explode as utilisation nears 1. → [[systems-simulation/16-littles-law-and-the-mm1-queue|16]]
6. **Random numbers must be uniform and independent,** and passing a test is not proof. → [[systems-simulation/21-testing-random-numbers-1|21]]
7. **Garbage in, garbage out.** Collect input data, not performance data, and model changing rates and correlation. → [[systems-simulation/29-input-analysis-1|29]]
8. **Verification: built right. Validation: the right model.** And a model is valid only over a range. → [[systems-simulation/33-verification-and-validation-1|33]]
9. **One run proves nothing.** Use replications and confidence intervals. → [[systems-simulation/36-output-analysis|36]]

## Related

- [[operations-research/index|Operations Research]]: queueing theory, inventory and simulation for decisions.
- [[systems-engineering/index|Systems Engineering]]: managing big systems through their whole life.
- [[engineering-design-and-prototyping/index|Engineering Design and Prototyping]]: designing the systems a simulation tests.

---

## About this course

- **Size:** 50 lessons and a question bank.
- **History:** written in November 2026 from the author's own study notes for SSG 418 (Systems Simulation 1) and SSG 517 (Systems Simulation 2), which merge his class notes, lecture slides, the Banks, Carson, Nelson and Nicol textbook, the Kelton Arena textbook and past questions.
- **Corrections:** the GPSS/H handout's drill model printed `GENERATE 10.0,2.5`, which matches neither the question nor the report; lesson 26 uses 15,4.5. The notes' M/M/c worked example left out a 2! and gave P0 = 0.130; lesson 17 shows the corrected P0 = 0.2.
- **Not in the class notes:** the M/M/c formulas (standard theory, added because the notebook photos were unreadable), the Pollaczek-Khinchine check in lesson 39, the autocorrelation formulas in lesson 22 and the t-based confidence interval in lesson 36 are standard textbook material. Worked examples marked "added for this lesson" are new too. Check them against a textbook.
- **Diagrams** come from `scripts/diagrams/systems_simulation.py`, which also checks the worked numbers in the lessons.
