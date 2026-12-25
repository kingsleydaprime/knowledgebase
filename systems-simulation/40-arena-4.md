---
id: 6838d22e-47e1-45c3-93fb-bb7c7f621737
---

# Arena 4: Branching, Balking and Arena's Other Tools

**Branching is sending entities down different paths with Arena's DECIDE module, by probability or by condition.**

## Before you start
<!-- bite: 92dd5913-52c9-420c-bcbf-4ed79c3e7b22 -->

You should have read [[systems-simulation/39-arena-3|39 — Arena 3]].

After this lesson you will be able to:

1. build an airport security model with a DECIDE module;
2. model balking with a condition-based DECIDE and NQ;
3. say what the Input Analyzer, Process Analyzer and OptQuest are for.

## What branching is
<!-- bite: 46dd3d3a-4416-4fc8-af08-4949a628b538 -->

[[systems-simulation/39-arena-3|Lesson 39]]'s bank had one path. But what if one path is not enough? Here entities split: some passengers fail a check, some customers see a long line and leave. Both use **DECIDE**, by probability or by condition. Then a short tour of Arena's other tools, which tie it back to input analysis and output analysis.

## Think of it like this
<!-- bite: 69e12d02-72f3-49e9-9d72-318b04a23118 -->

Think of airport security itself. Every passenger joins the same queue and shows ID, then most wave through while a few are pulled aside — the split is decided at the desk, by chance for the unlucky few. And in the departures hall outside, other travellers glance at the check‑in line's length and walk away without joining at all.

DECIDE modules are those two moments inside a model: a by‑chance split for the pulled‑aside few, and a by‑condition split for the walk‑aways. **Where the analogy stops working.** Real officers pull people aside for observed reasons, while a by‑chance DECIDE at $93\%$ forgets entirely why anyone was denied — fine for counts, blind for causes.

## Terms used in branching models
<!-- bite: b9359d16-90e1-4969-83b8-39a26ed695a3 -->

1. **DECIDE by chance:** This is a branching module sending entities down paths with stated probabilities, such as $93\%$ pass.
2. **DECIDE by condition:** This is a branching module testing a condition, such as `NQ(queue) >= 4`, sending entities either way.
3. **NQ(queue):** This is the number currently waiting in a named queue, the condition balking tests read.

## Terms used in branching models: analysers
<!-- bite: 80f888e5-669c-4930-ab2e-63af19747443 -->

4. **Input Analyzer:** This is Arena's tool fitting distributions to data with goodness‑of‑fit statistics ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]] inside Arena).
5. **Process Analyzer:** This is the tool running many named scenarios in a batch and comparing them, such as $1$, $2$ and $3$ tellers.
6. **OptQuest:** This is the tool searching automatically for the best design configuration, [[systems-simulation/36-output-analysis|lesson 36]]'s optimisation inside Arena.

## The airport security problem
<!-- bite: 5f82a177-6ab5-4253-acfb-dd843a9d4d29 -->

A practice problem. Passengers arrive with exponential inter-arrival times, mean 2 minutes. The ID check takes TRIA(0.75, 1.5, 3) minutes. 93% of passengers pass; 7% are denied. Run 20 days and find: average time in system, longest time in system, maximum number waiting, and the proportion of time the officer is busy.

## The airport model in Arena
<!-- bite: b751ef3f-15b4-45a0-8d99-8ae985bcfd1f -->

The flow uses five modules:

1. **CREATE:** EXPO(2) minutes.
2. **PROCESS:** the ID check, seizing the officer, delay TRIA(0.75, 1.5, 3), release.
3. **DECIDE:** "2-way by chance", 93% true (pass), 7% false (denied).
4. **DISPOSE** on each path: one for cleared passengers, one for denied.

![An Arena flowchart for airport security: CREATE with EXPO(2) feeds a PROCESS ID check with TRIA(0.75, 1.5, 3), which feeds a DECIDE that sends 93 percent to a DISPOSE for cleared passengers and 7 percent to a DISPOSE for denied passengers.](images/ss-arena-airport.svg)

## Worked example 1: the officer's expected utilisation
<!-- bite: 97ecc07b-4cdf-4ba8-a073-e433ac6dfbcd -->

**Formula.** Expected utilisation $=$ mean service time $/$ mean inter‑arrival time; triangular mean $= (\min + \text{mode} + \max)/3$.

**Knowns:** arrivals EXPO$(2)$ minutes; ID check TRIA$(0.75, 1.5, 3)$ minutes. **Want:** the officer's busy proportion $=?$

## Worked example 1 continued: where each answer comes from
<!-- bite: 1b3f5354-234a-4ba4-a3bf-9fa8d4fe74be -->

1. **Proportion of time the officer is busy:** the resource's utilisation. Expect about mean check time ÷ mean gap. The mean of TRIA(0.75, 1.5, 3) is (0.75 + 1.5 + 3) ÷ 3 = 1.75 minutes, so utilisation ≈ 1.75 ÷ 2 = **0.875**.
2. **Average and longest time in system:** the time-in-system statistic, its average and maximum.
3. **Maximum number waiting:** the queue statistic's maximum.

## Seeing worked example 1
<!-- bite: d6bcaa38-d8db-4abf-be40-64248e8839be -->

![Expected officer utilisation at airport security: the ID check TRIA(0.75, 1.5, 3) has mean 1.75 minutes against EXPO(2) arrivals with mean gap 2 minutes, so utilisation is about 1.75 divided by 2 equals 0.875.](images/ss-38-airport-util.svg)

## Worked example 2: 186 cleared, 14 denied, on average
<!-- bite: 737e6c53-5bb9-46af-a233-d8fec4e3d6d7 -->

**Formula.** Expected count on a by‑chance path $=$ total $\times$ path probability.

**Knowns:** $200$ passengers reach the DECIDE; $93\%$ pass, $7\%$ are denied. **Want:** the expected count on each DISPOSE $=?$

## Worked example 2 continued: the split the report should show
<!-- bite: ab4fbd37-ceb2-4405-8819-e96cb7dcb1f8 -->

**Put in the values:** cleared $= 200 \times 0.93 = \mathbf{186}$; denied $= 200 \times 0.07 = \mathbf{14}$ — expectations to set beside the report's actual counts, whose difference from $186/14$ is sampling variation across replications.

## Seeing worked example 2
<!-- bite: 907b23f7-510a-45c0-9cef-ace885ea651b -->

![Expected split of 200 passengers at the airport DECIDE module by chance: 93 percent cleared gives an expected 186 passengers and 7 percent denied gives an expected 14, the two paths the model counts through separate DISPOSE modules.](images/ss-38-decide-counts.svg)

## Modelling balking
<!-- bite: d67ccf32-1e2b-45e9-a36e-4f8e385a78d8 -->

Customers who see 4 or more people waiting leave without joining. Put a **condition-based DECIDE** before the PROCESS:

1. Condition: `NQ(Teller.Queue) >= 4`.
2. If true: send the customer to a second DISPOSE, "Balked".
3. If false: on to the PROCESS as usual.

The count of entities reaching the "Balked" DISPOSE is the number of customers lost, which is often the measure the manager cares about most.

## Worked example 3: four arrivals meet the balking rule
<!-- bite: b42a9d89-cc15-4968-9073-40ff0e2f3aec -->

**Setup.** Customers balk when $4$ or more are waiting: `NQ(Teller.Queue) >= 4` sends them to the Balked DISPOSE before PROCESS. Trace four arrivals reading queue lengths $2$, $4$, $5$, $3$ in turn.

1. **Reads $2$:** condition false — joins the line.
2. **Reads $4$:** condition true — balks, counted lost at its own DISPOSE.
3. **Reads $5$:** balks likewise. **Reads $3$:** joins.

**Put in the values:** $2$ of $4$ arrivals balked $-$ the lost count the Balked DISPOSE tally reports, and the number a manager reads first.

## Seeing worked example 3
<!-- bite: ac133bee-b241-4ead-9b16-4536da869cb5 -->

![Modelling balking with a condition DECIDE before the PROCESS module: each arrival reads the number waiting; if 4 or more are waiting the customer is sent to a Balked DISPOSE and counted lost, and otherwise it joins the queue and is served as usual.](images/ss-38-balking-trace.svg)

## Arena's other tools
<!-- bite: 6a94bce1-46ef-4edf-b8a4-54fb6329c3c3 -->

1. **Input Analyzer:** fits distributions to data, from about 11 in its library, and reports the best fit with goodness-of-fit statistics. This is input analysis ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]]) inside Arena.
2. **Process Analyzer:** runs many scenarios in a batch and compares them, such as one, two and three tellers side by side.
3. **OptQuest:** searches for the best design configuration, the optimisation of [[systems-simulation/36-output-analysis|lesson 36]].

## Worked example 4: choosing the tool for three jobs
<!-- bite: 84b3205c-ab00-4056-a05f-7b98619d6198 -->

**Setup.** Match each job to its Arena tool before running anything.

1. **Fit distributions to a folder of arrival timestamps:** the **Input Analyzer** reports the best fit with goodness‑of‑fit statistics — input analysis, [[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]], inside Arena.
2. **Compare one, two and three tellers side by side:** the **Process Analyzer** runs the scenarios in a batch.
3. **Search staffing levels for the best wait‑versus‑cost trade‑off automatically:** **OptQuest**, [[systems-simulation/36-output-analysis|lesson 36]]'s optimisation.

## Seeing worked example 4
<!-- bite: 65f1928d-765c-4bf6-83b2-f3aeed1242be -->

![Choosing Arena analysis tools by job: fitting distributions to data is the Input Analyzer job, running and comparing named scenarios such as one, two and three tellers is the Process Analyzer, and searching automatically for the best design configuration is OptQuest.](images/ss-38-tools.svg)

## Putting the subject together
<!-- bite: 10d6c75e-facb-456e-9b5c-03d2cbc04fa5 -->

Arena is where every earlier part meets. Input distributions from [[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]] go into CREATE and PROCESS. Arena's random numbers rest on [[systems-simulation/18-random-numbers-1|lesson 18]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]]. The queue and its statistics are [[systems-simulation/12-queueing-systems-1|lesson 12]]–[[systems-simulation/17-the-mmc-queue|lesson 17]]. Checking the model against theory is [[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/35-verification-and-validation-3|lesson 35]]. And a Monte Carlo model ([[systems-simulation/24-monte-carlo-simulation|lesson 24]]) is the same software with no clock: CREATE, ASSIGN, RECORD, DISPOSE with many replications.

## Common pitfalls
<!-- bite: 7c7e5091-ebf0-4b91-b8ff-21551d61fca4 -->

1. **One DISPOSE for every path.** Use one per exit, so each path is counted separately.
2. **Putting the balking DECIDE after PROCESS.** The customer must decide before joining the line.
3. **Reading "longest time" from the average.** It comes from the maximum of the time-in-system statistic.
4. **One DISPOSE for cleared and denied.** Separate exits are what make the $186/14$ split of worked example 2 countable at all.
5. **Testing NQ after service starts.** Balking is decided on arrival, before joining (worked example 3); a condition inside PROCESS counts nobody lost.
6. **Reaching for OptQuest to compare two designs.** Named scenarios are the Process Analyzer's job; search is for open configuration spaces (worked example 4).

That completes the subject's Arena part. The [[systems-simulation/ssg-517-question-bank|question bank]] maps every past question to its lesson, so you can practise each one closed-book.

## Limits: branches count paths, they do not explain them
<!-- bite: ee461cde-23cc-4430-ac5f-0badd1b0caac -->

- **By‑chance DECIDE forgets reasons.** The $7\%$ denied are counted, never explained; cause‑seeking needs attributes and conditions, not probabilities alone.
- **NQ thresholds are policies.** "Balk at $4$ or more" (worked example 3) is an assumption about patience; [[systems-simulation/13-queueing-systems-2|lesson 13]]'s behaviour kinds each deserve their own test.
- **Analysers inherit the model's sins.** Input Analyzer fits and OptQuest searches only as well as the model and data [[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/36-output-analysis|lesson 36]] built underneath them.

## Check your understanding
<!-- bite: ac229d1f-6ae3-44c6-a389-599424985490 -->

Try each one before you open the answer.

1. <!-- q: exact id="45cee929" answer="0.875" accept="7/8|87.5%" -->
   Passengers arrive at a security desk with EXPO(2) minutes between them, and the check takes TRIA(0.75, 1.5, 3) minutes. What utilisation should the officer have?

   <details><summary>Answer</summary>

   About 0.875. The triangular mean is (0.75 + 1.5 + 3) ÷ 3 = 1.75 minutes, and 1.75 ÷ 2 = 0.875.

   </details>

2. <!-- q: exact id="7831af2c" answer="0.8" accept="4/5|80%" -->
   A ticket desk has EXPO(5) minutes between arrivals and a service time of TRIA(2, 4, 6) minutes. What utilisation should the clerk have?

   <details><summary>Answer</summary>

   0.8: the triangular mean is (2 + 4 + 6) ÷ 3 = 4 minutes, and 4 ÷ 5 = 0.8.

   </details>

3. <!-- q: mcq id="d02d92b6" -->
   How do you model customers who leave without joining when 5 or more are already waiting?

   - [ ] A probability DECIDE after the PROCESS
   - [x] A condition DECIDE before the PROCESS, testing NQ of the queue ≥ 5, sending balkers to their own DISPOSE
   - [ ] A larger resource capacity
   - [ ] A RECORD module

   <details><summary>Answer</summary>

   A condition-based DECIDE before the PROCESS, using NQ to read the queue length, with a separate DISPOSE for those who leave.

   </details>

4. <!-- q: mcq id="522e7fa7" -->
   Which Arena tool would you use to compare one, two and three tellers in one batch of runs?

   - [ ] Input Analyzer
   - [x] Process Analyzer
   - [ ] The run controller
   - [ ] RECORD

   <details><summary>Answer</summary>

   Process Analyzer, which runs and compares scenarios. OptQuest would search for the best number automatically.

   </details>

5. <!-- q: open id="a4d838af" -->
   In the airport security model, where in Arena's report do you find (a) the proportion of time the officer is busy and (b) the maximum number waiting?

   <details><summary>Answer</summary>

   (a) The officer resource's utilisation. (b) The maximum of the ID check queue's number-waiting statistic.

   </details>

## Check your understanding: worked problems
<!-- bite: c4849e4b-bd87-43ad-ae9f-9d8820b3bffb -->

Mean first, counts second, on each calculable one.

1. <!-- q: exact id="adccba53" answer="0.5" accept="1/2|50%" -->
   A ticket desk has EXPO$(6)$ minutes between arrivals and a service time of TRIA$(1, 3, 5)$ minutes. What utilisation should the clerk have?

   <details><summary>Answer</summary>

   Formula: triangular mean $= (1 + 3 + 5)/3 = 3$ minutes, so utilisation $\approx 3/6 = \mathbf{0.5}$.

   </details>

2. <!-- q: exact id="71d2d1ed" answer="21" -->
   $300$ passengers reach a by‑chance DECIDE that denies $7\%$. How many are expected to be denied?

   <details><summary>Answer</summary>

   Formula: expected count $= 300 \times 0.07 = \mathbf{21}$ passengers (with $279$ cleared).

   </details>

3. <!-- q: mcq id="41cf47c2" -->
   Customers leave without joining when $3$ or more are already waiting. How is this written as an Arena condition DECIDE before the PROCESS?

   - [ ] `NQ(queue) > 30`
   - [x] `NQ(queue) >= 3`, sending matches to a separate Balked DISPOSE
   - [ ] A probability DECIDE of $3\%$ after PROCESS
   - [ ] A RECORD module counting arrivals

   <details><summary>Answer</summary>

   The condition reads the current queue length on arrival: matches ($\ge 3$ waiting) go to their own DISPOSE so balked customers are counted, as in worked example 3.

   </details>

4. <!-- q: open id="8e897797" -->
   A manager has $40$ hours of arrival timestamps to fit, three staffing scenarios to compare this week, and a budget question about the best staffing level next quarter. Name the Arena tool for each job and what it returns.

   <details><summary>Answer</summary>

   Fit the timestamps with the Input Analyzer (best‑fit distribution with goodness‑of‑fit statistics). Compare the three staffing scenarios with the Process Analyzer (batch runs side by side). Search staffing levels against wait and cost next quarter with OptQuest (the best configuration it finds). One tool per job, as in worked example 4.

   </details>

## Before moving on
<!-- bite: 5b6aae0f-0755-47bb-91ca-cde4e2d5e077 -->

You can build branching models in Arena, model balking, and name Arena's analysis tools. You've reached the end of the Arena lessons. **Next:** [[systems-simulation/41-slx|41 — SLX]]: the same queueing ideas in the SLX simulation language, traced on this subject's own examples. The [[systems-simulation/ssg-517-question-bank|question bank]] still maps every past question to its lesson for closed-book practice.

## Related
<!-- bite: 055d472f-9b23-493b-a826-8708d77611dc -->

- Previous: [[systems-simulation/39-arena-3|39 — Arena 3]] — building and checking the single‑server bank.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: fe38f9cf-011c-42cc-8103-38c844c05441 -->

**Level:** Intermediate. **Covers:** the airport security model, DECIDE by chance and by condition, balking with NQ, the Input Analyzer, Process Analyzer and OptQuest, and how the subject fits together.

**Where it sits:** part 4 of 4 on Arena; [[systems-simulation/41-slx|lesson 41]]–[[systems-simulation/43-extend|lesson 43]] now follow on other simulation languages.

**Source:** the author's own SSG 517 study notes, section 8. The ticket desk quiz is added for this lesson; the flowchart comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples (airport utilisation from the triangular mean, expected DECIDE counts $186/14$, a four‑arrival balking trace, and choosing among the three analysers) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, the missing **Next:** restored pointing at [[systems-simulation/41-slx|lesson 41]], the About's falsified "last lesson" corrected, and a worked-problems quiz taking the lesson from 5 to 9 questions.
