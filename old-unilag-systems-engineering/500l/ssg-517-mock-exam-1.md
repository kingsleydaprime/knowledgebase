---
id: b500accc-d08e-42b9-aa94-3c7143ba0ff6
kind: exam
minutes: 120
choose: 4
---

# SSG 517 Mock Exam 1: The 2025/26 Paper Format

A 2-hour mock following the real SSG 517 format evidenced in the question bank: answer four questions out of six, 15 marks each split 5 + 5 + 5, every question a short case study. Sit it closed book, on paper, in one go.

**Instructions:** answer **four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1

### (a) Inputs and measures for the plant
<!-- q: open id="fbdc8b02" marks="5" -->

A plant produces in batches, its machines break down at random, customer demand is random, and demand is seasonal. Identify four input variables and three performance measures for a simulation of this system. (5 marks)

<details><summary>Solution</summary>

Inputs (any four, 1 mark for naming with its kind): batch processing times (continuous, a distribution per machine), time between failures (exponential‑style gaps), repair times, customer order inter‑arrival times, order sizes, seasonal demand pattern by period (nonstationary, lesson 29). Performance measures (any three, ½ mark naming + ½ for the decision): customer service level (customers fully met — accept or reject orders), machine utilisation (staffing/maintenance), downtime probability (maintenance adequacy), average inventory level (warehouse sizing). A measure with no decision attached earns no second half‑mark.

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (b) Production, inventory and demand
<!-- q: open id="fd761cce" marks="5" -->

Explain the relationships between production rate, inventory level and customer demand, and how variability affects them. (5 marks)

<details><summary>Solution</summary>

Production fills the warehouse and demand drains it; stock at any moment is the running difference (2 marks: one for each direction of flow, one for stock as the difference). Variability attacks from both sides (2 marks): a breakdown or slow batch at the same moment as a large order empties stock even when average production exceeds average demand, while fast production into slack demand blocks at capacity and strands utilisation. Averages alone hide this timing (1 mark) — seasonally, winter demand peaks must be met by stock built in slack months or not at all.

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (c) A conceptual model of the plant
<!-- q: open id="4206f768" marks="5" -->

Describe a conceptual model of the plant, with its boundary, entities, resources, decision points and feedback. (5 marks)

<details><summary>Solution</summary>

Boundary (1 mark): production line and warehouse inside; suppliers and customers' premises outside, orders crossing inward. Entities and resources (2 marks): batches/products flow as entities; machines are resources seized for processing and lost to breakdowns. Decision points (1 mark): start/block production at the warehouse target and restart levels, and the order‑serving loss policy when stock falls short. Feedback (1 mark): inventory level gates production — full warehouse blocks the line, empty warehouse starves orders — the loop of lesson 26's logic.

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]] and [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]].

</details>

## Question 2

### (a) Verification, validation, calibration
<!-- q: open id="24d9073e" marks="5" -->

Stakeholders doubt the outputs of a delivery network simulation. Distinguish verification, validation and calibration in this context. (5 marks)

<details><summary>Solution</summary>

Verification (2 marks): does the program match its conceptual design — e.g. trace a truck through depot loading exactly as specified; built right. Validation (2 marks): does the design match reality — compare modelled route times with delivery records; the right model. Calibration (1 mark): the repeated comparing‑adjusting‑comparing loop that closes a validation gap until accuracy is acceptable.

**Revise:** [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

</details>

### (b) Face validity
<!-- q: open id="99412d17" marks="5" -->

Explain face validity and why it matters for these stakeholders. (5 marks)

<details><summary>Solution</summary>

Face validity (2 marks): people who know the system — dispatchers, depot managers, drivers — judge whether the model's logic and behaviour look reasonable. Matters (3 marks): it is quick and cheap; it catches obviously wrong behaviour early; and showing users their knowledge was used builds buy‑in for acting on results. Limit (in the marks): it is subjective, so it must be backed by data‑based tests before decisions rest on it.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

### (c) Calibrating iteratively
<!-- q: open id="d4e9edd8" marks="5" -->

Describe how you would calibrate the delivery model iteratively. (5 marks)

<details><summary>Solution</summary>

Compare modelled delivery times with actual records (1 mark); find where they differ, such as the model $15\\%$ too fast on city routes (1 mark); adjust an assumption or parameter — distances, speeds, loading times, vehicle capacity (1 mark); rerun and compare again (1 mark); stop inside the agreed tolerance, test on held‑back data never used for tuning, and document the valid range (1 mark).

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 3

### (a) Input analysis for traffic
<!-- q: open id="ac0291cf" marks="5" -->

What is input analysis, and why is it important for a traffic model? (5 marks)

<details><summary>Solution</summary>

Input analysis (2 marks): choosing a distribution for each random input from real data — collect, choose, estimate parameters, test the fit (lessons 27–28). Importance (3 marks): wrong inputs give wrong outputs however good the model (GIGO) — constant gaps that never bunch hide the very queues the traffic model exists to size; a single daily rate erases the rush hour; a wrong rate mis‑sizes every junction and lane decision downstream.

**Revise:** [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]].

</details>

### (b) Discrete against continuous, with distributions
<!-- q: open id="8b690ea4" marks="5" -->

Distinguish discrete and continuous input variables, with traffic examples and a suitable distribution for each. (5 marks)

<details><summary>Solution</summary>

Discrete (2 marks): counts taking separate whole values — vehicles arriving per minute, passengers per vehicle — Poisson for independent arrival counts, binomial/empirical for bounded counts. Continuous (2 marks): times and speeds taking any value in a range — gaps between vehicles (exponential, the Poisson process read backwards), trip durations and repair/journey times (gamma, Weibull or lognormal: positive and skewed), speeds (normal or lognormal). One wording mark for tying each example to its kind.

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

</details>

### (c) Three factors in the choice
<!-- q: open id="21f9f96e" marks="5" -->

Give three factors that influence the choice of an input distribution. (5 marks)

<details><summary>Solution</summary>

Any three developed (not merely named): discrete or continuous nature of the variable; how much data exists (plenty invites fitting and testing, little invites expert triangular bounds); what experts can say about the process (minimum/mode/maximum); the physical process itself — independent arrivals point Poisson/exponential, bounded fractions point beta, averages point normal. A factor named with its consequence for the choice earns its marks; a bare list does not.

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

</details>

## Question 4

### (a) Insufficient and nonstationary data
<!-- q: open id="79bd3adf" marks="5" -->

A hospital model faces insufficient data and nonstationary arrivals. Explain both challenges. (5 marks)

<details><summary>Solution</summary>

Insufficient data (2 marks): records may be missing, thin or never cleaned, so distributions must be guessed from experts (minimum/mode/maximum, quantiles) and the physical process, then priced by sensitivity analysis. Nonstationary data (3 marks): arrival rates change over the day and week — averaging them into one rate erases the evening peak, understates queues exactly when the hospital is stressed, and fails validation against peak records; handled per‑period (NHPP).

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

### (b) Ignoring correlation
<!-- q: open id="ca89e140" marks="5" -->

Explain how correlated data affects the model if it is ignored. (5 marks)

<details><summary>Solution</summary>

When busy periods also bring longer service, the effects pile up: more customers and each taking longer (2 marks). Modelling the inputs independently loses that pile‑up, producing too little variability — queues shorter and delays smaller than reality (2 marks) — so staffing and bed decisions built on it are over‑optimistic exactly at the peaks that size the system (1 mark).

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

### (c) Handling correlated and mixture data
<!-- q: open id="44b1c5c7" marks="5" -->

Describe techniques for handling correlated data and mixture distributions. (5 marks)

<details><summary>Solution</summary>

Mixtures (2 marks): model piece by piece — with probability $0.7$ draw from the quick‑treatment distribution, otherwise from the long‑procedure one — or sample the empirical (smoothed) distribution, a form of bootstrapping. Correlation (3 marks): identify the kind of dependence, propose a joint model (multivariate normal for related variables, time‑series models such as ARMA/EAR for serial correlation), estimate its parameters, validate the fit — or bootstrap whole records jointly so the dependence survives sampling.

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

## Question 5

### (a) Microgrid terms, with examples
<!-- q: open id="1d3578e0" marks="5" -->

Define input parameters, performance measures, system variables and simulation assumptions, with examples from a smart microgrid model. (5 marks)

<details><summary>Solution</summary>

Input parameters (1 mark): quantities fed to the model describing randomness and settings — solar generation and load profiles by hour. Performance measures (1½ marks): quantities judged — unserved energy, operating cost, battery throughput. System variables (1 mark): states tracked through the run — battery charge level, grid connection status. Assumptions (1½ marks): stated simplifications — the battery charges only from surplus renewable power, islanding lasts at most two hours — each tied to its microgrid example.

**Revise:** [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]] and [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (b) Five development steps for the microgrid
<!-- q: open id="596d72db" marks="5" -->

Describe five steps in developing the microgrid model, one sentence each about the microgrid. (5 marks)

<details><summary>Solution</summary>

One mark per step, each tied to the microgrid: analyse the problem (define the boundary: generators, battery, loads and grid connection, and the measures — loss‑of‑load hours and cost) (1); collect data (hourly generation and load records, battery limits) (1); construct the model (source → charge control → battery → loads/grid flow) (1); verify and validate it (trace a charge–discharge cycle against the design, then compare simulated unserved energy with the real feeder's records) (1); design experiments (battery sizes and islanding rules) and recommend (1). Any five of the eight steps, correctly sequenced, earn the marks.

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]].

</details>

### (c) Two ways to represent the model
<!-- q: open id="c8b30f5a" marks="5" -->

Explain two techniques for representing the microgrid model, and when each is used. (5 marks)

<details><summary>Solution</summary>

Flow diagram (2½ marks): when logic and decision order matter — use renewable power first, then the battery, then the grid, drawn as the switching sequence. State chart (2½ marks): when equipment moves between modes — battery charging/discharging/idle and grid connected/islanded, drawn as states with the transitions that move between them. (Entity‑relationship modelling of generators, loads and meters earns the same marks when relations are the job.)

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]].

</details>

## Question 6

### (a) The Arena bank flowchart
<!-- q: sketch id="a91c3f6d" marks="5" -->

Inter‑arrival times are exponential with mean $5$ minutes; service times are normal with mean $4$ and standard deviation $1$ minute; one teller, first come first served. Draw the Arena flowchart for this bank. (5 marks)

<details><summary>Solution</summary>

![The mock 1 bank flowchart: CREATE with exponential arrivals of mean 5 minutes feeds PROCESS where the teller seizes, delays NORM(4,1) and releases, then DISPOSE removes the customer.](../../systems-simulation/images/ss-m1-arena-flow.svg)

What to check:
- CREATE (EXPO(5)) flowing into PROCESS, then DISPOSE, connected in that order;
- PROCESS set to Seize, Delay, Release with the teller resource and NORM(4,1) delay;
- no extra module on the single path — one teller, FIFO.

**Revise:** [[systems-simulation/37-arena-1|37 — Arena 1]] and [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

### (b) Setting up the run
<!-- q: open id="1f02b8e4" marks="5" -->

Explain how you would set up the run for the bank model: replication length, number of replications and time units. (5 marks)

<details><summary>Solution</summary>

Replication length (2 marks): the bank closes, so use its real opening hours — a terminating simulation starting empty each day, as in lesson 37. Number of replications (2 marks): $10$–$30$ independent runs, each a random sample, so averages carry $95\\%$ half‑widths (lesson 34). Base time units (1 mark): minutes, matching EXPO(5) and NORM(4,1), so the report reads in minutes.

**Revise:** [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

### (c) Checking the bank against theory
<!-- q: exact id="2b47d5c9" marks="5" answer="8.5" -->
For the bank in part (a) ($\lambda = 0.2$ per minute, service mean $4$, standard deviation $1$), use the Pollaczek‑Khinchine formula $W_q = \\lambda E[S^2]/(2(1-\\rho))$ to find the expected average wait in the queue, in minutes. (5 marks)

<details><summary>Solution</summary>

$\\rho = 4/5 = 0.8$; $E[S^2] = 1 + 16 = 17$ (1 mark for utilisation, 1 for the second moment). $W_q = 0.2 \\times 17/(2 \\times 0.2) = 3.4/0.4 = \\mathbf{8.5}$ minutes (2 marks for substitution and arithmetic), with $L_q = \\lambda W_q = 1.7$ customers by Little's law as the accompanying check (1 mark). A report near $8.5 \\pm$ its half‑width passes this validation; M/M/1 formulas would not apply, service being normal.

**Revise:** [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

## About this mock exam

Format evidence: the existing question bank records the SSG 517 2025/26 paper as “answer four questions out of six in 2 hours; 15 marks each, split 5 + 5 + 5” with every question a short case study. This mock copies that format exactly and rebuilds those six case questions with worked solutions; the bank itself warns its wording was rebuilt from answer outlines, so check the real paper where available. Every number is asserted in `scripts/diagrams/systems_simulation.py` (`ss22_checks`, plus the pre‑existing Pollaczek‑Khinchine asserts) before use; the flowchart picture comes from the same script.
