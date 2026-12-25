---
id: 8cff0a2f-6000-4581-abd5-b2e54a220a59
---

# Model Building 1: The Eight Steps and the Questions to Ask

**Model building is the sequence of steps that turns a real problem into a model you can run and trust.**

## Before you start
<!-- bite: acc1351c-1ca5-4c01-9538-0b2ea26d17cb -->

You should have read [[systems-simulation/26-gpss-2|26 — GPSS/H 2]] and [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]].

After this lesson you will be able to:

1. list the eight model-building steps and what each produces;
2. carry out step 1, problem analysis, as a sequence of questions;
3. write good study questions for a system, starting with What, How, Why, Can, Does and Should.

## What model building is
<!-- bite: bc9ad457-7345-490f-b12a-46bc70d9ffd7 -->

[[systems-simulation/26-gpss-2|Lesson 26]] ended with two finished models. But how do you turn a messy problem into one? [[systems-simulation/09-the-simulation-study-1|Lesson 09]] and [[systems-simulation/10-the-simulation-study-2|lesson 10]] gave the twelve-step and ten-step versions of the whole study. This lesson uses an eight-step version, which is the same journey seen from the modeller's desk. Each step feeds the next, and you often go back a step when something doesn't fit.

This lesson covers the eight steps and goes deep on the first one, because exam case questions mostly test it.

## Think of it like this
<!-- bite: 8e09f37b-3109-43aa-aa82-73db37f82585 -->

Think of hosting a big celebration from a vague wish to "feed everyone well". You first ask what the day must achieve and for how many people, then you gather the shopping list, cook, taste the food against the recipe, ask a trusted friend whether it tastes right, serve it, and only then decide what to change next time.

Model building is that journey with discipline: questions before shopping, tasting before serving, and written recommendations at the end. **Where the analogy stops working.** A recipe is tested once and then trusted, while a model is a proposal that keeps being compared with reality — validation and calibration may send you back to the shopping list more than once.

## Terms used in model building
<!-- bite: 04892ce7-0f85-4fac-b44d-7f0ff1bea306 -->

1. **Model building:** This is the sequence of steps that turns a real problem into a model you can run and trust.
2. **Problem analysis:** This is step 1: studying the problem, its parameters, measures and rules, and writing them down clearly.
3. **Performance measure:** This is a number the study judges by, such as average waiting time or machine utilisation.
4. **Flow diagram:** This is a drawing showing logic and the order of decisions, such as renewable power before battery before grid.
5. **State chart:** This is a drawing of the modes equipment moves between, such as a battery charging, discharging or idle.
6. **Entity-relationship model:** This is a drawing of how data and components relate, such as generators, loads and meters with their attributes.

## The eight steps
<!-- bite: 8dd5e56a-f05a-4d51-bdef-a45fe4973aa6 -->

1. **Problem analysis and information collection.** Study the problem: the input parameters, the performance measures you care about, how parameters and variables relate, and the rules for how the parts operate. Write it down as flow diagrams, hierarchy trees, a narrative, or whatever communicates best.
2. **Data collection.** Gather data to estimate the input parameters, and make assumptions about the distributions of the random variables. This leads into input analysis ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]]).
3. **Model construction.** Build the model and implement it as a computer program, for example in Arena.
4. **Model verification.** Check it is built correctly: it matches its specification and does what it should.
## The eight steps: checking and using the model
<!-- bite: 01925df4-f9f6-4de5-8cb6-c34e5ca3a6cc -->

The last four steps check the model against reality, then use it.

5. **Model validation.** Treat every model as a proposal until it has been checked against the real system's measurements.
6. **Designing and running experiments.** Once it is judged valid, design the runs (length, replications, scenarios) and run them.
7. **Output analysis.** Analyse the results logically and statistically, for example to pick the best of several designs.
8. **Final recommendations.** Turn the analysis into recommendations for the real problem.

Steps 4 and 5 get their own part ([[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/35-verification-and-validation-3|lesson 35]]), because they are where credibility is won or lost.

## Step 1 in practice
<!-- bite: 63582125-4b25-4a50-95c6-caeb6a40638e -->

Problem analysis follows this sequence:

1. Identify the system of interest, and decide the performance measures you care about.
2. Generate likely questions, decide which one you want to answer, then define the problem.
3. List all the components of the system, and write down its assumptions and properties.
4. Draw a complete flow chart showing every parameter needed.
5. Decide the input parameters, then collect the data.

Notice the order. You don't collect data first and look for a question later; the question decides what data you need.

## Ways to write the model down
<!-- bite: 94a42047-d2f3-4015-a2f5-e336a99c99e5 -->

Step 1 says to write the problem down in whatever form communicates best. Three representation techniques come up in the exam, each suited to a different job:

1. **Flow diagram:** use it when the logic and the order of decisions matter. In a microgrid: use renewable power first, then the battery, then the grid.
2. **State chart:** use it when equipment moves between modes. A battery is charging, discharging or idle; the grid connection is connected or islanded.
3. **Entity-relationship model:** use it when you need to show how the data and components relate, such as generators, loads and meters and their attributes.

## Worked example 1: the job shop through all eight steps
<!-- bite: 725b734f-ef9a-4cc7-9c4f-a40607642ff2 -->

**Setup.** A job shop makes products A and B on machines M1, M2, M3 with different routes. Trace the eight steps on it.

1. **Problem analysis (step 1):** the system is the shop; measures are machine utilisations and job time in system; write the routes and rules down.
2. **Data collection (step 2):** processing times per machine and product, arrival pattern of jobs, breakdown data if any.

## Worked example 1 continued: build, then earn trust
<!-- bite: 2ebb77b6-7cd8-4b53-92b2-d5210694e448 -->

3. **Construction and verification (steps 3–4):** build the program, then check it does what the shop description says — one product at a time traced by hand.
4. **Validation (step 5):** compare utilisations and job times with the real shop's records; a model that cannot reproduce M2's queue is a proposal, not evidence.

## Worked example 1 continued: experiments and advice
<!-- bite: d2f368ff-9e99-4abf-941e-b145cb353db7 -->

5. **Experiments (step 6):** run the current routing against a changed routing and against adding a machine.
6. **Output analysis and recommendations (steps 7–8):** pick the change on the measures from step 1, and write the recommendation with its evidence.

## Seeing worked example 1
<!-- bite: ec7bae18-ee12-4d0a-ba79-285197772145 -->

![The eight model-building steps in order: problem analysis and information collection, data collection, model construction, verification, validation, designing and running experiments, output analysis, and final recommendations.](images/ss-25-eight-steps.svg)

## Worked example 2: step 1 on a clinic's evening queue
<!-- bite: 5a1a2219-49c9-4792-8b31-5daaec2df45f -->

**Setup.** Run the step‑1 sequence itself on a clinic whose evening waiting room overflows.

1. **Identify and measure:** the system is arrivals to departure; measures are average wait and the longest wait.
2. **Questions, then problem:** generate questions (when does the queue form? which station blocks?), pick the evening surge as the problem to answer.
3. **Components and assumptions:** patients, triage, doctors, lab; assume emergencies jump the queue, say so in writing.

## Worked example 2 continued: draw it before collecting
<!-- bite: 1e18324f-6699-483f-8f0f-eaf74cd0e575 -->

4. **Flow chart:** draw every parameter the chart needs — arrival rates by hour, service at each station, routing probabilities.
5. **Decide inputs, then collect:** only now collect, hour by hour, because the chart shows exactly which numbers are missing.

## Seeing worked example 2
<!-- bite: 1e3eb2af-b226-439f-bd27-0a118da96beb -->

![The step 1 problem-analysis sequence: identify the system and decide its performance measures, generate likely questions and define the problem, list components with assumptions and properties, draw a complete flow chart of parameters, then decide the inputs and collect the data.](images/ss-25-step1-flow.svg)

## Worked example 3: choosing how to write a microgrid down
<!-- bite: 4d4b06ca-91f2-4baf-8c45-1ac19b8cc740 -->

**Setup.** A microgrid study needs three different writings. Match each job to its picture.

1. **Decision order — use renewable first, then battery, then grid:** this is logic in sequence, so a **flow diagram**.
2. **Battery modes — charging, discharging, idle; grid connected or islanded:** modes over time, so a **state chart**.

## Worked example 3 continued: relations get the third picture
<!-- bite: 621badd3-88a2-40d2-8e59-f6424ca74c64 -->

3. **Generators, loads and meters with their capacities and readings:** this is how data relates, so an **entity-relationship model**.

One problem, three pictures, each earning its place by the question it answers.

## Seeing worked example 3
<!-- bite: 061d4418-c8dd-4e22-aef8-b94152687eae -->

![Three ways to write a model down in step 1 matched to their jobs: a flow diagram when logic and decision order matter, a state chart when equipment moves between modes such as a battery charging, idle or discharging, and an entity-relationship model when data and components and their relations must be shown.](images/ss-25-representations.svg)

## Worked example 4: writing good study questions
<!-- bite: 166d9c56-3f80-47b4-bbfb-d48745a936b0 -->

An exercise: a job shop makes two products, A and B, on three machines, M1, M2 and M3, with different routes and processing times. Write six relevant questions.

A good set starts with **What, How, Why, Can, Does and Should**:

1. **What** is the utilisation of each machine?
2. **How** long does a job spend in the system?
3. **Why** do jobs queue at M2?
4. **Can** a different routing reduce delay?
5. **Does** a breakdown at one machine block the others?
6. **Should** we add a machine?

The six words push you from describing the system (What, How), through understanding it (Why, Does), to deciding (Can, Should), which is where the value is.

## Seeing worked example 4
<!-- bite: a9c897cf-8826-4256-90b5-cf3a4aefa3cb -->

![Six study questions for a job shop making products A and B on machines M1, M2 and M3, one per starting word: What is each machine utilisation, How long does a job spend in the system, Why do jobs queue at M2, Can different routing reduce delay, Does a breakdown block the others, and Should a machine be added.](images/ss-25-six-questions.svg)

## Common pitfalls
<!-- bite: b9d903ef-75e8-4805-8df3-55ceed50c76a -->

1. **Collecting data before defining the problem.** You end up with the wrong data.
2. **Questions that can't be measured.** "Is the shop good?" has no performance measure; "what is M2's utilisation?" does.
3. **Skipping the flow chart.** It is where missing parameters show up.
4. **Building before validating the question.** Steps 3–4 reward a well-built answer to the wrong problem with nothing.
5. **One representation for every job.** Modes need a state chart and relations need an entity-relationship model; forcing flow diagrams onto both hides the structure (worked example 3).
6. **Recommending without output analysis.** Step 8 advice must carry the step 7 evidence, or it is preference dressed as analysis.

Steps 1 and 2 are easiest to understand on a real case. Next lesson works through a production control problem: a packaging line with breakdowns, a warehouse and random customers.

## Limits: eight steps, still a loop in practice
<!-- bite: 6c303823-1b20-4b56-876d-efdde13655e8 -->

- **Steps loop backwards.** Validation failing at step 5 sends you to step 1 or 2, not forwards to recommendations; the straight list is a map, not a timetable.
- **Step 1 questions can still be wrong.** Good starting words guarantee measurability, not relevance; the flow chart is where a missing parameter exposes a bad question.
- **Representation is not analysis.** Drawing the microgrid three ways (worked example 3) describes it; it says nothing yet about whether the battery is big enough.

## Check your understanding
<!-- bite: 153ba044-b058-4e72-8e30-6c344c55e9b2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="36da9edf" -->
   In the eight-step model-building process, which step comes straight after model construction?

   - [ ] Data collection
   - [x] Model verification
   - [ ] Output analysis
   - [ ] Final recommendations

   <details><summary>Answer</summary>

   Model verification: check the program is built correctly before checking it against reality (validation).

   </details>

2. <!-- q: open id="1e139fd4" -->
   A university wants to model its main cafeteria at lunchtime. Write four study questions, starting with What, Why, Can and Should.

   <details><summary>Answer</summary>

   For example. What is the average wait from joining the line to getting food? Why does the line build up at the cash point? Can a second payment point cut the wait below 5 minutes? Should the cafeteria open 30 minutes earlier?

   </details>

3. <!-- q: mcq id="8e4ccd92" -->
   In step 1 (problem analysis), what comes before collecting the data?

   - [ ] Running the experiments
   - [ ] Validating the model
   - [x] Deciding the question, listing the components and assumptions, and drawing a flow chart of the parameters
   - [ ] Writing the final recommendations

   <details><summary>Answer</summary>

   The question, the components and assumptions, and the flow chart. They decide which data is worth collecting.

   </details>

4. <!-- q: open id="bae7fcc4" -->
   Why should you treat every model as a proposal until it is validated?

   <details><summary>Answer</summary>

   A model is only someone's idea of how the system works until it has been compared with the real system's measurements. It may run perfectly and still be wrong about reality, so decisions shouldn't rest on it until it has been checked.

   </details>

5. <!-- q: gap id="af684f0e" answers="output analysis;final recommendations|recommendations" -->
   The last two model-building steps are ___, where results are analysed statistically, and ___, where they are turned into advice for the real problem.

   <details><summary>Answer</summary>

   Output analysis, then final recommendations.

   </details>

## Check your understanding: worked problems
<!-- bite: 0be45d2d-a2cb-400d-a573-cf7d01de22df -->

Name the step, picture or question from the case itself before you open the answer.

1. <!-- q: mcq id="c9fff541" -->
   A team spends its first month timing every machine in a factory, then asks what question the model should answer. Which step‑1 order have they broken?

   - [ ] They should have validated before collecting data
   - [x] The question and flow chart must come before data collection, or they collect the wrong data
   - [ ] Data collection is step 8, not step 2
   - [ ] Nothing; more data is always better

   <details><summary>Answer</summary>

   Step 1 decides the question, components and parameter flow chart first, and only then collects. Timing everything first gathers numbers nobody may need and misses the ones the question demands.

   </details>

2. <!-- q: mcq id="430a2d57" -->
   A battery in a microgrid model can be charging, idle or discharging, and the study is about when it switches. Which step‑1 representation fits?

   - [ ] Entity-relationship model
   - [ ] A list of performance measures
   - [x] A state chart of the battery's modes
   - [ ] A six‑question list

   <details><summary>Answer</summary>

   A state chart: equipment moving between modes over time is exactly what it draws. Flow and entity-relationship diagrams answer logic‑order and data‑relation questions instead.

   </details>

3. <!-- q: open id="104a0de8" -->
   For a multi‑storey car park, write four study questions starting with What, Why, Can and Should, each with a measurable performance number behind it.

   <details><summary>Answer</summary>

   For example. What is the average time from barrier to a free space at peak hour? Why do queues form at the exit barrier on Saturday afternoons? Can a second exit lane cut the average exit wait below 3 minutes? Should the top floor be reserved for monthly permit holders, judged by overall occupancy?

   </details>

4. <!-- q: gap id="6b733878" answers="verification;validation" -->
   After construction, step 4 checks the program against its own design and is called ___. Step 5 checks the design against reality and is called ___.

   <details><summary>Answer</summary>

   Verification, then validation: built right first, then the right model, exactly as in [[systems-simulation/09-the-simulation-study-1|lesson 09]]–[[systems-simulation/10-the-simulation-study-2|lesson 10]]'s lists.

   </details>

## Before moving on
<!-- bite: 5b3fdc52-7ae8-460a-bdc3-63413fece291 -->

You can list the eight steps, carry out problem analysis, and write good study questions. **Next:** [[systems-simulation/28-model-building-2|28 — Model Building 2]]: the production control case.

## Related
<!-- bite: a183963a-3f84-45e5-89a0-66170d85691d -->

- Previous: [[systems-simulation/26-gpss-2|26 — GPSS/H 2]] — two complete GPSS/H models and reading their reports.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: fc0a46cc-390a-49c2-9d0a-7ff0b535ebcf -->

**Level:** Beginner. **Covers:** the eight model-building steps, the step 1 sequence, three ways to represent a model, and the What/How/Why/Can/Does/Should questions.

**Where it sits:** part 1 of 2 on model building.

**Source:** the author's own SSG 517 study notes, sections 5 and 9 (Q5). The cafeteria quiz question is added for this lesson.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; four traced worked examples (the job shop through all eight steps, step 1 run on a clinic's evening queue, the microgrid's three representations matched to their jobs, and the lecturer's six questions) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
