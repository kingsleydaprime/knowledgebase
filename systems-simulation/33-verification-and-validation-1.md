---
id: ac4a5329-8d87-406b-af98-8457c6a7b2e4
---

# Verification and Validation 1: Built Right, and the Right Model

**Verification checks that a model is built right, matching its design, and validation checks that it is the right model, matching the real system.**

## Before you start
<!-- bite: 852f6381-c9a9-4efe-8a47-f774a2a6cd54 -->

You should have read [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

After this lesson you will be able to:

1. define verification, validation, calibration, accreditation and the conceptual model;
2. compare verification and validation on what they check and how;
3. list the techniques used to verify a model.

## What verification and validation are
<!-- bite: ee3736da-c183-4054-bded-0482f34eea73 -->

[[systems-simulation/32-collecting-and-preparing-data|Lesson 32]] made the inputs honest. But is the model built right, and is it the right model? A model is only useful if the people who use its results believe them, and engineers and managers rightly look at models with some suspicion. **Verification and validation (V&V)** are how you earn that trust. The goal is twofold: a model close enough to the real system to stand in for it, and a model its users find credible.

One of the six 2025/26 exam questions is entirely V&V. This lesson defines the terms and covers verification. [[systems-simulation/34-verification-and-validation-2|Lesson 34]] covers validation and calibration, and [[systems-simulation/35-verification-and-validation-3|lesson 35]] the errors and limits.

## Think of it like this
<!-- bite: 5812f422-1b1d-401e-b529-af0cf4e1fa9d -->

Think of a builder following house plans. First inspection: did the walls go up where the plan drew them, with the right doors and windows? That is checking the building against its own plan. Second inspection, months later: does the family actually live comfortably in it — warm in winter, quiet at night, big enough for the furniture? That is checking the plan against real life.

Verification is the first inspection and validation the second, and a house can pass either while failing the other. **Where the analogy stops working.** A builder can only inspect once the house stands, while a simulation can be traced, stepped and broken‑pointed mid‑run, watching every entity move before reality is ever consulted.

## Terms used in verification and validation
<!-- bite: c7e4d9c2-c7d0-4831-9d68-c650460540ae -->

1. **Verification:** This is checking that the model's program and data match the developer's conceptual description and specification. *Did I build the model right?*
2. **Validation:** This is checking how well the model and its data represent the real world, for its intended use. *Did I build the right model?*
3. **Calibration:** This is the repeated process of comparing the model with the real system, adjusting the model, and comparing again, until the accuracy is acceptable.
4. **Accreditation:** This is official certification that a model is acceptable for a specific purpose.
5. **Conceptual model:** This is the developer's description of what the model will represent, the assumptions that limit it, and what it needs to do to meet the user's requirements.

## Where each check sits
<!-- bite: 494e0f25-f670-4816-bd6e-7898f279a006 -->

Model building runs in a chain: observe the **real system**, describe it as a **conceptual model** (assumptions and structure), then build the **computerised model**.

![A chain from the real system to the conceptual model to the computerised model; verification checks the step from the conceptual model to the computerised model, and validation checks the computerised model against the real system.](images/ss-vv-chain.svg)

Verification checks the step from concept to code. Validation checks the finished model against reality.

## Verification and validation compared
<!-- bite: b2318674-5b76-4654-b824-93eb57d80c7c -->

| | Verification | Validation |
| --- | --- | --- |
| Question | Am I building the model right? | Am I building the right model? |
| Compares | The conceptual model with the computer program | The model and its behaviour with the real system |
| Purpose | The concept is reflected accurately in the program | The model accurately represents the real system |
| Usually done by | Debugging and checking the logic | Calibration and comparison with real data |

They are different questions but are usually worked on at the same time.

## Verification techniques
<!-- bite: 47a6eba5-a0b7-4c69-94a4-bca743424678 -->

1. **Have someone else check** the computerised model, not just the developer.
2. **Draw a flow diagram** of every logically possible action for each event, and trace the model's logic against it.
3. **Check the output is reasonable** under many different input settings.
4. **Have the model print its input parameters** at the end of the run, to be sure none was changed by accident.
5. **Make the code self-documenting,** with clear names and comments.
6. **Check the animation** imitates the real system, if the model is animated.
7. **Use the interactive run controller** (the debugger): watch the run progress, follow one line of logic or one entity, see the current values of variables, attributes, queues, resources and counters, and pause to change values or redirect entities.

## Tracing, stepping and breakpoints
<!-- bite: fb647428-4b84-4300-aec8-a97d22f58702 -->

There are three techniques for using the run controller:

1. **Tracing:** following the run step by step, watching the state and output change.
2. **Stepping:** pausing the run at chosen points to examine the state.
3. **Breakpoints:** conditions that stop the run when met, such as "stop when the queue exceeds 20", so you can inspect what led there.

## Worked example 1: the lab percentage that verification catches
<!-- bite: 4756f339-e436-4a50-adf2-854fb80afe10 -->

**Setup.** The conceptual model says $20\%$ of clinic patients go to the lab after consultation. A trace of the program counts only $2\%$ routed there.

1. **Compare program with design:** $2\%$ against $20\%$ — the code does not implement the routing rule as designed.
2. **Verdict:** verification fails. Fix the program (a routing probability typed as $0.02$ for $0.20$ is the classic suspect), then trace again.
3. **Not reached:** whether $20\%$ matches the real clinic is validation's question, and it comes only after the program matches its design.

## Seeing worked example 1
<!-- bite: 58bece2c-3e65-4fae-9b19-4ebc45d93a10 -->

![A verification trace: the conceptual design sends 20 percent of patients to the lab, but tracing the program shows only 2 percent sent, so the program does not match its design and verification fails before any comparison with the real clinic is reached.](images/ss-31-verify-trace.svg)

## Worked example 2: verified, and still wrong by half
<!-- bite: d276bae6-a057-40fd-b3ff-f5264210e473 -->

**Setup.** A bank model passes every trace against its design. Its average wait comes out at $6$ minutes; the real bank averages $12$ minutes.

1. **Compare model with reality:** $6$ against $12$ minutes — the model is half the real wait.
2. **Verdict:** validation fails. The code matches the design, so the design's assumptions or its input data (arrival peaks? service times?) are wrong, and calibration — [[systems-simulation/34-verification-and-validation-2|lesson 34]] — is the loop that fixes them.
3. **The trap avoided:** debugging the code would waste the effort; nothing in the program disagrees with its (wrong) design.

## Seeing worked example 2
<!-- bite: ff29e030-1ff6-4e2b-b837-f26e37fa7fb6 -->

![A validation trace: the program is verified against its design, yet the model average wait is 6 minutes against the real clinic 12 minutes, half the reality, so validation fails and the assumptions or input data, not the code, must change.](images/ss-31-validate-trace.svg)

## Worked example 3: stopping the run at queue 21
<!-- bite: cd0180ad-9e76-4a71-887b-40054e38dd8d -->

**Setup.** A clinic model may be mis‑routing patients. Set a breakpoint: stop the run the moment any queue exceeds $20$.

1. **Trace and step:** follow the run with the controller, stepping at chosen points to examine state.
2. **Breakpoint fires:** the run stops with a queue at $21$; inspect queue lengths, busy doctors, counters and attributes at that instant.
3. **Decide:** if every doctor is busy and arrivals surged, the design may be right and the clinic short‑staffed; if a doctor sits idle while $21$ wait, the routing logic is the bug verification must fix.

## Seeing worked example 3
<!-- bite: 7a84f555-21bb-4443-b9bc-dfb7cd781b42 -->

![Using a breakpoint to verify a model: the run is traced or stepped until the condition queue exceeds 20 stops it, the state at that moment is inspected with queue length, busy resources, counters and attributes, and the modeller fixes the logic, changes a value, or continues the run informed by what led there.](images/ss-31-breakpoint.svg)

## Common pitfalls
<!-- bite: 7ebb175a-57cc-4a8f-a542-7dc2f580cefb -->

1. **Swapping the two questions.** Verification: built right. Validation: right model.
2. **Thinking a model that runs is verified.** It can run perfectly and still not match its own design.
3. **Only the developer checking.** A second pair of eyes finds what the author can't see.
4. **Fixing code for a validation failure.** Worked example 2's gap lives in assumptions and data; editing a correct program only breaks its verification.
5. **Running to the end to debug.** Tracing, stepping and breakpoints (worked example 3) find the moment logic diverges, instead of reading a finished report and guessing.
6. **Skipping the print‑your‑parameters check.** A parameter changed mid‑run and never restored passes casual inspection and fails verification silently.

A verified model does what its design says. Next lesson asks whether the design itself matches reality: the validation methods, the three-step approach, and calibration.

## Limits: checks earn trust, they do not finish it
<!-- bite: 564e7dae-3717-4525-a798-5979b58d2c57 -->

- **Verification cannot rescue a wrong design.** Worked example 2's model was built perfectly and was still half of reality.
- **Validation is purpose‑bound.** A model validated for weekday queues says nothing about weekends until it is checked there ([[systems-simulation/35-verification-and-validation-3|lesson 35]]'s bounds).
- **Techniques overlap but differ.** Tracing watches everything, stepping pauses by choice, breakpoints stop on condition; using only one leaves the others' blind spots.

## Check your understanding
<!-- bite: 74d932fe-92b3-4c8a-a288-7e591d9bd570 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ce68155c" -->
   A model is meant to send 10% of patients to surgery, but a trace shows the code sends 1%. Which check found this?

   - [x] Verification: the program doesn't match its design
   - [ ] Validation: the model doesn't match reality
   - [ ] Accreditation
   - [ ] Calibration

   <details><summary>Answer</summary>

   Verification. The program differs from the conceptual model, which is a building error, not a question about reality.

   </details>

2. <!-- q: mcq id="0256de2d" -->
   A model correctly implements its design, but its average queue is half what the real bank shows. Which check has failed?

   - [ ] Verification
   - [x] Validation
   - [ ] Neither
   - [ ] Both

   <details><summary>Answer</summary>

   Validation: the program matches its design, but the design (or its data) doesn't match the real system.

   </details>

3. <!-- q: gap id="aa42a1ec" answers="verification;validation" -->
   "Did I build the model right?" is the question of ___. "Did I build the right model?" is the question of ___.

   <details><summary>Answer</summary>

   Verification, then validation.

   </details>

4. <!-- q: mcq id="f3f76f1d" -->
   You set the run to stop the moment a queue exceeds 20 so you can see what led to it. Which technique is this?

   - [ ] Tracing
   - [ ] Stepping
   - [x] A breakpoint
   - [ ] Face validity

   <details><summary>Answer</summary>

   A breakpoint: a condition that stops the run when it is met.

   </details>

5. <!-- q: open id="8afb39c9" -->
   For a logistics model of a delivery network, give one example each of verification and validation.

   <details><summary>Answer</summary>

   Verification: trace one truck through a depot step by step and check it loads, travels and unloads exactly as the design says. Validation: compare the model's delivery times and delays with real delivery records, and check they match well enough for decisions.

   </details>

## Check your understanding: worked problems
<!-- bite: 400b276b-6ddb-4bb6-91c3-025589e74218 -->

Name the check from the comparison being made, before you open the answer.

1. <!-- q: mcq id="dbd529b8" -->
   A run's closing parameter printout shows the arrival rate is $0.2$ per minute, but the run was set up with $2$ per minute and something changed it mid‑run. Which verification technique catches this, and which check does it belong to?

   - [ ] Face validity; validation
   - [x] Having the model print its input parameters at the end of the run; verification
   - [ ] A Turing test; validation
   - [ ] Stepping; calibration

   <details><summary>Answer</summary>

   The end‑of‑run parameter print is a verification technique: it compares the program as run against its specification, before any question about reality arises.

   </details>

2. <!-- q: mcq id="125822f8" -->
   In an animated hospital model, patients glide through walls between triage and consultation. The design routes them through a corridor. Which check has failed?

   - [ ] Validation, because real patients never glide
   - [x] Verification, by checking the animation imitates the design
   - [ ] Accreditation
   - [ ] Neither; animation is cosmetic

   <details><summary>Answer</summary>

   Verification: the animation must imitate the real system as designed, and gliding through walls contradicts the corridor routing in the conceptual model, whatever real patients do.

   </details>

3. <!-- q: open id="d33bea6b" -->
   For a hospital triage model, give one concrete example each of verification and validation, naming what is compared in each.

   <details><summary>Answer</summary>

   Verification: trace one patient from arrival to exit and check the program triages, consults and discharges exactly as the conceptual design specifies, including the emergencies‑first rule. Validation: compare the model's average door‑to‑doctor time and queue lengths with the hospital's real records for the same hours, and judge whether they match well enough for the staffing decision at hand.

   </details>

4. <!-- q: gap id="0ff9e1f7" answers="conceptual model" -->
   Verification compares the computer program with the developer's ___: the description of what the model represents, its limiting assumptions and the user's requirements.

   <details><summary>Answer</summary>

   The conceptual model — verification's whole job is that comparison, one step in the chain from real system to computerised model.

   </details>

## Before moving on
<!-- bite: cc4212cf-c965-4f6b-9b72-4c37d4ea9f03 -->

You can define the V&V terms, compare verification with validation, and list verification techniques. **Next:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

## Related
<!-- bite: 5bf4b808-fede-42ca-a956-bdb01e0caebd -->

- Previous: [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]] — sources, methods and the five‑stage preparation.
- [[systems-simulation/index|Systems simulation map]]
- [[concepts/01-best-practices/03-testing-fundamentals/index|Testing fundamentals]]: the software version of "built right".

## About this lesson
<!-- bite: ffb94f80-1f9f-482e-8f3a-cdce76b977bb -->

**Level:** Beginner to intermediate. **Covers:** the five V&V definitions, the chain from real system to computerised model, verification against validation, and verification techniques including tracing, stepping and breakpoints.

**Where it sits:** part 1 of 3 on verification and validation.

**Source:** the author's own SSG 517 study notes, sections 1 and 7. The diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite, the key definitions retitled as the terms list; three traced worked examples (a lab‑routing trace failing verification at 2% against a designed 20%, a verified model waiting half of reality failing validation, and a queue‑exceeds‑20 breakpoint inspection) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
