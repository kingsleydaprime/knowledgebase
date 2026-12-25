---
id: 6758d8b0-1121-48aa-bb2c-8bc4d5e52966
---

# The Simulation Study 1: The Twelve Steps

**A simulation study is the whole project around a model: understanding the problem, building the model, running it and getting the answer used.**

## Before you start
<!-- bite: 143d2fc6-e734-4b35-830e-b08796e14ba0 -->

You should have read [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]].

After this lesson you will be able to:

1. list the twelve steps of a simulation study in order;
2. group them into the four phases;
3. say what each step produces and why some steps loop back.

## What a simulation study is
<!-- bite: ef9ce292-4087-453c-970f-70ded2ade8b3 -->

[[systems-simulation/07-types-and-components-of-simulation-models|Lesson 07]] showed what a simulation model is made of. But is a simulation study just writing the code? No: writing the code is one step out of twelve. The list here comes from Banks, Carson, Nelson and Nicol, the standard textbook. Exams ask for it directly ("list the steps") and inside case questions ("describe how you would carry out this study").

## Think of it like this
<!-- bite: 59d890bc-ab14-4379-8587-fd2e0cabd4cf -->

Think of renovating a small shop. First you agree what is wrong and what the new shop must do. Then you sketch the layout, order materials, and build. After building you check the work against the plan, and then you check something harder: whether customers can actually shop in it comfortably. Only then do you trade for a few weeks, look at the takings, and decide whether to change anything else before the official opening.

A simulation study follows that shape: plan, build, check the building, check it against reality, run it, and only then act. **Where the analogy stops working.** A renovated shop is built once and then behaves the same every day, while a simulation gives a different random answer on every run. That is why the study has a step the shop does not: step 10 loops back to ask for more runs.

## Terms used in a simulation study
<!-- bite: e0451d94-cb2f-4b8a-94b2-4ef5fe4d9183 -->

1. **Simulation study:** This is the whole project around a model, from understanding the problem to putting the answer into use.
2. **Conceptualisation:** This is abstracting the essential features of the system and choosing the assumptions.
3. **Translation:** This is turning the conceptual model into a computer program.
4. **Verification:** This is checking that the program works the way the conceptual model says. In short: built right?

## Terms used in a simulation study: checking and running
<!-- bite: a613dc6b-6130-467c-9118-3dc9bf2cd0ad -->

5. **Validation:** This is checking that the model accurately represents the real system. In short: the right model?
6. **Experimental design:** This is deciding which alternatives to simulate, how long each run lasts, and how many runs to make.
7. **Production run:** This is a run made as part of the experiment, whose results are analysed.
8. **Implementation:** This is putting the recommendation into practice in the real system.

## Phase 1: Planning
<!-- bite: 74d2ce76-0e78-4490-a154-04b8c181ae02 -->

1. **Problem formulation.** State the problem clearly. If the client and the analyst understand the problem differently, everything after is wasted.
2. **Setting of objectives and overall design.** Write the questions the simulation must answer, and plan the project: people, time and cost.

## Phase 2: Building the model
<!-- bite: d10a49a6-207c-4aa2-9e48-422a1d94f5df -->

3. **Model conceptualisation.** Abstract the essential features of the system and choose the assumptions. Start with a simple model and enrich it later.
4. **Data collection.** Collect the data the model needs. Start early, alongside step 3, because it can take a long time.
5. **Model translation.** Turn the conceptual model into a computer program, in a language like GPSS or a package like Arena.
6. **Verification.** Is the computer program working properly, the way the conceptual model says?
7. **Validation.** Does the model accurately represent the real system?

## Phase 3: Running it
<!-- bite: e7ad79cf-16e4-4fcd-9ef1-045ac560ce46 -->

8. **Experimental design.** Decide which alternatives to simulate, how long each run lasts, and how many runs.
9. **Production runs and analysis.** Run the experiments and estimate the performance measures: averages, probabilities, frequencies.
10. **More runs?** Check whether the results are accurate enough statistically. If not, go back and run more.

## Phase 4: Reporting
<!-- bite: 0b08256e-f9ee-430b-84b3-518b03275805 -->

11. **Documentation and reporting.** Document the program (so it can be reused) and report the progress and results.
12. **Implementation.** Put the recommendation into practice. Its success depends on how well the earlier steps were done.

## The steps as a flow
<!-- bite: 882356e6-b352-4787-9263-058e4b2715e4 -->

The twelve steps aren't a straight line. Verification and validation send you back when they fail, and step 10 sends you back for more runs.

![A flowchart of the twelve steps of a simulation study in four phases: planning (problem formulation, objectives), building (conceptualisation, data collection, translation, verification, validation), running (experimental design, production runs, more runs) and reporting (documentation, implementation), with loops back from verification to translation, from validation to conceptualisation and data collection, and from more runs to production runs.](images/ss-simulation-study.svg)

Follow the arrows: a failed verification goes back to translation (fix the code), a failed validation goes back to conceptualisation and data (fix the model or its inputs), and "more runs? yes" goes back to production runs.

## Worked example 1: the bank study, all twelve steps
<!-- bite: c1fc5ffb-0293-469a-ae50-7b7c72782fea -->

**Setup.** Trace the bank manager's question from [[systems-simulation/01-what-simulation-is|lesson 01]] — would a third teller cut the queue? — through the study.

1. **Planning (steps 1–2):** formulate the problem in writing with the manager, then set the objectives: compare waits with two tellers and with three.
2. **Building starts (step 3):** conceptualise the bank — arrivals, tellers, service, first-come rule — starting simple.

## Worked example 1 continued: building, checking, running
<!-- bite: 9c2a8b33-c546-46ec-8ec4-5f60db8054a2 -->

3. **Steps 4–5:** collect arrival and service data from now, while translating the conceptual model into a program.
4. **Steps 6–7:** verify the program against the conceptual model, then validate it against the real bank's waits.
5. **Steps 8–10:** design the experiment (one teller count against the other), make production runs, and ask whether more runs are needed.

## Worked example 1 continued: reporting and acting
<!-- bite: 54766e23-0aca-4b06-893c-c8ff3927d1ee -->

6. **Steps 11–12:** document the program and report the comparison, then implement: hire the teller, or do not, on the strength of the results.

Writing the code was steps 3 to 5 of twelve. Everything else is what makes the code worth trusting.

## Seeing worked example 1
<!-- bite: d06e0389-e453-4985-9350-24e96184a0f7 -->

![The bank third-teller study traced through the twelve steps in four phases: planning steps 1 to 2, building steps 3 to 7, running steps 8 to 10 with the more-runs check, and reporting steps 11 to 12 ending in implementation.](images/ss-07-bank-study.svg)

## Worked example 2: validation fails, the loop back
<!-- bite: 260a7a06-1f4a-4c26-8d2a-4d4232e540a8 -->

**Setup.** The bank model from worked example 1 is built and verified. At validation, its average queue is three times what the real bank shows.

1. **Compare:** the program matches the conceptual model, so this is not a coding bug. Verification has passed.
2. **Mismatch:** the model does not match reality, so validation has failed. An assumption or an input is wrong.
3. **Loop back:** return to conceptualisation and data collection — step 3 and step 4 — not to implementation, and not to more runs of a wrong model.

## Seeing worked example 2
<!-- bite: bae97281-5567-4be1-8151-a9bcab18c199 -->

![A validation failure traced: the model runs and its average queue is compared with the real bank; if the model queue is three times the real queue the study goes back to conceptualisation and data, and only a match proceeds to experimental design.](images/ss-07-validation-loop.svg)

## Worked example 3: not precise enough, the more-runs loop
<!-- bite: 702c21bf-2294-4c19-b02b-fb0f4072d0f9 -->

**Setup.** Experimental design chose the alternatives and the number of runs. Production runs are done and analysed, and the estimated average waits are wobbling between runs.

1. **Step 10 asks:** are the results accurate enough statistically to recommend hiring?
2. **If not:** loop back to production runs and run more. The design from step 8 already says how the extra runs will be made.
3. **If yes:** document and report, then implement. More runs of a validated model sharpen the answer; they cannot fix a model that validation rejected.

## Seeing worked example 3
<!-- bite: 494af134-ad96-4772-b2b2-fb3ad4f37df0 -->

![The more-runs loop of a simulation study: experimental design, then production runs and analysis, looping back for more runs if the results are not precise enough, and reporting only when they are.](images/ss-07-more-runs.svg)

## Common pitfalls
<!-- bite: d3097e10-8fb2-4082-a5d3-d0bd597f61d2 -->

1. **Treating it as a straight line.** The loops at verification, validation and more runs are part of the method.
2. **Starting data collection late.** It is step 4, but it should start as early as possible.
3. **Confusing verification and validation.** Verification compares the program with the conceptual model; validation compares the model with the real system. [[systems-simulation/33-verification-and-validation-1|Lesson 33]] covers both in depth.
4. **Forgetting implementation.** A model nobody acts on has done nothing.
5. **Writing the code first.** Translation is step 5; coding before formulation and conceptualisation builds a program for the wrong problem.
6. **Designing the experiment after the runs.** Step 8 fixes the alternatives, run length and number of runs before step 9, or the comparison is unfair.

These twelve steps are the textbook version. Your SSG 517 class used a ten-step version, and the next lesson lines the two up so you can answer with either.

## Limits: twelve steps are a map, not a timetable
<!-- bite: 42a9093b-8ab9-4924-b039-8c9c54043b43 -->

- **Small studies merge steps.** The next lesson's ten-step version says the same thing in fewer words; the loops, not the count, are the method.
- **Loops can repeat.** Verification, validation and more-runs can each send a study backwards more than once, and honest studies say so.
- **Implementation depends on people.** A correct recommendation still fails if nobody acts on it, or acts on an old report.

## Check your understanding
<!-- bite: 97f283cf-9eed-429b-8ed9-0b0e74e615e5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9444db84" -->
   Which step comes straight after model translation?

   - [ ] Data collection
   - [x] Verification
   - [ ] Validation
   - [ ] Experimental design

   <details><summary>Answer</summary>

   Verification: once the model is a program, check the program works as the conceptual model says. Validation comes next.

   </details>

2. <!-- q: gap id="e06c8037" answers="planning;building|building the model|model building;running|running it|experimentation;reporting" -->
   The twelve steps fall into four phases: ___, ___, ___ and ___.

   <details><summary>Answer</summary>

   Planning (steps 1–2), building the model (3–7), running it (8–10) and reporting (11–12).

   </details>

3. <!-- q: mcq id="f0845707" -->
   During validation, the model's average queue at a bank is three times what the real bank shows. Where does the study go back to?

   - [ ] Implementation
   - [ ] More runs
   - [x] Model conceptualisation and data collection
   - [ ] Documentation

   <details><summary>Answer</summary>

   Back to conceptualisation and data. A model that doesn't match reality has a wrong assumption or wrong input data, not just a bug.

   </details>

4. <!-- q: open id="256d1a95" -->
   Why should data collection start as early as possible, even though it is step 4?

   <details><summary>Answer</summary>

   It often takes a long time: observing arrivals, timing service, getting records from busy staff. Starting it alongside conceptualisation stops the whole project waiting for data, and early data also helps shape the conceptual model.

   </details>

5. <!-- q: open id="d73bd7a4" -->
   A team has built and validated a model of a factory. Describe what happens in steps 8 to 10.

   <details><summary>Answer</summary>

   Step 8, experimental design: choose the alternatives to compare (for example one shift or two), the run length and the number of replications. Step 9, production runs: run them and estimate the performance measures such as throughput and utilisation. Step 10, more runs: check whether the estimates are precise enough, for example with confidence intervals, and run more if not.

   </details>

## Check your understanding: worked problems
<!-- bite: f5cb8919-f80e-4cdd-a840-e697e04687e0 -->

Name the step or the loop from the case itself before you open the answer.

1. <!-- q: mcq id="ceaacc56" -->
   A model has passed verification and validation. What is the next step of the study?

   - [ ] Implementation
   - [x] Experimental design
   - [ ] Data collection
   - [ ] Documentation and reporting

   <details><summary>Answer</summary>

   Experimental design, step 8: decide the alternatives, the run length and the number of runs before any production run is made.

   </details>

2. <!-- q: gap id="497d7515" answers="conceptual model;real system" -->
   Verification compares the computer program with the ___. Validation compares the model with the ___.

   <details><summary>Answer</summary>

   The conceptual model, then the real system. Verification asks whether the program was built as designed; validation asks whether the design matches reality.

   </details>

3. <!-- q: mcq id="35518337" -->
   During verification, a queueing program is found never to schedule a departure, so customers stay in it for ever. Where does the study go back to fix this?

   - [ ] Model conceptualisation
   - [x] Model translation
   - [ ] Experimental design
   - [ ] Implementation

   <details><summary>Answer</summary>

   Back to translation, step 5. The conceptual model is right but the program does not implement it — a service start must schedule its departure — so the code is fixed and verification repeated.

   </details>

4. <!-- q: open id="b844b3c5" -->
   A clinic study reaches step 5 with no arrival data at all: nobody recorded when patients arrive. Trace what this omission does to the steps that follow, and where the study must go to recover.

   <details><summary>Answer</summary>

   Step 4, data collection, was skipped, so translation at step 5 has no arrival pattern to build in. Verification may still pass — the program can faithfully implement a conceptual model with invented arrivals — but validation at step 7 will fail against the real clinic, or worse, pass on guessed data. The study must go back to step 4, collect the arrival times, and redo translation and both checks. Starting data collection early, alongside conceptualisation, is what prevents exactly this.

   </details>

## Before moving on
<!-- bite: 98b0b2c5-6bf6-47b5-b746-221b2b04ed4f -->

You can list the twelve steps, group them into phases and explain the loops. **Next:** [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]]: the ten-step class version, the challenges, and choosing software.

## Related
<!-- bite: fef75c80-ba49-4599-8543-c7fe1fcc8665 -->

- Previous: [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]] — the five model types and what every model is built from.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: c9c92d75-c88d-452e-a3eb-87349556e3b4 -->

**Level:** Beginner. **Covers:** the twelve steps of a simulation study (Banks, Carson, Nelson and Nicol) in four phases, and the loops between them.

**Where it sits:** part 1 of 2 on the simulation study.

**Source:** the author's own SSG 418 and SSG 517 study notes, section D. The flowchart comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-13: a question opening line, an everyday-picture bite and numbered terms lists, three traced worked examples (a bank study through all twelve steps, a validation failure looping back, and the more-runs loop) each pictured from `scripts/diagrams/systems_simulation.py`, pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
