---
id: a7b58d90-1930-4fa9-a753-bf39ba637d3b
---

# Verification and Validation 2: Validation Methods and Calibration

**Validation checks a model's design against the real system, and calibration is the loop of adjusting the model until it passes.**

## Before you start
<!-- bite: 5ab4a9d9-5a2b-41d6-ba3f-8ddafab83b25 -->

You should have read [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

After this lesson you will be able to:

1. describe six validation methods and when each is used;
2. apply the three-step approach to validation;
3. explain iterative calibration and when to stop.

## What validation and calibration are
<!-- bite: c5926af8-3602-4d2b-8e68-0ed4cef876ab -->

[[systems-simulation/33-verification-and-validation-1|Lesson 33]] checked that the model matches its design. But how do you know the design matches the world? First the toolbox of **validation methods**, then the **three-step approach** that puts them in order, then **calibration**, the loop that fixes what validation finds.

## Think of it like this
<!-- bite: fd56096e-206c-42e0-9fbf-955465d97ed0 -->

Think of a new bridge design reviewed from six directions: experienced engineers eyeball it, textbooks check its loads, a smaller finished bridge is measured, stress tests bend it harder, and the finished bridge is watched under real traffic. No single review settles it; together they corner every way the design could be wrong.

Validation methods are those six reviews for a simulation model, each catching a different failure. **Where the analogy stops working.** A bridge is validated once before traffic, while a model keeps being reused for new questions — which is exactly how [[systems-simulation/35-verification-and-validation-3|lesson 35]]'s Type III error, a valid model used for the wrong purpose, sneaks in.

## Terms used in validation and calibration
<!-- bite: 3f1c8b56-308d-4e6f-a6b0-bd4764919940 -->

1. **Face validity:** This is experts judging that the model's logic and behaviour look reasonable, the quick first check.
2. **Structural assumptions:** These are assumptions about how the system works and is simplified, such as one line or several lines.
3. **Data assumptions:** These are assumptions resting on reliable data and goodness‑of‑fit tests ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]]).
4. **Turing test:** This is showing an expert one real report and one model report; failing to tell them apart supports credibility.
5. **Predictive validation:** This is using the model to forecast, then comparing with what the system actually does.
6. **Calibration:** This is the repeated loop of comparing with the real system, adjusting, and comparing again until accuracy is acceptable.

## The validation methods
<!-- bite: 814aa6dc-1984-4da0-929a-86606986c947 -->

| Method | What you do |
| --- | --- |
| Face validity | Ask people who know the system whether the model and its behaviour look reasonable |
| Comparison with other models | Compare simple cases with known analytic results, such as M/M/1, or with another validated simulation |
| Historical data validation | Build the model with part of the data, and test it on the rest |
| Sensitivity analysis | Change inputs and parameters, and check the output changes the way the real system would |
| Predictive validation | Use the model to forecast, then compare with what the system actually does |
| Statistical tests | t-test (two means), ANOVA (more than two means), chi-square (observed and expected frequencies) on the output |

Except for face validity, all of these are data-driven. Predictive validation is among the most used, but it takes real effort to gather and analyse the data.

## Face validity, more closely
<!-- bite: fba5d108-bd5c-4087-a95b-f7f44350f4d5 -->

**Face validity** means experts judge that the model's logic and results look reasonable. In a logistics model: ask dispatchers, depot managers and drivers. It is valuable because it is quick and cheap, catches a model that is obviously wrong, and shows the users their knowledge was used, which builds buy-in. Its limit: it is subjective, so it must be backed by data-based tests.

Sensitivity analysis can test face validity too: ask the expert "if arrivals double, should the queue grow a lot or a little?" and check the model agrees.

**Sensitive parameters** need special care. If a small change in a parameter swings the output a lot, that parameter must be estimated especially accurately.

## The three-step approach
<!-- bite: 6c2e81ac-2f4a-40a1-8e3b-277bea082e75 -->

1. **Build a model with high face validity.** Use all available information: talk to people who know the system, use observations and past studies. Face validity is subjective, but it is where an obviously wrong model is caught.
2. **Validate the model's assumptions.** There are two kinds. **Structural assumptions** are about how the system works and is simplified: one line or several, how customers are served. **Data assumptions** must rest on reliable data and proper goodness-of-fit tests ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]]).
3. **Validate the input-output transformation.** The ultimate test: feed the model the real system's inputs, and check its output matches the real system's output. A **Turing test** (can experts tell model output from real output?) can add to this.

## Calibration
<!-- bite: 77ae1399-61fc-47e5-a7af-61b731c24ad0 -->

**Calibration** is repeated adjustment:

1. Compare the model's output with the real system's.
2. Find the discrepancies.
3. Change the model: fix a wrong assumption or refine a parameter.
4. Compare again.
5. Stop when the accuracy is acceptable for the model's purpose.

## The calibration loop
<!-- bite: 0dd26636-1a98-4cbd-9525-9baab68c993c -->

Drawn as a loop, calibration looks like this.

![A loop: run the model, compare its output with the real system, and if the gap is within tolerance stop; otherwise find the discrepancy, adjust an assumption or parameter, and run again.](images/ss-calibration-loop.svg)

It never ends on its own. You stop when the model is good enough for its purpose and further improvement isn't worth the cost.

## Calibrating a delivery model
<!-- bite: 87211869-a358-45bf-b470-7ad8fa3f6475 -->

From the exam's logistics question:

1. Compare the model's delivery times with actual delivery records.
2. Find where they differ, such as the model being 15% too fast on city routes.
3. Adjust inputs: distances, speeds, loading times, vehicle capacity.
4. Rerun and compare again, until the error is within an agreed tolerance.
5. **Keep some data aside** and test the final model on data it has never seen, otherwise you have only tuned it to fit the data you adjusted against.
6. Document the range in which the model is valid.

## Worked example 1: checking a bank model against its formula
<!-- bite: 16d1986c-e367-4fee-90a9-115d70ca3636 -->

**Formula.** Run the model on the exponential case, then compare with the analytic result: for $\lambda = 4$, $\mu = 6$ per hour ([[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]]), $W_q = \rho/(\mu-\lambda) = 0.667/2 \approx 0.333$ hours $= 20$ minutes.

**Knowns:** formula wait $20$ minutes; the simulation run reports $19.2$ minutes. **Want:** the gap and the verdict $=?$

## Worked example 1 continued: a 4 percent gap is a pass
<!-- bite: 760a0ac0-fef4-4fb4-8dbc-0394ea8286b0 -->

**Put in the values:** gap $= (20 - 19.2)/20 = \mathbf{4\%}$. That is sampling randomness in one run, not a logic error: had the model reported $8$ minutes, something structural would be wrong. Matching a known analytic result on a simple case is comparison‑with‑other‑models validation, and it earns the logic credibility before real data is touched.

## Seeing worked example 1
<!-- bite: 0e0cade1-fbf6-4b0e-962e-19830460dbbd -->

![Comparing a simulation with the M/M/1 formula at lambda 4 and mu 6 per hour: the formula average wait is 20 minutes, the simulation reports 19.2 minutes, a gap of 4 percent explained by sampling randomness, so the model logic passes this validation check.](images/ss-32-analytic-check.svg)

## Worked example 2: build on winter, test on summer
<!-- bite: 1a034ce5-3fbb-4b82-a398-cbde9f11f371 -->

**Setup.** Historical data validation in one trace: build the clinic model on January–June records, hold July–September back untouched, then run the held‑back months through it.

1. **Build:** parameters and assumptions from winter–spring data only.
2. **Test on the held‑back rest:** the model predicts a $12$‑minute average wait for July–September; the real clinic averaged $13.5$ minutes.
3. **Gap:** $(13.5 - 12)/13.5 \approx \mathbf{11\%}$ low — investigate (a summer staffing change? seasonal arrivals?) before trusting forecasts.

## Seeing worked example 2
<!-- bite: 1c363f4d-821b-495b-b395-6f6eb56a0c27 -->

![Historical data validation split by month: January to June builds the model, July to September is held back to test it; on the held-back months the model predicts a 12 minute average wait against a real 13.5 minutes, an 11 percent gap to investigate.](images/ss-32-historical-split.svg)

## Worked example 3: calibrating the delivery model, iteration by iteration
<!-- bite: b00ce9c3-6d72-4653-8b8a-4cf43a64e860 -->

**Formula.** Error $= (\text{real} - \text{model})/\text{real}$ on the same routes; stop when it is within the agreed tolerance, then test on untouched data.

**Knowns:** a real city route takes $60$ minutes; the model first says $51$. Tolerance: $5\%$. **Want:** each iteration's error and the stopping point $=?$

## Worked example 3 continued: 15 percent fast, then 5, then held‑back
<!-- bite: 355a1f2f-c38f-4a49-97e4-6a1f0ec81513 -->

**Put in the values:**

1. **Iteration 0:** $(60 - 51)/60 = \mathbf{15\%}$ fast — the lesson's delivery example. City speeds are too high; adjust speeds and loading times.
2. **Iteration 1:** model now $57$ minutes, error $(60 - 57)/60 = \mathbf{5\%}$ — at tolerance, acceptable for the decision.
3. **Held‑back check:** a further tune reaches $59$ minutes ($1.7\%$), but the honest test is a route never used in tuning; document the validated range either way.

## Seeing worked example 3
<!-- bite: 2ee08c18-a59e-4311-8e59-b496d39b3ae3 -->

![Calibrating a delivery model against a real 60 minute city route: the model starts 15 percent fast at 51 minutes, adjusting city speeds brings it to 57 minutes within 5 percent, and a further adjustment reaches 59 minutes on data held back from tuning.](images/ss-32-calibration-numbers.svg)

## Worked example 4: sensitivity as a face‑validity question
<!-- bite: 4198f90d-42b6-4e9c-9d3d-926979acd81c -->

**Setup.** Ask the expert before touching data: "if arrivals double, should the queue grow a lot or a little?" Then run the model.

1. **Expert:** a lot — the waiting room fills fast and stays full.
2. **Model:** average queue rises from $3$ to $11$ when arrivals double — grows a lot, in the expert's sense.
3. **Verdict:** face validity supported on this sensitive parameter; the parameter still needs accurate estimation, because the output swings with it.

## Seeing worked example 4
<!-- bite: 1e9b44f4-8557-44e0-921a-2f7d18edb0bd -->

![Sensitivity as a face-validity test: asked whether doubling arrivals should grow the queue a lot, the expert says yes, and the model queue rises from 3 to 11, agreeing in direction and size, so face validity is supported before data-based tests take over.](images/ss-32-sensitivity.svg)

## Common pitfalls
<!-- bite: 83ade822-b3c4-463b-9703-290b2ff1fe24 -->

1. **Stopping at face validity.** It is a first step, not proof.
2. **Calibrating and testing on the same data.** Hold some back.
3. **Calibrating forever.** Stop when it is good enough for the decision.
4. **Testing on the tuning data.** Worked example 3's $59$ minutes proves little; the held‑back route is the honest test.
5. **Chasing sampling noise.** A $4\%$ analytic gap (worked example 1) is a pass to accept, not a discrepancy to calibrate away.
6. **Skipping the sensitive-parameter question.** Arriving doubling swinging the queue $3 \to 11$ (worked example 4) marks that parameter for especially accurate estimation.

Validation is never perfect, and wrong calls about a model's validity have costs. Next lesson names the three kinds of error, and the idea that a model is valid only over a range.

## Limits: validation is evidence, not a certificate
<!-- bite: 7d6f83cd-b8d5-4ce4-8fb4-ab016d0fe91a -->

- **Every method has a blind spot.** Face validity misses subtle errors, analytics only cover exponential cases, and predictive validation arrives too late for decisions due now.
- **Calibration overfits if trusted naively.** Tuning to one dataset manufactures agreement; held‑back data (worked example 2) is the only guard.
- **Good enough is a decision, not a number.** The $5\%$ tolerance in worked example 3 was chosen for its purpose, and a safety‑critical model would choose tighter.

## Check your understanding
<!-- bite: 0e159428-76dc-4d2e-ad23-f1840c373d56 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5fe9c8f1" -->
   A team runs its bank model with exponential arrivals and service, and compares the average wait with the M/M/1 formula. Which validation method is this?

   - [ ] Face validity
   - [x] Comparison with other models (known analytic results)
   - [ ] Predictive validation
   - [ ] Historical data validation

   <details><summary>Answer</summary>

   Comparison with known analytic results. If the model matches the formula on this simple case, its logic is probably right.

   </details>

2. <!-- q: mcq id="2ef3457c" -->
   A model is built using January to June data, then tested on how well it reproduces July to September. Which method is this?

   - [ ] Face validity
   - [ ] Sensitivity analysis
   - [x] Historical data validation
   - [ ] A Turing test

   <details><summary>Answer</summary>

   Historical data validation: build on part of the data, test on the rest.

   </details>

3. <!-- q: gap id="279a4d2e" answers="structural;data" -->
   In step 2 of the three-step approach, ___ assumptions are about how the system works and is simplified, and ___ assumptions must rest on reliable data and goodness-of-fit tests.

   <details><summary>Answer</summary>

   Structural, then data.

   </details>

4. <!-- q: open id="f2dacd34" -->
   Stakeholders doubt a logistics model's results. Why is face validity useful here, and what is its limitation?

   <details><summary>Answer</summary>

   Asking dispatchers, depot managers and drivers whether the model looks right is quick and cheap, catches obvious errors, and shows them their knowledge was used, which builds their trust. But it is subjective, so it must be backed by data-based tests such as comparing with real delivery times.

   </details>

5. <!-- q: open id="39648c49" -->
   Why should some real data be kept aside during calibration?

   <details><summary>Answer</summary>

   Calibration adjusts the model until it fits the data used. That fit can just be tuning to those particular numbers. Testing the final model on data it has never seen shows whether it really predicts the system.

   </details>

## Check your understanding: worked problems
<!-- bite: afb617ab-bacd-43c7-b836-1cd893bab728 -->

Compute the gap first, then name the method, on each one.

1. <!-- q: exact id="4bf4551c" answer="0.08" accept="8%|8" -->
   An analytic formula gives an average wait of $25$ minutes for a test case; the simulation reports $23$ minutes. What is the percentage gap, relative to the formula?

   <details><summary>Answer</summary>

   Formula: gap $= (25 - 23)/25 \times 100 = \mathbf{8\%}$ — the size of sampling‑randomness judgement calls in worked example 1, larger there being $4\%$ for a pass.

   </details>

2. <!-- q: exact id="3df7e316" answer="0.1" accept="10%|10" -->
   A calibrated model's route time is $45$ minutes against a real $50$ minutes. By what percentage is the model fast?

   <details><summary>Answer</summary>

   Formula: error $= (\text{real} - \text{model})/\text{real} = (50 - 45)/50 = \mathbf{10\%}$ fast.

   </details>

3. <!-- q: mcq id="12c55787" -->
   A pharmacy model is built on January–March data and then asked to reproduce April–June waits it has never seen. Which validation method is this?

   - [ ] Face validity
   - [ ] Sensitivity analysis
   - [x] Historical data validation
   - [ ] Comparison with analytic results

   <details><summary>Answer</summary>

   Historical data validation: built on part of the data, tested on the rest — the held‑back months are what make the test honest (worked example 2).

   </details>

4. <!-- q: open id="3081331e" -->
   A model's output barely moves when a stock parameter is varied by $\pm20\%$ in sensitivity analysis, but swings wildly when a second parameter moves by the same amount. How should the estimation effort be split, and why?

   <details><summary>Answer</summary>

   Spend the care on the second, sensitive parameter: small estimation errors there swing the output the decisions rest on, so it needs the most accurate data and the tightest validation. The insensitive parameter can carry a rougher estimate from expert or handbook values without materially moving the answer — sensitivity analysis is how calibration effort gets prioritised.

   </details>

## Before moving on
<!-- bite: 7f84fc8a-d1d0-4362-a77a-12e7ce50d1f7 -->

You can choose validation methods, follow the three-step approach and calibrate a model. **Next:** [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]].

## Related
<!-- bite: 16162f20-2f6c-4797-adc0-39bdd3efaa59 -->

- Previous: [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]] — built right, and the right model.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 3b858545-e194-49bf-a01c-ca6d41aa7956 -->

**Level:** Intermediate. **Covers:** six validation methods, face validity and sensitive parameters, the three-step approach, calibration, and calibrating a delivery model.

**Where it sits:** part 2 of 3 on verification and validation.

**Source:** the author's own SSG 517 study notes, sections 1, 7 and 9 (Q2). The diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; four worked examples (a formula‑versus‑simulation check at a 4% gap, a historical build/test split with an 11% held‑back gap, delivery calibration from 15% fast to tolerance, and sensitivity doubling arrivals) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
