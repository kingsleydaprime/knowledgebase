---
id: b500accc-d08e-42b9-aa94-3c7143ba0ff6
kind: exam
minutes: 120
choose: 4
---

# SSG 517 Mock Exam 1: The 2025/26 Paper

This is the real 2025/2026 first-semester SSG 517 (Systems Simulation II) exam, set out as a timed paper. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, which is 30 minutes a question. Every question is a case, so tie each point to the case: a definition with no example from it loses marks. Draw neat diagrams where they help. The app counts your best four questions. Worked answers open after you submit; mark your long answers against them honestly.

## Question 1

### (a) Inputs and performance measures
<!-- q: open id="fbdc8b02" marks="5" -->

A medium-scale manufacturing firm produces consumer goods in batches using semi-automated machines. Finished products are stored in a warehouse and dispatched based on stochastic customer demand. The system is affected by machine breakdowns, variable processing times, and seasonal demand fluctuations.

Identify and classify: (i) four key input variables (deterministic or stochastic); (ii) three relevant performance measures for evaluating system efficiency. (5 marks)

<details><summary>Solution</summary>

**A deterministic input is a fixed number. A stochastic input is random, so it needs a probability distribution.**

**(i) Four input variables, each with its kind (3 marks).** Any four:

| Input | Kind | Why |
| --- | --- | --- |
| Batch size | deterministic | the firm sets it |
| Warehouse capacity | deterministic | the building does not change |
| Processing time | stochastic | it varies from batch to batch |
| Time between breakdowns, and repair time | stochastic | nobody knows when a machine will fail |
| Order size, and time between orders | stochastic | customers decide, and the average changes with the season |

**(ii) Three performance measures (2 marks):**

- **Customer service level:** the percentage of customers whose whole order is met. It shows whether the firm holds enough stock.
- **Machine utilisation:** the share of the time a machine is working. It shows whether there are too many machines or too few.
- **Average inventory level:** how much stock sits in the warehouse. It shows what storage costs.

Don't list a performance measure as an input. Service level is what the model must find out, not what you feed it.

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (b) Production, inventory and demand
<!-- q: open id="fd761cce" marks="5" -->

A manufacturing firm makes goods in batches, stores them in a warehouse and dispatches them to meet random customer demand. Machines break down, processing times vary and demand is seasonal.

Analyse the relationships among production rate, inventory level, and customer demand. Explain how variability in one affects the others and overall system performance. (5 marks)

<details><summary>Solution</summary>

**The relationship (2 marks).** Think of a water tank. Production is the tap, demand is the drain, and inventory is the water level.

$$\text{stock at the end} = \text{stock at the start} + \text{produced} - \text{dispatched}$$

- Production faster than demand: stock rises until the warehouse is full. Production is then **blocked** and the machines stand idle.
- Demand faster than production: stock falls to zero and orders are lost.

**What variability does (2 marks).**

- **Production varies:** a breakdown stops the tap while the drain stays open. Stock falls and the service level drops.
- **Demand varies:** a big order or a busy season empties the warehouse. A quiet season fills it, and the machines are blocked.

**The effect on the whole system (1 mark).** The trouble comes from bad timing. A breakdown on the same day as a big order empties the warehouse even when *average* production is higher than *average* demand. Averages hide this, which is why the firm needs a simulation. Holding more stock protects against it, but storage costs money.

![Warehouse stock traced through three customer demands of 80, 200 and 100 units from a full 500: stock falls 500 to 420 to 220 to 120, crossing the restart level 150 at the third demand, then production refills 76 batches of 5 back to the target 500](../../systems-simulation/images/ss-26-stock-trace.svg)

**Revise:** [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (c) A conceptual model of the plant
<!-- q: open id="4206f768" marks="5" -->

A manufacturing firm makes goods in batches on semi-automated machines that sometimes break down. Finished products go into a warehouse and are dispatched to meet random, seasonal customer demand.

Develop a conceptual model of the system using a structured flow diagram or well-labelled process description. Clearly indicate system boundaries, feedback loops, and decision points. (5 marks)

<details><summary>Solution</summary>

**A conceptual model is a description of what the model will contain, what it leaves out and how its parts connect, made before any program is written.**

**The flow diagram (2 marks):**

![Conceptual model of the plant: inside the system boundary a batch is processed, a decision asks if the machine has broken down, good batches enter the warehouse, and a second decision asks if the stock covers an order; raw materials and customers are outside; a dashed feedback arrow goes from the warehouse stock level back to production](../../systems-simulation/images/ssg517-plant-model.svg)

**System boundary (1 mark).** Inside: the machines, the repair crew and the warehouse. Outside: the suppliers and the customers. Raw materials and orders cross the boundary, but we don't model where they come from.

**Decision points (1 mark).**

- Has the machine broken down? If yes, repair it before going on.
- Is the warehouse full? If yes, stop production.
- Does the stock cover the order? If yes, dispatch it. If no, part or all of the order is lost.

**Feedback loop (1 mark).** The stock level controls production. High stock stops the machines and low stock starts them again, so the output of the line comes back to control the line.

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]], [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

## Question 2

### (a) Verification, validation and calibration
<!-- q: open id="24d9073e" marks="5" -->

A logistics company has developed a simulation model to evaluate delivery performance across multiple distribution centres. However, stakeholders question the reliability of the model outputs.

Clearly distinguish between verification, validation, and calibration within the context of this logistics simulation. (5 marks)

<details><summary>Solution</summary>

**Verification (2 marks): checking that the program does what the design says. "Did we build the model right?"** The design says a van loads at the centre, visits its customers and comes back. Follow one van through the program, step by step. If it leaves before it is loaded, the program has a bug.

**Validation (2 marks): checking that the model behaves like the real system. "Did we build the right model?"** Feed the model last month's orders and compare its delivery times with last month's delivery records.

**Calibration (1 mark): adjusting the model and comparing again, over and over, until it is close enough to the real system.** If the model's vans are too fast in the city, lower the city speed, run it again and compare again.

| | Compares | If it fails |
| --- | --- | --- |
| **Verification** | the program with the design | fix the program |
| **Validation** | the model with the real deliveries | fix the assumptions or the data |
| **Calibration** | the model with the real deliveries, again and again | adjust a parameter and repeat |

![A chain from the real system to the conceptual model to the computerised model; verification checks the step from the conceptual model to the computerised model, and validation checks the computerised model against the real system](../../systems-simulation/images/ss-vv-chain.svg)

**Revise:** [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

</details>

### (b) Face validity
<!-- q: open id="99412d17" marks="5" -->

A logistics company has a simulation model of deliveries across several distribution centres, but stakeholders question the reliability of its outputs.

Explain the concept of face validity and assess its importance in gaining stakeholder confidence in this case. (5 marks)

<details><summary>Solution</summary>

**Face validity means that people who know the real system look at the model and agree that it seems reasonable (2 marks).** Here those people are the dispatchers, the depot managers and the drivers. Show them the flow diagram, the animation and some results, and ask: "Is this how your day goes?"

**Why it helps to win confidence (2 marks):**

- It is quick and cheap, and it catches obvious mistakes early. A driver will notice at once that the model has no traffic in the morning.
- The stakeholders see that their knowledge went into the model, so they trust it more.

**Its limit (1 mark).** It is only opinion. A model can look right and still give wrong numbers. So face validity comes first, and tests against real delivery records must follow.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

### (c) Calibrating the logistics model
<!-- q: open id="d4e9edd8" marks="5" -->

A logistics company has a simulation model of deliveries across several distribution centres, but stakeholders question the reliability of its outputs.

Describe the iterative calibration process and explain how it can be applied to improve the accuracy and credibility of the logistics simulation model. (5 marks)

<details><summary>Solution</summary>

**The loop, applied to deliveries (3 marks):**

1. Run the model and **compare** its delivery times with the real records.
2. **Find** where they differ.
3. **Adjust** one thing: a speed, a loading time, a distance or a van's capacity.
4. **Run and compare again.** Stop when the gap is inside the tolerance agreed with the stakeholders.

![A loop: run the model, compare its output with the real system, and if the gap is within tolerance stop; otherwise find the discrepancy, adjust an assumption or parameter, and run again](../../systems-simulation/images/ss-calibration-loop.svg)

**An example (1 mark).** A real city route takes 60 minutes, the model says 51, and the agreed tolerance is 5%.

$$\begin{aligned}
\text{gap} &= \frac{\text{real} - \text{model}}{\text{real}} \times 100 &&\text{put the values in} \\
\text{gap} &= \frac{60 - 51}{60} \times 100 &&\text{subtract} \\
\text{gap} &= \frac{9}{60} \times 100 &&\text{divide, then multiply by 100} \\
\text{gap} &= 15\%
\end{aligned}$$

15% is too much. Lower the city speed and run again. If the model now says 57 minutes, the gap is 5% and we can stop.

**How this builds credibility (1 mark).** Keep some records aside and never tune the model on them. If it also matches those, the stakeholders can see it has learned the system and has not just copied the data. Write down every change, and the range in which the model can be trusted.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 3

### (a) Input analysis
<!-- q: open id="ac0291cf" marks="5" -->

A transport planning agency is developing a simulation model for urban traffic flow. Data collected includes vehicle arrival times, travel speeds, and trip durations, all exhibiting variability.

Explain the concept of input analysis and justify its importance in ensuring realistic simulation outcomes for this system. (5 marks)

<details><summary>Solution</summary>

**Input analysis is choosing the right probability distribution for each random input of a model (1 mark).**

**Its four steps (2 marks):**

1. **Collect** the data: time the vehicles at the junctions.
2. **Choose** a distribution, using a histogram and what you know about the traffic.
3. **Estimate** its parameters, such as the mean number of vehicles a minute.
4. **Test** the fit, with a chi-square or Kolmogorov-Smirnov test.

**Why it matters here (2 marks).** Wrong inputs give wrong outputs, however good the model is: garbage in, garbage out.

- If every car arrives exactly 6 seconds after the last one, cars never bunch together. The model shows almost no queue, while the real junction is jammed.
- If one average rate is used for the whole day, the rush hour disappears, and that is the very thing the agency wants to fix.

**Revise:** [[systems-simulation/29-input-analysis-1|29 — Input Analysis 1]].

</details>

### (b) Discrete and continuous distributions
<!-- q: open id="8b690ea4" marks="5" -->

A transport planning agency is modelling urban traffic flow. Its data includes vehicle arrival times, travel speeds and trip durations, all of which vary.

Distinguish between discrete and continuous probability distributions, providing two relevant examples of each from the traffic system. (5 marks)

<details><summary>Solution</summary>

**A discrete distribution is for values you count. They are separate: 0, 1, 2, 3. A continuous distribution is for values you measure. They can be anything in a range, such as 4.37 minutes (1 mark).**

**Two discrete examples (2 marks):**

- **Vehicles arriving in one minute:** a count of independent arrivals, so **Poisson**.
- **Passengers in a vehicle:** a small count with a fixed maximum, so **binomial** or **empirical** (taken straight from the data).

**Two continuous examples (2 marks):**

- **Time between two vehicles:** if the counts are Poisson, the gaps are **exponential**.
- **Trip duration:** always positive, with a few very long trips, so **lognormal** or **gamma**.

Travel speed is continuous too, and is often close to **normal**.

![Choosing a distribution by the kind of data first: a count of arrivals points to Poisson, a time between arrivals to exponential, and an expert minimum, most likely value and maximum to triangular](../../systems-simulation/images/ss-28-choose-flow.svg)

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

</details>

### (c) Three factors in the choice
<!-- q: open id="21f9f96e" marks="5" -->

A transport planning agency is modelling urban traffic flow, using data on vehicle arrival times, travel speeds and trip durations.

Discuss three key factors that influence the choice of an appropriate probability distribution for modelling input data in this case. (5 marks)

<details><summary>Solution</summary>

1. **The kind of data (2 marks).** Is it counted or measured? Vehicles a minute is a count, so choose from the discrete family, such as Poisson. Trip duration is measured, so choose from the continuous family. A duration also can't be negative, so a lognormal is safer than a normal.
2. **The process that makes the data (2 marks).** Vehicles that arrive independently of one another point to Poisson counts and exponential gaps. Near a traffic light that is no longer true, because vehicles are let through in groups.
3. **How much data there is (1 mark).** With plenty, draw a histogram, fit a curve and test it. With very little, ask an expert for the smallest, most likely and largest values and use a triangular distribution.

You can also use this as a factor: does the data change with the time of day? If it does, each period needs its own rate.

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

</details>

## Question 4

### (a) Too little data, and data that changes with time
<!-- q: open id="79bd3adf" marks="5" -->

A healthcare system simulation is being developed to model patient flow in a busy urban hospital. However, the available data is incomplete, time-dependent, and exhibits interdependencies among variables.

Discuss the challenges posed by: (i) lack of sufficient data; (ii) nonstationary (time-varying) data and their implications on model accuracy. (5 marks)

<details><summary>Solution</summary>

**(i) Lack of sufficient data (2 marks).** With few records you can't see the true shape of the data, and a goodness-of-fit test is too weak to reject a bad choice. The peak may be missing altogether. So the distribution is partly a guess, and the results carry that guess. **What to do:** ask doctors and nurses for the smallest, most likely and largest times, use a triangular distribution, then change the guess a little to see how much the answer moves (sensitivity analysis).

**(ii) Nonstationary data (3 marks).** **Nonstationary data is data whose behaviour changes with time.** Patients may arrive at 10 an hour early in the morning and 25 an hour at midday.

- One average rate hides the peak.
- The model then shows short queues at the very hour the hospital is most crowded, so the hospital employs too few staff.
- The model also fails validation, because it can't match the real peak records.

**What to do:** split the day into periods and give each one its own rate. This is a nonhomogeneous Poisson process (NHPP).

![A nonhomogeneous Poisson arrival rate by hour of day: 10 per hour from 8 to 9, 15 per hour from 9 to 12, a peak of 25 per hour from 12 to 13, and 12 per hour from 13 to 17](../../systems-simulation/images/ss-29-nhpp.svg)

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

### (b) Correlated data
<!-- q: open id="ca89e140" marks="5" -->

A simulation is being developed to model patient flow in a busy urban hospital, where some of the variables depend on one another.

Explain how multivariate or correlated data (e.g., patient arrival rates and service times) can influence simulation outputs and decision-making. (5 marks)

<details><summary>Solution</summary>

**Correlated data is data where two or more variables move together (1 mark).** In a hospital, when many patients arrive, the doctors get tired and share equipment, so each patient also takes longer.

**The effect on the outputs (2 marks).** The two problems pile up: more patients, *and* longer service for each one. Suppose that in a busy period arrivals double and service takes one and a half times as long. If the utilisation was 0.3:

$$\begin{aligned}
\rho &= \text{arrival rate} \times \text{mean service time} &&\text{multiply the first by 2 and the second by 1.5} \\
\rho_{busy} &= 0.3 \times 2 \times 1.5 &&\text{multiply} \\
\rho_{busy} &= 0.9
\end{aligned}$$

A model that treats the two as independent misses this pile-up. It shows too little variation, and queues that are too short.

![The correlation pile-up in one busy period: modelled independently the utilisation stays at 0.3, but arrivals doubling and service times lengthening by half together multiply utilisation by 3 to 0.9, where queues explode](../../systems-simulation/images/ss-29-pileup.svg)

**The effect on decisions (2 marks).** The managers believe the hospital can cope, so they provide too few doctors and beds. The plan then fails at the busiest hours, when patients are most at risk.

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

### (c) Techniques for correlated and mixture data
<!-- q: open id="44b1c5c7" marks="5" -->

A simulation is being developed to model patient flow in a busy urban hospital, where the data is incomplete, changes with time and has variables that depend on one another.

Recommend appropriate modelling techniques for handling: (i) correlated data; (ii) mixture distributions, with brief justification. (5 marks)

<details><summary>Solution</summary>

**(i) Correlated data (3 marks):**

- **A multivariate normal distribution** for variables that move together, such as a patient's age and length of stay. *Why:* it draws them as a pair, so the link between them is kept.
- **A time-series model**, such as an autoregressive one, when each value depends on the one before it, such as daily admissions. *Why:* it copies how one day carries over into the next.
- **Bootstrapping whole records:** pick a real patient at random and use all of that patient's values together. *Why:* the link stays in the data, and no formula is needed. It needs plenty of records.

**(ii) Mixture distributions (2 marks).** **A mixture distribution is made of two or more groups, so its histogram has more than one hump.** Hospital treatment mixes quick check-ups with long operations.

- **Model it piece by piece:** with probability 0.7 draw from the check-up distribution, otherwise from the operation one. *Why:* one normal curve would invent many medium-length treatments that never happen.
- **Or sample the real data directly** (an empirical distribution). *Why:* it keeps both humps without having to name a curve.

![A mixture distribution with two humps: with probability 0.7 a quick treatment near 10 minutes, and with probability 0.3 a long procedure near 60 minutes, giving an overall mean of 25 minutes that no single normal curve describes](../../systems-simulation/images/ss-29-mixture.svg)

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

## Question 5

### (a) Four terms for the microgrid
<!-- q: open id="1d3578e0" marks="5" -->

A smart microgrid system is to be simulated to evaluate energy distribution efficiency under varying demand and renewable energy supply conditions.

Define the following within the context of the microgrid simulation: (i) input parameters; (ii) performance measures; (iii) system variables; (iv) simulation assumptions. (5 marks)

<details><summary>Solution</summary>

A microgrid is a small power network, such as a campus with solar panels, a battery and a link to the main grid.

- **Input parameters are the values you feed into the model (1 mark).** The battery's capacity, and the solar power and demand in each hour.
- **Performance measures are the results you judge the system by (1 mark).** The energy demanded but not supplied, the energy lost, and the running cost.
- **System variables describe the state of the system at any moment, and they change during the run (1 mark).** The charge in the battery now, and whether the main grid is connected.
- **Simulation assumptions are the simplifications you state before you start (1 mark).** The battery loses 10% of the energy put into it, and the cables never fail.

**How they connect (1 mark).** The inputs and assumptions go in, the system variables change as the clock runs, and the performance measures come out. Battery *capacity* is an input because it stays fixed. Battery *charge* is a system variable because it moves.

**Revise:** [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]], [[systems-simulation/28-model-building-2|28 — Model Building 2]].

</details>

### (b) Five steps in developing the model
<!-- q: open id="596d72db" marks="5" -->

A smart microgrid system is to be simulated to evaluate energy distribution efficiency under varying demand and renewable energy supply conditions.

Outline and explain five key steps involved in developing the simulation model for this system. (5 marks)

<details><summary>Solution</summary>

One mark for each step explained for the microgrid:

1. **Define the problem (1 mark).** State the question, such as "how big a battery keeps the lights on?" Set the boundary: solar panels, battery, loads and the link to the main grid.
2. **Collect and prepare the data (1 mark).** Get hourly demand and sunshine for a year, clean them and fit distributions, with separate ones for day and night.
3. **Build the model (1 mark).** Draw the flow of energy first, then program it: use solar first, then the battery, then the main grid.
4. **Verify and validate (1 mark).** Follow one day through the program to check it obeys the design. Then compare its results with real meter readings.
5. **Experiment and report (1 mark).** Try different battery sizes, run each one many times, compare the energy not supplied, and recommend one.

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]].

</details>

### (c) Two ways to draw the model
<!-- q: open id="c8b30f5a" marks="5" -->

A smart microgrid system is to be simulated to evaluate energy distribution efficiency under varying demand and renewable energy supply conditions.

Discuss two appropriate representation techniques (e.g., flow diagrams, entity-relationship models, or state charts) and justify when each should be used in this case. (5 marks)

<details><summary>Solution</summary>

**1. Flow diagram (2 marks).** It shows steps and decisions in order. **Use it for the control logic:** when the solar panels can't meet the demand, does the power come from the battery or from the main grid?

![Flow diagram of the microgrid for one hour: if solar covers the demand, supply the load and charge the battery with what is left; if not, use the battery if it has enough charge, otherwise buy from the main grid](../../systems-simulation/images/ssg517-microgrid-flow.svg)

**2. State chart (2 marks).** It shows the modes one thing can be in and what moves it from one to another. **Use it for equipment that changes mode,** such as the battery: charging, discharging or idle.

![State chart of the battery with three states, idle, charging and discharging: solar surplus starts charging, a shortage starts discharging, a full battery goes from charging to idle and an empty one from discharging to idle](../../systems-simulation/images/ssg517-battery-states.svg)

**When to use which (1 mark).** A flow diagram answers "what happens next?" A state chart answers "what mode is it in, and what changes that?" The microgrid needs both. An entity-relationship model is a better choice when the job is to organise the data, such as which meter belongs to which building.

**Revise:** [[systems-simulation/27-model-building-1|27 — Model Building 1]].

</details>

## Question 6

### (a) Building the bank in Arena
<!-- q: open id="6558dd5b" marks="5" -->

A bank branch operates a single-server queue for customer service. Customer interarrival times follow an exponential distribution (mean = 5 minutes), while service times follow a normal distribution (mean = 4 minutes, standard deviation = 1 minute). The queue discipline is First-Come, First-Served (FCFS).

Describe how you would implement this system in Arena, including: (i) modules required (e.g., Create, Process, Dispose); (ii) logical flow of entities through the system; (iii) specification of arrival and service time distributions. (5 marks)

<details><summary>Solution</summary>

**(i) Modules (2 marks):**

- **Create** brings the customers in.
- **Process** is the teller serving them.
- **Dispose** takes the finished customers out.

**(ii) Flow (1 mark).** The entity is a customer. The customer arrives, waits if the teller is busy, takes the teller, is served, lets the teller go and leaves.

![The bank flowchart: CREATE with exponential arrivals of mean 5 minutes feeds PROCESS where the teller seizes, delays NORM(4,1) and releases, then DISPOSE removes the customer](../../systems-simulation/images/ss-m1-arena-flow.svg)

**(iii) Distributions (2 marks):**

- In Create, set the time between arrivals to **Random (Expo)**, value 5, units minutes.
- In Process, set the action to **Seize Delay Release**, the delay type to **Expression**, `NORM(4, 1)`, units minutes.

**Revise:** [[systems-simulation/37-arena-1|37 — Arena 1]], [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

### (b) Resources, run and statistics
<!-- q: open id="1f02b8e4" marks="5" -->

A bank branch has one teller and serves customers first come, first served. Interarrival times are exponential (mean 5 minutes) and service times are normal (mean 4 minutes, standard deviation 1 minute). The system is modelled in Arena.

Explain how you would: (i) define resources and queues; (ii) set appropriate run parameters (replication length and number of replications); (iii) configure the collection of output statistics. (5 marks)

<details><summary>Solution</summary>

**(i) Resource and queue (2 marks).** Add a resource called Teller inside the Process module, quantity 1, and set its capacity to 1 in the Resource data module. Arena makes the queue by itself. In the Queue data module, check that its type is **First In First Out**, which is Arena's name for first come, first served.

**(ii) Run parameters (2 marks).** Open **Run > Setup > Replication Parameters**.

- **Replication length:** one working day, such as 8 hours. The bank opens empty and closes, so no warm-up period is needed.
- **Number of replications:** 10 to 30. One run is only one random day. Many runs give an average you can trust, and an interval around it.
- **Base time units:** minutes, to match the data.

**(iii) Statistics (1 mark).** In **Run > Setup > Project Parameters**, tick entities, queues, resources and processes. Arena then reports waiting time, queue length and utilisation by itself. Add a **Record** module, or a line in the Statistic data module, for anything extra.

![Arena run parameters for the closing bank: replication length set to the real opening hours because the bank closes, making it a terminating simulation; number of replications 10 to 30 independent runs forming a random sample; base time units minutes so reports come out in minutes](../../systems-simulation/images/ss-37-run-panel.svg)

**Revise:** [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

### (c) Three performance measures
<!-- q: open id="e0aed01d" marks="5" -->

A bank branch has one teller and serves customers first come, first served. Interarrival times are exponential (mean 5 minutes) and service times are normal (mean 4 minutes, standard deviation 1 minute). The system is modelled in Arena.

Identify three key performance measures obtainable from Arena (e.g., average waiting time, resource utilisation, queue length) and explain their relevance for operational decision-making in the bank. (5 marks)

<details><summary>Solution</summary>

- **Average waiting time (2 marks):** how long a customer stands in the queue. It measures the quality of the service. If it is above the bank's target, add a teller or make the service faster.
- **Resource utilisation (2 marks):** the share of the day the teller is busy. Near 1, the teller is overloaded and queues grow quickly. Very low, the bank is paying for idle time.
- **Average queue length (1 mark):** how many people are waiting. It decides how much space and how many chairs to provide, and whether customers will give up and leave.

Read them together. Adding a teller cuts the waiting time, but it also cuts the utilisation, so the manager has to balance good service against cost.

**What the report should show for this bank.** This is a check, and earns no extra marks. First the utilisation:

$$\begin{aligned}
\rho &= \frac{\text{mean service time}}{\text{mean interarrival time}} &&\text{put the values in} \\
\rho &= \frac{4}{5} &&\text{divide} \\
\rho &= 0.8
\end{aligned}$$

Next, $E[S^2]$, the average of the service time squared, with mean $m = 4$ and standard deviation $\sigma = 1$:

$$\begin{aligned}
E[S^2] &= \sigma^2 + m^2 &&\text{put the values in} \\
E[S^2] &= 1^2 + 4^2 &&\text{square both} \\
E[S^2] &= 1 + 16 &&\text{add} \\
E[S^2] &= 17
\end{aligned}$$

Then the average wait, from the Pollaczek-Khinchine formula. One customer every 5 minutes gives $\lambda = \tfrac15 = 0.2$ a minute:

$$\begin{aligned}
W_q &= \frac{\lambda E[S^2]}{2(1 - \rho)} &&\text{put the values in} \\
W_q &= \frac{0.2 \times 17}{2(1 - 0.8)} &&\text{multiply the top, and work out the bracket} \\
W_q &= \frac{3.4}{2 \times 0.2} &&\text{multiply the bottom} \\
W_q &= \frac{3.4}{0.4} &&\text{divide} \\
W_q &= 8.5 \text{ minutes}
\end{aligned}$$

That is the wait in the long run. A day that starts with an empty bank should come out a little below it.

**Revise:** [[systems-simulation/39-arena-3|39 — Arena 3]].

</details>

## About this mock exam

These are the questions, wording and marks of the 2025/2026 SSG 517 paper. The case at the top of each question is repeated in short form in its later parts, so that each part can be read on its own. Any numbers in the worked answers that are not in the questions are examples. `scripts/diagrams/ssg517_mocks.py` works them out again and draws the new pictures.
