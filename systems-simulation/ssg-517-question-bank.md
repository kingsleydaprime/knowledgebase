---
id: d57e1f54-706e-489c-af27-5c9c575c86af
kind: reference
---

# SSG 418 and SSG 517 Question Bank

Every past and practice question from SSG 418 (Systems Simulation 1: the 2021/22 and 2023/24 papers and the practice questions) and SSG 517 (Systems Simulation 2: the 2024/25 and 2025/26 papers) that the author collected, in one place. The questions are left unsolved on purpose, and each one points to the lesson that teaches it. The two SSG 517 papers and the SSG 418 2023/24 paper are solved in the mock exams.

**How to use this:** attempt each question closed-book, on paper, as if in the exam. Then open the linked lesson and compare. The value is in the attempt.

**How to answer a case question:** (1) define the term in one line, (2) apply it to the case with a concrete example from the scenario, (3) add the reason or consequence. A definition with no example from the case loses marks.

---

## SSG 517, 2025/26 paper

**Format:** answer any four questions out of six in 2 hours; 15 marks each, split 5 + 5 + 5. Every question is a short case study. The whole paper, with worked answers, is [[old-unilag-systems-engineering/500l/ssg-517-mock-exam-1|SSG 517 Mock Exam 1]].

### Question 1: a manufacturing system

A medium-scale manufacturing firm produces consumer goods in batches using semi-automated machines. Finished products are stored in a warehouse and dispatched based on stochastic customer demand. The system is affected by machine breakdowns, variable processing times, and seasonal demand fluctuations.

- **(a)** Identify and classify: (i) four key input variables (deterministic or stochastic); (ii) three relevant performance measures for evaluating system efficiency. (5 marks) → [[systems-simulation/28-model-building-2|28 — Model Building 2]]
- **(b)** Analyse the relationships among production rate, inventory level, and customer demand. Explain how variability in one affects the others and overall system performance. (5 marks) → [[systems-simulation/28-model-building-2|28 — Model Building 2]]
- **(c)** Develop a conceptual model of the system using a structured flow diagram or well-labelled process description. Clearly indicate system boundaries, feedback loops, and decision points. (5 marks) → [[systems-simulation/27-model-building-1|27 — Model Building 1]], [[systems-simulation/28-model-building-2|28 — Model Building 2]]

### Question 2: credibility of a logistics model

A logistics company has developed a simulation model to evaluate delivery performance across multiple distribution centres. However, stakeholders question the reliability of the model outputs.

- **(a)** Clearly distinguish between verification, validation, and calibration within the context of this logistics simulation. (5 marks) → [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]]
- **(b)** Explain the concept of face validity and assess its importance in gaining stakeholder confidence in this case. (5 marks) → [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]]
- **(c)** Describe the iterative calibration process and explain how it can be applied to improve the accuracy and credibility of the logistics simulation model. (5 marks) → [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]]

### Question 3: input modelling for urban traffic

A transport planning agency is developing a simulation model for urban traffic flow. Data collected includes vehicle arrival times, travel speeds, and trip durations, all exhibiting variability.

- **(a)** Explain the concept of input analysis and justify its importance in ensuring realistic simulation outcomes for this system. (5 marks) → [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]]
- **(b)** Distinguish between discrete and continuous probability distributions, providing two relevant examples of each from the traffic system. (5 marks) → [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]]
- **(c)** Discuss three key factors that influence the choice of an appropriate probability distribution for modelling input data in this case. (5 marks) → [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]]

### Question 4: data challenges in a hospital model

A healthcare system simulation is being developed to model patient flow in a busy urban hospital. However, the available data is incomplete, time-dependent, and exhibits interdependencies among variables.

- **(a)** Discuss the challenges posed by: (i) lack of sufficient data; (ii) nonstationary (time-varying) data and their implications on model accuracy. (5 marks) → [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]
- **(b)** Explain how multivariate or correlated data (e.g., patient arrival rates and service times) can influence simulation outputs and decision-making. (5 marks) → [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]
- **(c)** Recommend appropriate modelling techniques for handling: (i) correlated data; (ii) mixture distributions, with brief justification. (5 marks) → [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]

### Question 5: developing a smart microgrid model

A smart microgrid system is to be simulated to evaluate energy distribution efficiency under varying demand and renewable energy supply conditions.

- **(a)** Define the following within the context of the microgrid simulation: (i) input parameters; (ii) performance measures; (iii) system variables; (iv) simulation assumptions. (5 marks) → [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]], [[systems-simulation/28-model-building-2|28 — Model Building 2]]
- **(b)** Outline and explain five key steps involved in developing the simulation model for this system. (5 marks) → [[systems-simulation/27-model-building-1|27 — Model Building 1]]
- **(c)** Discuss two appropriate representation techniques (e.g., flow diagrams, entity-relationship models, or state charts) and justify when each should be used in this case. (5 marks) → [[systems-simulation/27-model-building-1|27 — Model Building 1]]

### Question 6: a bank queue in Arena

A bank branch operates a single-server queue for customer service. Customer interarrival times follow an exponential distribution (mean = 5 minutes), while service times follow a normal distribution (mean = 4 minutes, standard deviation = 1 minute). The queue discipline is First-Come, First-Served (FCFS).

- **(a)** Describe how you would implement this system in Arena, including: (i) modules required (e.g., Create, Process, Dispose); (ii) logical flow of entities through the system; (iii) specification of arrival and service time distributions. (5 marks) → [[systems-simulation/37-arena-1|37 — Arena 1]], [[systems-simulation/39-arena-3|39 — Arena 3]]
- **(b)** Explain how you would: (i) define resources and queues; (ii) set appropriate run parameters (replication length and number of replications); (iii) configure the collection of output statistics. (5 marks) → [[systems-simulation/39-arena-3|39 — Arena 3]]
- **(c)** Identify three key performance measures obtainable from Arena (e.g., average waiting time, resource utilisation, queue length) and explain their relevance for operational decision-making in the bank. (5 marks) → [[systems-simulation/39-arena-3|39 — Arena 3]]

---

## SSG 517, 2024/25 paper

**Format:** answer any three questions out of five in 2 hours; 20 marks each. Every question is a short case study. The whole paper, with worked answers, is [[old-unilag-systems-engineering/500l/ssg-517-mock-exam-2|SSG 517 Mock Exam 2]].

### 2024/25 Question 1: data for an emergency department

A mid-sized urban hospital is experiencing long patient wait times in its emergency department. The hospital administration wants to use simulation to analyze patient flow and identify potential bottlenecks.

- **(a)** Identify and classify at least five key types of data required for the simulation, explaining their relevance. (5 marks) → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]
- **(b)** Evaluate the possible sources of this data and analyze challenges associated with data collection. (4 marks) → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]
- **(c)** Propose systematic methods to enhance the accuracy and representativeness of the collected data. (5 marks) → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]], [[systems-simulation/28-model-building-2|28 — Model Building 2]] (collecting data well)
- **(d)** Develop and justify a validation approach to ensure the simulation results reflect actual hospital performance. (6 marks) → [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]]

### 2024/25 Question 2: customer arrivals at a bank

A commercial bank has noticed fluctuating customer wait times at different hours of the day. You have been asked to develop a simulation model to analyze the customer arrival process.

- **(a)** Compare and justify different data collection methods for recording customer arrival patterns. (4 marks) → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]
- **(b)** Analyze the implications of missing or inconsistent data and formulate appropriate handling techniques. (4 marks) → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]
- **(c)** Develop a data preprocessing framework, explaining its importance for accurate simulation results. (6 marks) → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]
- **(d)** Recommend an appropriate probability distribution to model customer arrivals, providing a reasoned justification for your choice. (6 marks) → [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]], [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]

### 2024/25 Question 3: fitting distributions for a call center

A customer service call center records call arrival times and service durations for a week to optimize resource allocation and minimize wait times.

- **(a)** Design a systematic approach for identifying the best-fit probability distribution for call arrival times and service durations. (5 marks) → [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]], [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]]
- **(b)** Select and justify appropriate statistical tests for validating the chosen probability distributions. (5 marks) → [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]], [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]] (the chi-square test), [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]] (the KS test)
- **(c)** Critically examine potential challenges in fitting the probability distributions and propose strategies to overcome them. (5 marks) → [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]
- **(d)** Evaluate the impact of probability distribution selection on the accuracy and reliability of the simulation model. (5 marks) → [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]], [[systems-simulation/39-arena-3|39 — Arena 3]] (the Pollaczek-Khinchine formula)

### 2024/25 Question 4: credibility of a supply chain model

A simulation model for a supply chain network has been developed, but stakeholders are sceptical about its accuracy.

- **(a)** Define and differentiate the concepts of model verification and validation in simulation. (4 marks) → [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]]
- **(b)** Outline a structured validation process to ensure the model accurately represents the real-world system. (4 marks) → [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]]
- **(c)** Compare at least three techniques for assessing simulation results against actual system performance. (6 marks) → [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]], [[systems-simulation/36-output-analysis|36 — Output Analysis]]
- **(d)** Propose strategies to address discrepancies between model predictions and real-world data, justifying your approach. (6 marks) → [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]], [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]]

### 2024/25 Question 5: a fleet of warehouse robots

A warehouse uses a fleet of autonomous robots to move goods from storage to packing stations. The warehouse wants to optimize the efficiency of its autonomous robotic fleet through simulation.

- **(a)** Develop a conceptual model for simulating the warehouse operations, detailing its key components. (4 marks) → [[systems-simulation/27-model-building-1|27 — Model Building 1]], [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- **(b)** Identify and justify key variables and assumptions required for the simulation. (4 marks) → [[systems-simulation/28-model-building-2|28 — Model Building 2]]
- **(c)** Define key performance metrics that should be tracked in the simulation and analyze their impact on system optimization. (6 marks) → [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]], [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]]
- **(d)** Evaluate potential challenges in implementing the simulation and recommend mitigation strategies. (6 marks) → [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]], [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]

---

## SSG 418, 2023/24 paper

This paper is solved, as a timed exam, in [[old-unilag-systems-engineering/400l/ssg-418-mock-exam-1|SSG 418 Mock Exam 1]].

### Q1: congestion in a capital city

- **(a)** The government wants to cut traffic congestion in the capital with a bypass, a congestion tax or better public transport. Why can't it simply experiment on the real roads? → [[systems-simulation/02-when-to-simulate|02 — When to Simulate]]
- **(b)** Outline the steps of a simulation study for this problem. → [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1: The Twelve Steps]]
- **(c)** What data would the model need? → [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]]

### Q2: a network upgrade

- A company plans to replace the switches in its network. Explain how you would use simulation to judge the upgrade: what kind of model, which outputs to measure, and what makes it hard. → [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1: Configurations and Characteristics]], [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1: The Performance Measures]] and [[systems-simulation/36-output-analysis|36 — Output Analysis]]

### Q3: a robotic assembly line

- Parts arrive at station A, robots carry them to assembly at B and to a quality check at C, and failed parts go back for rework. Explain why this is a system, draw its flow, and name its entities, attributes, activities, resources and queues. → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]] and [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]]

### Q4: the student population of a university

- Draw a causal loop diagram for a university's student population, with admissions, graduations and crowding, and turn it into a stock-and-flow model. → [[systems-simulation/08-system-dynamics-and-causal-loops|08 — System Dynamics: Stocks, Flows and Causal Loops]]

  <details><summary>Check</summary>

  Admissions → students (+), students → crowding (+), crowding → admissions (−): balancing. Students → graduations (+), graduations → students (−): balancing. Stock: students; inflow: admissions; outflows: graduations ($S$ over the average stay) and dropouts. $dS/dt = \text{admissions} - \text{graduations} - \text{dropouts}$.

  </details>

### Q5: a drill in GPSS/H

- Castings arrive at a drill every $10 \pm 2.5$ minutes and take $13.5 \pm 3.0$ minutes to drill. Write the GPSS/H model, then discuss the report the paper gives (utilisation 0.991, the queue still growing at the end of the run) and recommend a fix. → [[systems-simulation/26-gpss-2|26 — GPSS/H 2: Two Complete Models]]

  <details><summary>Check</summary>

  `GENERATE 10,2.5` / `QUEUE` / `SEIZE DRILL` / `DEPART` / `ADVANCE 13.5,3.0` / `RELEASE DRILL` / `TERMINATE 1`. The traffic intensity is $13.5/10 = 1.35 > 1$, so the queue grows without limit. A second drill gives $1.35/2 = 0.675$ per drill; a drill faster than 10 minutes a casting also works.

  </details>

---

## SSG 418, 2021/22 paper

Only some of this paper's numbering was kept. All the questions below are solved in [[old-unilag-systems-engineering/400l/ssg-418-mock-exam-2|SSG 418 Mock Exam 2]], with added numbers.

### Q3: a pendulum on a moving support

- Derive the equation of motion of a pendulum whose support moves sideways, and linearise it for small swings. → [[systems-simulation/06-models-of-technical-systems|06 — Models of Technical Systems: Second-Order Circuits and the Moving Pendulum]]

  <details><summary>Check</summary>

  $l\ddot\theta + g\sin\theta = -\ddot u\cos\theta$. For small $\theta$, with $\theta \approx (y - u)/l$: $\ddot y = \dfrac{g}{l}(u - y)$.

  </details>

### Q4: an RLC circuit

- A source $V_a$ feeds a resistor $R$ in series with an inductor $L$ and a capacitor $C$ in parallel. Derive the model for the inductor current. → [[systems-simulation/06-models-of-technical-systems|06]]

  <details><summary>Check</summary>

  $V_a = Ri + v$, $i = C\dot v + i_L$ and $v = L\dot i_L$ give $RLC\,\ddot i_L + L\,\dot i_L + R\,i_L = V_a$.

  </details>

### Q5 (c): a TV repair shop in GPSS/H

- One repairman handles three kinds of job: overhauls arriving every $40 \pm 8$ hours ($10 \pm 1$ hours each, lowest priority), customer sets every $5 \pm 1$ hours ($120 \pm 30$ minutes, above overhauls), and on-the-spot repairs every $90 \pm 10$ minutes ($15 \pm 5$ minutes) that take the repairman at once. Write the GPSS/H model. → [[systems-simulation/25-gpss-1|25 — GPSS/H 1: Transactions, Resources and Blocks]] and [[systems-simulation/26-gpss-2|26]]

  <details><summary>Check</summary>

  Three GENERATE segments with PRIORITY values; each does QUEUE, SEIZE (PREEMPT for on-the-spot jobs), DEPART, ADVANCE, RELEASE (RETURN after PREEMPT), TERMINATE. A timer segment (GENERATE the run length, TERMINATE 1) and START 1 end the run.

  </details>

### Short questions (numbering not kept)

- Define a model and a simulation, and compare experimenting on the real system with simulating it. → [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]] and [[systems-simulation/02-when-to-simulate|02]]
- Draw the ways to study a system (the real system or a model; physical or mathematical; analytical or simulation). → [[systems-simulation/04-modelling-1|04 — Modelling 1: Why We Model and How Purpose Shapes the Model]]
- State the two principles for building mathematical models, and the procedure for a good one. → [[systems-simulation/05-modelling-2|05 — Modelling 2: Mathematical Models From First Principles]]
- For an inventory, a production line and a bank, give the entities, attributes, activities, events and state variables. → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- Say whether each is discrete or continuous: dropping bombs on a target, tossing a coin, water from a tap, light from a bulb. → [[systems-simulation/03-systems-and-their-components|03]]

---

## SSG 418 practice questions

### Q1 (repeated as Q8): a car assembly line

Welding, painting and inspection stations, with rework of failed cars.

- **(a)** Why is simulation suitable for this system? → [[systems-simulation/02-when-to-simulate|02 — When to Simulate]]
- **(b)** List the steps of the simulation study. → [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1]]
- **(c)** Give two performance measures. → [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]]

### Q2: a bank branch with long queues

- **(a)** Describe the arrival process and the service process. → [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]]
- **(b)** What is queue discipline? Give two examples and say how you would implement one in a model. → [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2]]
- **(c)** Give two key performance indicators. → [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]]
- **(d)** Suggest two strategies to test with the model. → [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]]
- **(e)** Why might a simulation's output differ from the queueing formula's answer? → [[systems-simulation/36-output-analysis|36 — Output Analysis]]

### Q3: a traffic intersection with lights

- **(a)** Identify the entities, attributes and state variables. → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- **(b)** How would you add random events such as accidents to the model? → [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]]
- **(c)** Give two performance measures. → [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]]
- **(d)** How would the model help the city choose light timings? → [[systems-simulation/36-output-analysis|36 — Output Analysis]]

### Q4: delivery times under uncertain weather

- **(a)** What is Monte Carlo simulation? → [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]]
- **(b)** Name the random variables. → [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]]
- **(c)** How does the output help the company's customers? → [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]]

### Q5: hospital ICU beds

- **(a)** Name the entities and their attributes. → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- **(b)** How would you model patient arrivals, including a rate that changes during the day? → [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]
- **(c)** Name two critical events. → [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]]
- **(d)** Give two performance measures. → [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]]

### Q6: core concepts

- **(a)** What is an entity? → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- **(b)** Give three attributes of an airport passenger. → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- **(c)** Distinguish an attribute from a state variable. → [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]
- **(d)** Why are real experiments often not possible? → [[systems-simulation/02-when-to-simulate|02 — When to Simulate]]
- **(e)** Name two critical events in emergency response. → [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]]
- **(f)** What are GPSS blocks? → [[systems-simulation/25-gpss-1|25 — GPSS/H 1]]

### Q7: theory and practice

- **(a)** Distinguish discrete-event from continuous simulation. → [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]]
- **(b)** What role do random numbers play in simulation? → [[systems-simulation/18-random-numbers-1|18 — Random Numbers 1]]
- **(c)** Distinguish verification from validation. → [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]]
- **(d)** What does simulation software provide? → [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]]

---

## Likely questions beyond these papers

The author's notes flag these as likely in other years:

1. Generate random numbers with a given a, c, m and seed, then test them with Kolmogorov-Smirnov or chi-square. → [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]], [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]] and [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]]
2. Hand-simulate a queue from a table of arrivals and service times, and compute the delay, utilisation and time in system. → [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]]
3. Explain Type I, II and III errors with an example. → [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]]
4. Describe the Arena model for a given queue, including a DECIDE module and output statistics. → [[systems-simulation/40-arena-4|40 — Arena 4]]
5. Compare simulation output with the M/M/1 formulas as a validation exercise. → [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]]
6. Write a GPSS/H model for a single-server queue and read its report. → [[systems-simulation/26-gpss-2|26 — GPSS/H 2]]


## 01. Systems and models (lessons 01–07)

New solved practice written from [[systems-simulation/01-what-simulation-is|lesson 01]]–[[systems-simulation/07-types-and-components-of-simulation-models|lesson 07]], with fresh numbers.

### A petrol station's state count

→ [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]]

**A petrol station system starts with 3 cars in it. In order: a car arrives, a car finishes and leaves, a car arrives. How many cars are in the system now, and which of the five components changed?**

<details><summary>Solution</summary>

$3 + 1 - 1 + 1 = \mathbf{4}$ cars. The events (arrivals, departure) changed the state variable — cars in system — at three instants; the component that changed is the **state**, while each car remains an entity with its own attributes (fuel type, litres wanted) throughout.

**Revise:** [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]].

</details>

### Purpose picks the bridge model

→ [[systems-simulation/04-modelling-1|04 — Modelling 1]]

**An engineer must (i) estimate floodwater force on a bridge pier over a season and (ii) find the wind speed at which the deck starts to vibrate dangerously. For each purpose, is a particle-style, rigid-body or deformable-body model the right starting point?**

<details><summary>Solution</summary>

(i) **Particle-style level:** seasonal force needs flows and levels over time, like the aircraft-as-particle case for fuel — keep the path/loads, leave out flexing. (ii) **Deformable:** dangerous vibration *is* flexing over time, which neither a point nor a rigid shape can show. Same bridge, different models, because the purpose decides — neither is "the" model.

**Revise:** [[systems-simulation/04-modelling-1|04 — Modelling 1]].

</details>

## 02. The simulation study (lessons 09–10)

New solved practice written from [[systems-simulation/09-the-simulation-study-1|lesson 09]]–[[systems-simulation/10-the-simulation-study-2|lesson 10]], with fresh scenarios.

### Where the clinic study goes back

→ [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1]]

**A clinic model's average queue comes out at three times the real clinic's, although the program was verified against its design. Where does the twelve-step study go back to, and why not to fixing code?**

<details><summary>Solution</summary>

Back to **model conceptualisation and data collection** (steps 3–4). Verification already passed — the program matches its design — so the mismatch lives in the design or its inputs, not the code. Fixing code would only re‑verify a wrong model more faithfully.

**Revise:** [[systems-simulation/09-the-simulation-study-1|09 — The Simulation Study 1]].

</details>

### The merge that keeps the loop

→ [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]]

**In the ten-step class version, which single step covers the twelve-step list's experimental design, production runs and more-runs? Does the precision loop survive the merge?**

<details><summary>Solution</summary>

Step 9, **model experimentation**. The loop survives inside it: design the runs, run them, check whether the estimates are precise enough, and run more if not — merging lines on the list merges no work, exactly as [[systems-simulation/10-the-simulation-study-2|lesson 10]] warns.

**Revise:** [[systems-simulation/10-the-simulation-study-2|10 — The Simulation Study 2]].

</details>

## 03. Discrete-event simulation and queues (lessons 11–17)

New solved practice written from [[systems-simulation/11-discrete-event-simulation|lesson 11]]–[[systems-simulation/17-the-mmc-queue|lesson 17]], with fresh numbers.

### A three-customer hand simulation

→ [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]]

**One server, FIFO: arrivals at minutes 2, 5, 9 with service times 6, 2, 3 minutes. Find each departure and delay, and the mean delay.**

<details><summary>Solution</summary>

Customer 1: $2$ to $8$, delay $0$. Customer 2: starts $\max(5, 8) = 8$, leaves $10$, delay $3$. Customer 3: starts $\max(9, 10) = 10$, leaves $13$, delay $1$. Mean delay $= (0 + 3 + 1)/3 = \mathbf{4/3}$ minutes (about $1.33$). Times in system are $6$, $5$, $4$.

**Revise:** [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]].

</details>

### An M/M/1 queue from scratch

→ [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]]

**An M/M/1 queue has λ = 5 per hour and μ = 8 per hour. Find ρ, L, Lq, Wq in minutes, and P0, checking Lq with Little's law.**

<details><summary>Solution</summary>

$\rho = 5/8 = \mathbf{0.625}$; $L = 0.625/0.375 = \mathbf{5/3 \approx 1.67}$ customers; $L_q = 0.625^2/0.375 = \mathbf{25/24 \approx 1.04}$ customers. $W_q = \rho/(\mu - \lambda) = 0.625/3$ hours $= \mathbf{12.5}$ minutes. Check: $L_q = \lambda W_q = 5 \times (12.5/60) \approx 1.04$. ✓ And $P_0 = 1 - \rho = \mathbf{0.375}$.

**Revise:** [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

</details>

## 04. Random numbers and Monte Carlo (lessons 18–24)

New solved practice written from [[systems-simulation/18-random-numbers-1|lesson 18]]–[[systems-simulation/24-monte-carlo-simulation|lesson 24]], with fresh numbers.

### A congruential sequence by hand

→ [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]]

**Generate the first three whole numbers and random numbers with X0 = 11, a = 9, c = 4, m = 100.**

<details><summary>Solution</summary>

$X_1 = (9 \times 11 + 4) \bmod 100 = 103 \bmod 100 = 3$, so $R_1 = 0.03$. $X_2 = (27 + 4) \bmod 100 = 31$, $R_2 = 0.31$. $X_3 = (279 + 4) \bmod 100 = 83$, $R_3 = 0.83$. Each $X$ feeds the next step, never the seed again.

**Revise:** [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]].

</details>

### Kolmogorov–Smirnov on three numbers

→ [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]]

**Three random numbers are 0.3, 0.55, 0.85. Compute D+ and D−, and decide at α = 0.05 given the critical value 0.708 for N = 3.**

<details><summary>Solution</summary>

Sorted already, with $i/N = 1/3, 2/3, 1$: $i/N - R_{(i)}$ gaps are $0.033$, $0.117$, $0.15$, so $D^+ = \mathbf{0.15}$. $R_{(i)} - (i-1)/N$ gaps are $0.3$, $0.217$, $0.183$, so $D^- = \mathbf{0.3}$ and $D = 0.3$. Since $0.3 < 0.708$, **do not reject** uniformity — no evidence against it in three numbers, which is not proof of it.

**Revise:** [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]].

</details>

### A two-dart area estimate

→ [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]]

**Estimate the area under f(x) = x² from 0 to 2 with random numbers 0.2 and 0.8, and compare with the true area 8/3.**

<details><summary>Solution</summary>

$x$ values: $2 \times 0.2 = 0.4$ and $2 \times 0.8 = 1.6$; heights $0.16$ and $2.56$, averaging $1.36$. Estimate $= 2 \times 1.36 = \mathbf{2.72}$, against true $8/3 \approx 2.67$ — close here by luck of the draws; two samples carry wide sampling error either way.

**Revise:** [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]].

</details>

## 05. GPSS/H (lessons 25–26)

New solved practice written from [[systems-simulation/25-gpss-1|lesson 25]]–[[systems-simulation/26-gpss-2|lesson 26]], with fresh numbers.

### Reading operands, writing a wash model

→ [[systems-simulation/25-gpss-1|25 — GPSS/H 1]] and [[systems-simulation/26-gpss-2|26 — GPSS/H 2]]

**Cars arrive as GENERATE 9,3 at a one-bay wash served as ADVANCE 6,1, first come first served. (a) Between what times do cars arrive and wash? (b) Write the GPSS model, stopping after 80 cars have left. (c) What utilisation should a long run expect?**

<details><summary>Solution</summary>

(a) Arrivals uniform $9 \pm 3$: $6$ to $12$ time units; wash uniform $6 \pm 1$: $5$ to $7$. (b)

```text
        SIMULATE
        GENERATE   9,3
        QUEUE      Line
        SEIZE      Bay
        DEPART     Line
        ADVANCE    6,1
        RELEASE    Bay
        TERMINATE  1
        START      80
```

(c) Expected utilisation $=$ mean service $/$ mean inter-arrival $= 6/9 = \mathbf{2/3 \approx 0.67}$.

**Revise:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]].

</details>

## 06. Building a model (lessons 27–28)

New solved practice written from [[systems-simulation/27-model-building-1|lesson 27]]–[[systems-simulation/28-model-building-2|lesson 28]], with fresh numbers.

### Refilling the warehouse

→ [[systems-simulation/28-model-building-2|28 — Model Building 2]]

**Production blocks at the target R = 500. Demands of 120 then 150 arrive with no production meanwhile; production restarts at r = 150 in batches of 5. Trace the stock and count the batches to refill to target.**

<details><summary>Solution</summary>

$500 - 120 = 280$ (still blocked, above $150$); $280 - 150 = \mathbf{130 \le 150}$, so production restarts. Refill to $500$: $(500 - 130)/5 = 370/5 = \mathbf{74}$ batches.

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### Merging Monday with Sunday

→ [[systems-simulation/28-model-building-2|28 — Model Building 2]]

**An analyst merges Monday peak-hour arrival samples with Sunday quiet samples into one dataset "to get more data". Which data-collection rule is broken, and what should happen instead?**

<details><summary>Solution</summary>

The homogeneity rule: combine only data from the same conditions. Monday rush and Sunday quiet belong to different populations, so merging fabricates an average day that never occurs. Instead, test homogeneity (or simply keep the periods separate, as nonstationary modelling in [[systems-simulation/31-input-analysis-3|lesson 31]] requires) and model each regime on its own samples.

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]] and [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

</details>

## 07. Input analysis and data (lessons 29–32)

New solved practice written from [[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/32-collecting-and-preparing-data|lesson 32]], with fresh numbers.

### Stem-and-leaf and a first mean

→ [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]]

**Service times in minutes are 14, 19, 23, 28, 31. Draw the stem-and-leaf diagram (tens as stems) and give the sample mean.**

<details><summary>Solution</summary>

Stem 1: leaves 4 9; stem 2: leaves 3 8; stem 3: leaf 1 — read each row as tens×10+leaf: 14, 19 / 23, 28 / 31. Mean $= (14 + 19 + 23 + 28 + 31)/5 = 115/5 = \mathbf{23}$ minutes. Turned on its side the leaves are histogram bars, and every original value survives.

**Revise:** [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]].

</details>

### Expected arrivals in a peak window

→ [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]]

**A clinic's NHPP rate is 20 arrivals per hour from 12:00 to 14:30. How many arrivals are expected in that window, and what single-rate mistake does this avoid?**

<details><summary>Solution</summary>

Expected $= 20 \times 2.5 = \mathbf{50}$ arrivals at the constant rate held within the period. Averaging that peak into a daily rate would spread the $50$ across quiet hours and erase the lunchtime queues the model exists to predict — the nonstationary GIGO of [[systems-simulation/29-input-analysis-1|lesson 29]] and [[systems-simulation/31-input-analysis-3|lesson 31]].

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

## 08. Verification, validation and output (lessons 33–36)

New solved practice written from [[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/36-output-analysis|lesson 36]], with fresh numbers.

### A confidence interval from sixteen replications

→ [[systems-simulation/36-output-analysis|36 — Output Analysis]]

**16 replications give a mean time in system of 9 minutes with s = 2 minutes; t for 15 degrees of freedom at 95% is 2.131. Find the 95% half-width and interval.**

<details><summary>Solution</summary>

Half-width $= 2.131 \times 2/\sqrt{16} = 2.131 \times 0.5 \approx \mathbf{1.07}$ minutes, so the true mean lies between about $9 - 1.07 = \mathbf{7.93}$ and $9 + 1.07 = \mathbf{10.07}$ minutes with $95\%$ confidence — the honest range to quote instead of the single number $9$.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

### How fast is the calibrated model?

→ [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]]

**A calibrated model's route time is 54 minutes against a real 60 minutes on the same routes. By what percentage is the model fast, and what is the next calibration step?**

<details><summary>Solution</summary>

Error $= (60 - 54)/60 = \mathbf{10\%}$ fast. Next: adjust the responsible inputs (city speeds, loading times), rerun and compare again until inside tolerance — then test on held‑back routes never used for tuning, and document the validated range.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## 09. Arena, languages, animation and continuous systems (lessons 37–48)

New solved practice written from [[systems-simulation/37-arena-1|lesson 37]]–[[systems-simulation/48-continuous-system-simulation-languages|lesson 48]], with fresh numbers.

### A Pollaczek–Khinchine check with fresh numbers

→ [[systems-simulation/39-arena-3|39 — Arena 3]]

**An Arena bank has EXPO(6) arrivals and NORM(3, 1) service, one server. Find the expected utilisation and average queue wait, and the average queue length.**

<details><summary>Solution</summary>

$\rho = 3/6 = \mathbf{0.5}$; $E[S^2] = 1 + 9 = 10$; $\lambda = 1/6$ per minute. $W_q = (1/6 \times 10)/(2 \times 0.5) = 1.667/1 \approx \mathbf{1.67}$ minutes, and $L_q = \lambda W_q \approx \mathbf{0.28}$ customers by Little's law. An Arena report near those values, within its half‑widths, passes the check.

**Revise:** [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

### One reckless Euler step on the RC equation

→ [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]]

**Euler on dy/dt = (10 − y)/2 with h = 2 from y(0) = 0: find y(2), and compare with the exact value 10(1 − e⁻¹) ≈ 6.32 volts.**

<details><summary>Solution</summary>

Slope at $0$ is $5$, so $y(2) = 0 + 2 \times 5 = \mathbf{10}$ volts — the whole step spent at the starting slope overshoots the exact $6.32$ by more than half. At $h = 1$ Euler gave $7.5$ at $t = 2$; halving the step halves the overshoot region, which is why continuous languages expose $h$ as a deliberate choice ([[systems-simulation/48-continuous-system-simulation-languages|lesson 48]]).

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

## Related

- [[systems-simulation/index|Systems simulation map]]
