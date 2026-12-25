---
id: 8e4428c2-3ecb-4aa5-95df-44a0146895bb
---

# The Simulation Study 2: The Ten Steps, the Challenges and the Tools

**The ten-step version is a shorter list of the same simulation study, made by merging some of the textbook's twelve steps; the SSG 517 class uses it.**

## Before you start
<!-- bite: d8e496fc-64e5-4b18-b9ce-32c0a02e5e4d -->

You should have read [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1]].

After this lesson you will be able to:

1. list the ten steps of the class version, and match them to the twelve;
2. name the challenges that run through every simulation study;
3. sort simulation software into kinds and choose one for a job.

## What the ten-step version is
<!-- bite: 67566106-c569-4bb4-938f-0e7df57b36be -->

[[systems-simulation/09-the-simulation-study-1|Lesson 09]]'s twelve steps came from the textbook. But some texts use ten: is that the same study? It is, and an exam may ask for either. This lesson gives the ten, shows exactly where they merge the twelve, then covers two things every study meets whatever list you use: the challenges, and the choice of software.

## Think of it like this
<!-- bite: 69a3b157-a3c3-4251-abd6-e17a258528a2 -->

Think of packing for a trip with two lists. One list names every single thing to pack in its own line. The other says "washbag" once and trusts you to put the toothbrush, soap and razor inside it. Both lists get you packed; the short one just merges lines that always travel together.

The ten steps merge the twelve the same way: design, production runs and more runs always travel together inside experimentation. **Where the analogy stops working.** Merging lines on a list does not merge the work. Step 9 still contains all of step 8's designing and step 10's precision check inside it; the short list is a memory aid, not a shortcut.

## Terms used in the ten-step study
<!-- bite: 0ab3e640-6c72-464c-bb8f-e8b9dd75a18d -->

1. **Formulation:** This is designing the model: its structure, logic, assumptions, equations, approach and software tool.
2. **Implementation:** This is also called translation. It is building the model in the chosen software, including coding, testing and documenting.
3. **Experimentation:** This is running the model under different scenarios to answer the problem, including analysis and optimisation.
4. **Communication:** This is presenting the model and its results to the audience who must act on them.
5. **Scalability:** This is whether a model still runs usefully as it grows bigger.
6. **Sensitivity:** This is how much the results move when uncertain inputs or parameters move.

## The ten steps
<!-- bite: 9f025e70-4010-4506-81c7-2013db43d29d -->

1. **Problem definition:** identify the basic problem or question the model must answer.
2. **Setting of objectives:** define the criteria the system must optimise or satisfy.
3. **Model conceptualisation (system analysis):** analyse the system's components, variables, parameters, relationships, outputs and behaviours.
4. **Data collection:** gather and process the data needed to describe the system.
5. **Model formulation:** design the model: structure, logic, assumptions, equations, the modelling approach and the software tool.
## The ten steps: building and using the model
<!-- bite: 8aec2899-6c14-41fe-a30e-24dc81dea8c8 -->

The second half builds, checks, runs and presents the model.

6. **Model implementation (translation):** build it in the chosen software, including coding, testing and documenting.
7. **Model verification:** check it is implemented correctly and completely. Did we build it right?
8. **Model validation:** check it is accurate and credible enough to stand for the real system. Did we build the right model?
9. **Model experimentation:** run it under different scenarios to answer the problem, including analysis and optimisation.
10. **Documentation and communication:** present the model and its results to the audience.

Steps 1 to 3 belong together: they are the "understand the problem" block. A memory hook: **define, aim, analyse, gather, formulate, build, verify, validate, experiment, communicate.**

## How the two lists line up
<!-- bite: 5bdbed7d-8c90-42c0-99d7-5a1ff4db62a9 -->

The model-building core is the same in both. The ten-step version merges at the two ends, and splits one step in the middle.

| Ten steps | Twelve steps |
| --- | --- |
| 1 Problem definition | 1 Problem formulation |
| 2 Setting of objectives | 2 Objectives and overall design |
| 3 Conceptualisation | 3 Conceptualisation |
| 4 Data collection | 4 Data collection |
| 5 Formulation, 6 Implementation | 5 Translation |
| 7 Verification | 6 Verification |
| 8 Validation | 7 Validation |
| 9 Experimentation | 8 Experimental design, 9 Production runs, 10 More runs |
| 10 Documentation and communication | 11 Documentation, 12 Implementation |

## How the topics of this subject connect
<!-- bite: fc2a6b10-90c7-46fe-896e-99a43fac9da8 -->

The steps also give the order of this subject. Each link feeds the next:

1. **Problem and system definition:** what question, and what's inside the boundary? ([[systems-simulation/01-what-simulation-is|lesson 01]]–[[systems-simulation/10-the-simulation-study-2|lesson 10]])
2. **Model building:** inputs, outputs, relationships and rules ([[systems-simulation/27-model-building-1|lesson 27]]–[[systems-simulation/28-model-building-2|lesson 28]])
3. **Data and input analysis:** the distributions that describe the randomness ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/32-collecting-and-preparing-data|lesson 32]])
4. **Random numbers:** turning those distributions into numbers a computer can make ([[systems-simulation/18-random-numbers-1|lesson 18]]–[[systems-simulation/24-monte-carlo-simulation|lesson 24]])
5. **Build and run:** a discrete-event model, such as a queue ([[systems-simulation/11-discrete-event-simulation|lesson 11]]–[[systems-simulation/17-the-mmc-queue|lesson 17]] and [[systems-simulation/37-arena-1|lesson 37]]–[[systems-simulation/40-arena-4|lesson 40]])
6. **Verify and validate:** built right, and the right model? ([[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/35-verification-and-validation-3|lesson 35]])
7. **Experiment, analyse, recommend:** replications, confidence intervals, comparisons ([[systems-simulation/36-output-analysis|lesson 36]])

If one link is weak, everything after it is weak. That is the idea behind **garbage in, garbage out**.

## The challenges
<!-- bite: 8b7a8b5b-8afc-4547-8f09-9f9a99296bd0 -->

Both courses name the same challenges, which apply at every step:

1. **Data availability and quality:** the data may be missing, thin or messy.
2. **Model complexity and realism:** more realism means more to build, check and explain.
3. **Uncertainty and sensitivity:** random inputs and uncertain parameters make results vary.
4. **Scalability and efficiency:** big models can take a long time to run.
5. **Usability and accessibility:** the people who need the model must be able to use and trust it.
6. **Communication of results:** presenting random, technical results to managers. This one is often stressed.

## Simulation software
<!-- bite: 4316b257-ce76-44e2-a68a-087ec71146ee -->

Software can be sorted four ways:

1. **General purpose** (MATLAB, Python, Excel) or **specific purpose** (Arena, Stella, NetLogo).
2. **Graphical** (Simulink, AnyLogic, Vensim) or **textual** (R, C++, Java).
3. **Discrete-event** (Arena, SimPy, SimEvents) or **continuous** (Stella, Simulink, Berkeley Madonna).
4. **Desktop** or **web based**.

Choose by the type of system, the level of detail you need, the purpose, your budget and your experience. Good software gives ready-made building blocks, input and output analysis tools and animation, so models are built and checked faster, and results are easier to show to stakeholders.

## Worked example 1: a clinic study on the ten steps
<!-- bite: 2a332749-e02e-46ad-b45c-fe73fddbe7a9 -->

**Setup.** A clinic asks whether a fourth doctor at night would cut waiting. Run the ten steps on it, in order.

1. **Define, aim, analyse (steps 1–3):** the problem is night waiting; the objective is a criterion such as average wait; conceptualise arrivals, doctors and the emergencies-first rule.
2. **Gather and formulate (steps 4–5):** collect arrival and consultation data, then design the model with its assumptions and choose the software.

## Worked example 1 continued: build, check, experiment
<!-- bite: 58ee1612-6c16-481c-b7bc-ecee5563aa75 -->

3. **Build and check (steps 6–8):** implement the model, verify it was built right, then validate it against the clinic's real waits.
4. **Experiment and communicate (steps 9–10):** run three-doctor and four-doctor scenarios, analyse the waits, and present the comparison to the people who must fund the post.

## Seeing worked example 1
<!-- bite: 5952502a-79ab-4830-a672-715956a676af -->

![The ten steps of the simulation study in order: problem definition, objectives, conceptualisation, data collection, formulation, implementation, verification, validation, experimentation, and documentation and communication.](images/ss-08-ten-steps.svg)

## Worked example 2: translating between the two lists
<!-- bite: 148cfbca-7631-45af-af05-fc035f6871a9 -->

**Setup.** An answer was written up with the twelve steps, and the exam expects the ten. Translate it without losing a step.

1. **The core matches one-to-one:** steps 1–4 are the same in both lists, and verification and validation follow in both.
2. **One split:** twelve-step translation (step 5) becomes formulation plus implementation (steps 5 and 6), because designing the model and coding it are now named separately.

## Worked example 2 continued: the two merges
<!-- bite: 23872009-1403-4dfa-98a6-f341e9ec3788 -->

3. **One merge:** experimental design, production runs and more runs (12 steps 8–10) merge into experimentation (10 step 9). The precision loop does not vanish; it lives inside step 9.
4. **The other merge:** documentation and implementation (12 steps 11–12) merge into documentation and communication (10 step 10), ending in telling people rather than acting.

## Seeing worked example 2
<!-- bite: 14514f08-554b-457c-85b1-d58eba882623 -->

![Where the ten steps merge and split the twelve: translation splits into formulation and implementation, design with runs and more runs merge into experimentation, and documentation with implementation merge into documentation and communication.](images/ss-08-mapping.svg)

## Worked example 3: choosing software for two jobs
<!-- bite: e13a02d2-3e30-484e-a7c4-18ecaab492e8 -->

**Setup.** One team has two jobs: heat flowing through a furnace wall, and a bank queue of arriving customers. Choosing by habit gives one tool for both; choosing by the lesson's criteria gives two.

1. **Furnace heat:** a continuous process ([[systems-simulation/07-types-and-components-of-simulation-models|lesson 07]]), needing a continuous tool such as Simulink, not a discrete-event package.
2. **Bank queue:** arrivals and departures at instants, needing a discrete-event tool such as Arena or SimPy.

Detail, purpose, budget and experience then choose within each kind. The type of system decides first.

## Seeing worked example 3
<!-- bite: 7a227b86-c91e-4d74-827b-25187895bf61 -->

![Choosing simulation software by the job: furnace heat is continuous and suits Simulink, a bank queue is discrete-event and suits Arena or SimPy, and the type, detail, purpose, budget and experience decide before habit does.](images/ss-08-choose-tool.svg)

## Common pitfalls
<!-- bite: 596b4369-af2d-4402-9b09-0d65961b2a1e -->

1. **Mixing the two lists in one answer.** Pick one and use it all the way through.
2. **Leaving out communication.** Both lists end with telling people; the ten-step version names it outright.
3. **Choosing software by habit.** A continuous process doesn't belong in a discrete-event package.
4. **Reading experimentation as only running.** Step 9 also contains the design, the analysis, the optimisation and the precision check.
5. **Choosing by looks or fashion.** Budget and experience are criteria too; a powerful tool nobody can build in is the wrong tool.
6. **Presenting one run as an exact answer.** Random results need ranges; managers who get a single number were not communicated with, only handed a guess.

That completes the overview. Next lesson starts the core of SSG 517: discrete-event simulation, and how a computer jumps from one event to the next.

## Limits: merging steps does not merge the work
<!-- bite: 7e37df09-0df3-4d05-805c-c686b8e0146a -->

- **The ends of the lists differ.** The twelve end by putting the answer into practice; the ten end by communicating it. Say which list you are using and stay on it.
- **Challenges survive every merge.** Missing data, sensitivity and communication problems are inside step 9 and step 10, unnamed when the lists merge them.
- **Software criteria can conflict.** The best-typed tool may exceed the budget or the team's experience, and that trade-off belongs in the answer.

## Check your understanding
<!-- bite: 3278e43d-ac6e-4096-9de0-d727cb72742a -->

Try each one before you open the answer.

1. <!-- q: mcq id="ab767319" -->
   In the ten-step version, which single step covers the twelve-step list's experimental design, production runs and more runs?

   - [ ] Model formulation
   - [ ] Model validation
   - [x] Model experimentation
   - [ ] Documentation and communication

   <details><summary>Answer</summary>

   Model experimentation, step 9: running scenarios, analysing and optimising.

   </details>

2. <!-- q: gap id="21c25187" answers="verification;validation" -->
   "Did we build it right?" is the question of model ___. "Did we build the right model?" is the question of model ___.

   <details><summary>Answer</summary>

   Verification, then validation.

   </details>

3. <!-- q: mcq id="54e099ad" -->
   A team needs to model heat flowing through a furnace wall, a continuous process. Which tool suits it best?

   - [ ] Arena
   - [ ] SimPy
   - [x] Simulink
   - [ ] GPSS

   <details><summary>Answer</summary>

   Simulink, a continuous simulation tool. Arena, SimPy and GPSS are discrete-event.

   </details>

4. <!-- q: open id="8644d4db" -->
   Explain "garbage in, garbage out" using the chain of topics in this lesson.

   <details><summary>Answer</summary>

   Each link feeds the next: the problem shapes the model, the data shapes the input distributions, the distributions shape the random numbers, and the run produces results. If one link is poor, for example the input data is wrong, every later link inherits the error, so the results are wrong however good the model and software are.

   </details>

5. <!-- q: open id="71356574" -->
   Name three of the challenges common to all simulation studies, with a one-line example of each.

   <details><summary>Answer</summary>

   Any three, for example. Data quality: a hospital's records miss the patients who left before being seen. Complexity: modelling every machine part makes the model too slow to check. Uncertainty: random arrivals give different results each run. Communication: managers want one number, but the model gives a range.

   </details>

## Check your understanding: worked problems
<!-- bite: 146ac67d-3a67-47f9-90c1-7171cd119119 -->

Work from the steps themselves before you open the answer.

1. <!-- q: mcq id="44671785" -->
   A team using the ten steps decides, before running anything, how long each run will last and how many runs each alternative needs. Which step is that decision part of?

   - [ ] Model formulation
   - [ ] Model validation
   - [x] Model experimentation
   - [ ] Documentation and communication

   <details><summary>Answer</summary>

   Model experimentation, step 9. It merges the twelve steps' experimental design, production runs and more-runs check, so the design of the runs lives inside it.

   </details>

2. <!-- q: gap id="a8d64212" answers="communicate" -->
   The class memory hook runs: define, aim, analyse, gather, formulate, build, verify, validate, experiment, ___.

   <details><summary>Answer</summary>

   Communicate. The tenth step is documentation and communication: presenting the model and its results to the audience.

   </details>

3. <!-- q: mcq id="4e7de0b5" -->
   A study must show how a flu spreads person to person, each contact following simple rules. Which kind of tool suits it best?

   - [ ] Arena, because it draws modules
   - [ ] Simulink, because it is graphical too
   - [x] NetLogo, built for agent-based models
   - [ ] A discrete-event queueing package

   <details><summary>Answer</summary>

   NetLogo. The behaviour comes from individuals reacting to each other, which is agent-based, and NetLogo is a specific-purpose agent-based tool. Arena and the queueing packages are discrete-event.

   </details>

4. <!-- q: open id="560d63de" -->
   A hospital simulation gives managers a different average wait on every run, and the managers demand one number to put in a report. Name two of the common challenges in this situation and say how each shows up.

   <details><summary>Answer</summary>

   Uncertainty and sensitivity: the inputs are random, so the outputs vary from run to run, and the honest answer is an average with its variation, not a single run's number. Communication of results: managers need a decision-ready figure, so the team must present the range and what it means for the decision (for example, "a fourth doctor cuts the average wait, on every run we made"), rather than handing over one run or refusing to summarise at all.

   </details>

## Before moving on
<!-- bite: 70be6d25-f409-4e65-9c8d-11934fbee4f2 -->

You can give the ten steps, map them onto the twelve, name the challenges and choose a tool. **Next:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

## Related
<!-- bite: 432f3da1-b587-4245-8a3e-24e96b953ea8 -->

- Previous: [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1]] — the twelve steps in four phases, and their loops.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: df1a105e-bda9-4ee1-9ae3-d04f2eb4e1f9 -->

**Level:** Beginner. **Covers:** the ten-step class version, how it maps onto the twelve steps, how the topics of the subject connect, the challenges, and kinds of simulation software.

**Where it sits:** part 2 of 2 on the simulation study.

**Source:** the author's own SSG 418 and SSG 517 study notes, sections 1 and D.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and a numbered terms list, three traced worked examples (a clinic study on the ten steps, the twelve-to-ten translation, and software chosen for a furnace and a bank queue) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
