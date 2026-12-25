---
id: 7875f05a-211c-40ca-9619-d5c89c25a5cb
kind: exam
minutes: 120
choose: 4
---

# SSG 418 Mock Exam 1: The 2023/2024 Paper

This is the 2023/2024 SSG 418 (Systems Simulation I) exam, set out as a timed paper. The five questions are the real ones, rebuilt from a summary, so the exact wording is ours. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any four of the five questions**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes for each question. The app counts your best four questions. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

The government wants to cut traffic congestion in the capital city. It has three ideas: build a bypass, charge a congestion tax, or improve public transport.

### (a) Why not try it on the real roads?
<!-- q: open id="e51b96f8" marks="4" -->

Explain why the government can't simply experiment on the real roads. Give four reasons, each tied to this case. (4 marks)

<details><summary>Solution</summary>

Any four of these **(4 marks, 1 each)**. A reason with no link to the roads earns nothing.

1. **Cost:** a bypass costs billions of naira. You can't build one just to see if it helps.
2. **Time:** building takes years, and drivers need months to change their habits after a new tax or bus route.
3. **Disruption:** road works and trial charges would jam the city for the people already stuck in it.
4. **It can't be undone:** a bypass that fails can't be taken back, and the houses cleared for it are gone.
5. **Risk:** a bad change can cause accidents or block ambulances.
6. **No fair comparison:** the three ideas can't be tried on the same roads on the same day, so weather, holidays and fuel prices would mix up the results.

A simulation tries all three on a computer, on the same traffic, without touching a road.

**Revise:** [[systems-simulation/02-when-to-simulate|When to Simulate]].

</details>

### (b) The steps of the study
<!-- q: open id="67a9ee94" marks="6" -->

Outline the steps of a simulation study for this problem. (6 marks)

<details><summary>Solution</summary>

There are twelve steps in four phases. Half a mark for each step, if it is tied to the traffic problem **(6 marks)**.

**Planning**

1. **Problem formulation:** which roads are jammed, at what hours, and how bad is it?
2. **Objectives and overall plan:** decide which of the three ideas cuts the average trip time most, and set the people, time and money for the study.

**Building**

3. **Model conceptualisation:** draw the road network, with vehicles, junctions and buses. Start simple.
4. **Data collection:** count vehicles, time trips and record the traffic lights.
5. **Model translation:** turn the drawing into a computer program.
6. **Verification:** does the program do what the drawing says? For example, do cars stop at a red light?
7. **Validation:** does the model with today's roads give today's trip times?

**Running**

8. **Experimental design:** four versions (today, bypass, tax, buses), each run for a full day, many times with different random numbers.
9. **Production runs and analysis:** run them and compare the average trip times.
10. **More runs?** If the results still wobble too much to choose, run more.

**Reporting**

11. **Documentation and reporting:** write up the model and the results for the government.
12. **Implementation:** carry out the best idea, and measure the real roads afterwards.

![The twelve steps of a simulation study in four phases, with loops back from verification to translation, from validation to conceptualisation and data collection, and from more runs to the production runs](../../systems-simulation/images/ss-simulation-study.svg)

Follow the arrows that go back. If validation fails, you return to the model and its data, not to the start.

**Revise:** [[systems-simulation/09-the-simulation-study-1|The Simulation Study 1: The Twelve Steps]], [[systems-simulation/10-the-simulation-study-2|The Simulation Study 2]].

</details>

### (c) The data it needs
<!-- q: open id="96bd82e0" marks="5" -->

What data would the model need, and where would you get it? (5 marks)

<details><summary>Solution</summary>

**The data (4 marks, 1 each):**

1. **Arrivals:** how many vehicles enter each main road, **hour by hour**, because the morning rush is nothing like noon.
2. **Service times:** how long a vehicle takes to clear a junction, and how long each red and green light lasts.
3. **Resources:** the number of lanes on each road, the speed limits, and the number of buses and their seats.
4. **Routing:** where trips start and end, and which way drivers go. For the tax and bus ideas, also how many drivers would leave their cars at home, which has to come from a survey.

**Where from (1 mark):** traffic cameras and counters, people timing trips on the road, bus company records, and interviews with traffic officers where nothing is recorded.

Averaging the whole day into one arrival rate is the usual mistake. It hides the rush hour, and the rush hour is the problem being studied.

**Revise:** [[systems-simulation/32-collecting-and-preparing-data|Collecting and Preparing Data]].

</details>

## Question 2

A company plans to replace the old switches in its computer network with faster ones. A **switch** is the box that receives each message, called a **packet**, and passes it on towards the right computer. The new switches are expensive, so the company wants to use simulation to judge the upgrade first.

### (a) What kind of model?
<!-- q: open id="5c47cf9d" marks="5" -->

What kind of model would you build? Describe it, and give the type of each of its main features. (5 marks)

<details><summary>Solution</summary>

A **discrete-event queueing model (1 mark)**. Each switch is a server, and packets waiting to be passed on form its queue **(1 mark)**.

- **Discrete (1 mark):** the number of packets in a switch jumps by one when a packet arrives or leaves.
- **Stochastic (1 mark):** packets arrive at random times and have random lengths, so the arrival gaps and the service times are drawn from distributions.
- **Dynamic (1 mark):** the traffic changes through the day, so the model must run through time.

The two versions, old switches and new switches, use the same model. Only the service time changes.

**Revise:** [[systems-simulation/07-types-and-components-of-simulation-models|Types and Components of Simulation Models]], [[systems-simulation/12-queueing-systems-1|Queueing Systems 1: Configurations and Characteristics]].

</details>

### (b) What to measure
<!-- q: open id="cc8a944f" marks="5" -->

Which outputs would you measure, and how would you use them to judge the upgrade? (5 marks)

<details><summary>Solution</summary>

**Four outputs (4 marks, 1 each):**

1. **Mean delay:** how long a packet waits, on average, before it is passed on. Users feel this one.
2. **Queue length,** average and longest: it shows how much memory a switch needs.
3. **Utilisation:** the fraction of the time each switch is busy. It shows which switch is the bottleneck.
4. **Packets lost:** the fraction thrown away because a switch's queue was full.

**Judging (1 mark):** run both versions on the same packets, compare the averages with their confidence intervals, and set the improvement against the cost. If only one switch is close to 100% busy, replacing that one may be enough.

![A curve of the mean time a packet spends at a switch, in multiples of its service time, against the utilisation of the switch. It is 2 at 50 percent, 5 at 80 percent, 10 at 90 percent and 20 at 95 percent](../../systems-simulation/images/ssg418-m1-delay.svg)

The picture shows why utilisation matters, for a single queue with random arrivals and random service times. At 50% busy, a packet spends 2 service times at the switch. At 90% it spends 10. A faster switch lowers the utilisation, so it can cut the delay by far more than its own speed.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|Measuring a Queue 1: The Performance Measures]], [[systems-simulation/16-littles-law-and-the-mm1-queue|Little's Law and the M/M/1 Queue]], [[systems-simulation/36-output-analysis|Output Analysis]].

</details>

### (c) What makes it hard
<!-- q: open id="81803960" marks="5" -->

Discuss what makes this simulation hard to do well. (5 marks)

<details><summary>Solution</summary>

Any five, each with a reason **(5 marks, 1 each)**:

1. **Size:** a network carries millions of packets, so following every one makes the run very slow. You model the busy part, or a short busy period.
2. **Uneven traffic:** packets come in bursts, and the load at 10 a.m. isn't the load at midnight. One average rate would hide the busy hour.
3. **Data:** the real traffic must be recorded, and that takes time, permission and care with private messages.
4. **The new switches aren't there yet:** the old network can be checked against real measurements, but the upgraded model can't. Its service times come from the maker's data sheet.
5. **Random outputs:** each run gives a different answer, so you need many runs and confidence intervals before you say one is better.
6. **Skill and cost:** building a model people can trust takes training, time and money.

**Revise:** [[systems-simulation/02-when-to-simulate|When to Simulate]], [[systems-simulation/32-collecting-and-preparing-data|Collecting and Preparing Data]], [[systems-simulation/36-output-analysis|Output Analysis]].

</details>

## Question 3

On a robotic assembly line, parts arrive at station A. Robots carry them to station B, where they are assembled, and then to station C, where their quality is checked. Parts that pass leave the line. Parts that fail go back to B for rework.

### (a) Why it is a system
<!-- q: open id="3e6d241f" marks="3" -->

Explain why this assembly line is a system. (3 marks)

<details><summary>Solution</summary>

A **system** is a collection of different elements that together produce results the elements can't produce alone **(1 mark)**.

- **Different elements that work together (1 mark):** parts, robots, the assembly station and the checking station. What one does changes the others: a slow check at C leaves the robots nowhere to put the next part.
- **A result none gives alone (1 mark):** finished, checked products. A robot alone only moves things, and station C alone has nothing to check.

**Revise:** [[systems-simulation/01-what-simulation-is|What Simulation Is]], [[systems-simulation/03-systems-and-their-components|Systems and Their Components]].

</details>

### (b) The flow of parts
<!-- q: sketch id="98533e5e" marks="5" -->

Draw the flow of parts through the line, from arrival to leaving. (5 marks)

<details><summary>Solution</summary>

![Flow of the assembly line: parts arrive at station A, a robot carries them to the queue and assembly at station B, a robot carries them to the queue and quality check at station C, then a decision: a part that passes leaves the line, and a part that fails goes back to B for rework](../../systems-simulation/images/ssg418-m1-line.svg)

One mark for each point in the list **(5 marks)**.

**What to check in your drawing:**

- Parts arrive at A, and an arrow shows them coming in from outside.
- The order is A, then B, then C, with robots on the arrows between them.
- A queue stands in front of B and in front of C.
- After C there is a decision: pass or fail?
- Pass leaves the line, and fail goes back to B, not to A.

**Revise:** [[systems-simulation/11-discrete-event-simulation|Discrete-Event Simulation]], [[systems-simulation/03-systems-and-their-components|Systems and Their Components]].

</details>

### (c) Naming its components
<!-- q: open id="7cc4a86c" marks="7" -->

Name the entities, two attributes, two activities, the resources and the queues of this system. Then give two events. (7 marks)

<details><summary>Solution</summary>

| Component | In this line | Marks |
| --- | --- | --- |
| **Entities** | the parts | 1 |
| **Attributes** (of one part) | its type; the number of times it has been reworked | 1 |
| **Activities** (they last for a time) | assembling a part; checking a part; carrying a part | 1 |
| **Resources** | the robots; station B; station C | 2 |
| **Queues** | parts waiting for a robot, for B, and for C | 1 |
| **Events** (they happen at an instant) | a part arrives; a check ends | 1 |

That makes the total **(7 marks)**.

Don't mix up the last two kinds. Checking a part **lasts** for a time, so it is an activity. The moment the check **ends** is an event.

**Revise:** [[systems-simulation/03-systems-and-their-components|Systems and Their Components]].

</details>

## Question 4

The student population of a university rises when students are admitted and falls when they graduate or drop out. When the campus gets crowded, the university admits fewer students.

### (a) The causal loop diagram
<!-- q: sketch id="4e8cc643" marks="7" -->

Draw a causal loop diagram of the student population, with admissions, students, crowding and graduations. Put a sign on every arrow, and say whether each loop is balancing or reinforcing. (7 marks)

<details><summary>Solution</summary>

![Causal loop diagram: admissions raise the number of students, students raise crowding, and crowding lowers admissions, which is balancing loop B1. Students raise graduations, and graduations lower the number of students, which is balancing loop B2](../../systems-simulation/images/ss-06a-we1-loops.svg)

**The five arrows (5 marks, 1 each with its sign):**

1. admissions → students, **+** (more admitted, more students);
2. students → crowding, **+** (more students, more crowding);
3. crowding → admissions, **−** (more crowding, fewer admitted);
4. students → graduations, **+** (more students, more of them graduate each year);
5. graduations → students, **−** (more graduate, fewer are left).

**The two loops (2 marks, 1 each).** Count the minus signs. An odd number makes a balancing loop.

- **B1**, admissions → students → crowding → admissions: one minus, so it is **balancing**.
- **B2**, students → graduations → students: one minus, so it is **balancing**.

**What to check in your drawing:** all five arrows point from the cause to the effect, every arrow has a sign, and both loops are marked B.

**Revise:** [[systems-simulation/08-system-dynamics-and-causal-loops|System Dynamics: Stocks, Flows and Causal Loops]].

</details>

### (b) The stock-and-flow diagram
<!-- q: sketch id="810ad0ed" marks="5" -->

Turn your causal loop diagram into a stock-and-flow diagram. Include the students who drop out. (5 marks)

<details><summary>Solution</summary>

![Stock-and-flow diagram: a cloud feeds the inflow admissions into the stock Students. Two outflows, graduations and dropouts, leave Students for clouds. Dashed arrows run from Students to crowding, from crowding back to the admissions valve, and from Students to the two outflow valves](../../systems-simulation/images/ssg418-m1-stock.svg)

One mark for each point in the list **(5 marks)**.

**What to check in your drawing:**

- **Students** is the only stock, drawn as a box. You can count it at one instant.
- **Admissions** is an inflow: a pipe with a valve, coming from a cloud.
- **Graduations** and **dropouts** are two outflows, each going to a cloud.
- Crowding is worked out from Students, so it isn't a stock, and it links back to the admissions valve.
- Students links to both outflow valves, because a bigger population loses more students a year.

**Revise:** [[systems-simulation/08-system-dynamics-and-causal-loops|System Dynamics: Stocks, Flows and Causal Loops]].

</details>

### (c) The equation
<!-- q: open id="60f698e0" marks="3" -->

Write the equation of the model. Say how you would work out the graduations each year. (3 marks)

<details><summary>Solution</summary>

A stock changes only through its flows. $S$ is the number of students.

**The flow balance (2 marks):**

$$\begin{aligned}
\frac{dS}{dt} &= \text{inflow} - \text{outflow} &&\text{put in the three flows} \\
\frac{dS}{dt} &= \textbf{admissions} - \textbf{graduations} - \textbf{dropouts}
\end{aligned}$$

**Graduations (1 mark):** divide the students by the average number of years they stay. If the average stay is $T$ years, graduations $= \dfrac{S}{T}$ a year. For example, with 20,000 students who stay 5 years, 4,000 graduate each year.

**Revise:** [[systems-simulation/08-system-dynamics-and-causal-loops|System Dynamics: Stocks, Flows and Causal Loops]].

</details>

## Question 5

Castings, which are shaped pieces of metal, arrive at a drill every $10 \pm 2.5$ minutes. Drilling one takes $13.5 \pm 3.0$ minutes. Both times are uniform, and the first to arrive is drilled first. The model is run until 100 castings have been drilled. GPSS/H then gives this report:

| Item | Value |
| --- | --- |
| Time at the end of the run | 1362.205 minutes |
| Drill: utilisation | 0.991 |
| Drill: average time per casting | 13.501 minutes |
| Castings that arrived | 135 |
| Castings still waiting at the end | 35 |
| Longest queue | 35 |
| Average wait | 166.9 minutes |

### (a) The GPSS/H model
<!-- q: open id="be1f1b02" marks="6" -->

Write the GPSS/H model. (6 marks)

<details><summary>Solution</summary>

```text
        SIMULATE
        GENERATE   10,2.5       ; castings arrive
        QUEUE      DRILLQUE     ; join the queue
        SEIZE      DRILL        ; take the drill, or wait for it
        DEPART     DRILLQUE     ; leave the queue
        ADVANCE    13.5,3.0     ; drilling
        RELEASE    DRILL        ; give up the drill
        TERMINATE  1            ; one casting done
        START      100          ; stop after 100
        END
```

![Block diagram of the drill model: GENERATE 10,2.5, QUEUE DRILLQUE, SEIZE DRILL, DEPART DRILLQUE, ADVANCE 13.5,3.0, RELEASE DRILL, TERMINATE 1, with the waiting counted from QUEUE to DEPART and the drilling from SEIZE to RELEASE](../../systems-simulation/images/ssg418-m1-blocks.svg)

- GENERATE and ADVANCE, with the right numbers **(2 marks)**.
- QUEUE and DEPART, one on each side of SEIZE **(2 marks)**.
- SEIZE and RELEASE **(1 mark)**.
- `TERMINATE 1` with `START 100` **(1 mark)**.

**Revise:** [[systems-simulation/25-gpss-1|GPSS/H 1: Transactions, Resources and Blocks]], [[systems-simulation/26-gpss-2|GPSS/H 2: Two Complete Models]].

</details>

### (b) Reading the report
<!-- q: open id="318a3c17" marks="5" -->

Discuss the report. What does it tell you about the drill? Back up your answer with a calculation. (5 marks)

<details><summary>Solution</summary>

**The drill is overloaded (1 mark).** It was busy 99.1% of the time, and 35 castings were still waiting when the run ended.

**The calculation (2 marks).** Compare the work that arrives with the time there is to do it:

$$\begin{aligned}
\rho &= \frac{\text{mean drilling time}}{\text{mean time between arrivals}} &&\text{put the values in} \\
\rho &= \frac{13.5}{10} &&\text{divide} \\
\rho &= \mathbf{1.35}
\end{aligned}$$

$\rho$ is above 1. In every 10 minutes, 13.5 minutes of work arrives, so the drill can never catch up.

**So the queue keeps growing (1 mark).** 135 castings came and only 100 were drilled. The longest queue, 35, is the queue at the very end.

**The average wait means little (1 mark).** 166.9 minutes is the average for this run only. Run the model for longer and it gets bigger, because every new casting waits longer than the last.

![The queue at the drill against time for the reported run. It climbs almost in a straight line from 0 to 35 castings at 1362 minutes](../../systems-simulation/images/ssg418-m1-queue.svg)

The report gives a utilisation of 0.991, not 1.35, because a drill can't be busy more than all the time.

**Revise:** [[systems-simulation/16-littles-law-and-the-mm1-queue|Little's Law and the M/M/1 Queue]], [[systems-simulation/26-gpss-2|GPSS/H 2: Two Complete Models]].

</details>

### (c) The fix
<!-- q: open id="0cf1896a" marks="4" -->

Recommend a fix, show that it works, and say what you would change in the model. (4 marks)

<details><summary>Solution</summary>

**Add a second drill (1 mark).** The work is then shared between two:

$$\begin{aligned}
\rho &= \frac{\text{mean drilling time}}{\text{number of drills} \times \text{mean time between arrivals}} &&\text{put the values in} \\
\rho &= \frac{13.5}{2 \times 10} &&\text{divide} \\
\rho &= \mathbf{0.675}
\end{aligned}$$

**It works (2 marks for the calculation),** because $\rho$ is now below 1: each drill is busy about 68% of the time, and the queue stops growing.

**In the model (1 mark),** two identical drills are a **storage** of capacity 2. Replace `SEIZE DRILL` with `ENTER DRILLS` and `RELEASE DRILL` with `LEAVE DRILLS`.

One faster drill is also a good answer. It must take less than 10 minutes a casting on average: at 8 minutes, $\rho = 8/10 = 0.8$.

**Revise:** [[systems-simulation/17-the-mmc-queue|The M/M/c Queue]], [[systems-simulation/25-gpss-1|GPSS/H 1: Transactions, Resources and Blocks]].

</details>

## About this mock exam

These are the five questions of the 2023/2024 paper. Only a summary of them survives, so four things are ours: the wording, the way each question is split into parts, the marks, and the "any four of five in 2 hours" rule, which follows the SSG 517 paper. In Question 5 the paper's own report gave a utilisation of 0.991 and a queue still growing at the end. The other figures in the table come from our own simulation of the same drill in Python, not from GPSS/H. Every number is checked in `scripts/diagrams/ssg418_mocks.py`, which also draws the new pictures.
