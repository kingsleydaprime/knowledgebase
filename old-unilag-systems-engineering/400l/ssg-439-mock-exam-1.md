---
id: 272627e1-0d73-5d96-9615-a60426129bd4
kind: exam
minutes: 120
choose: 4
---

# SSG 439 Mock Exam 1: The 2025/2026 Paper

This is the real 2025/2026 SSG 439 (Production Planning and Inventory Control) exam, set out as a timed paper. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Question 1 carries 25 marks and the others 15 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 40 minutes for Question 1 and 25 minutes for each of the others. The app counts your best four questions, so make sure Question 1 is one of them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Why factories forecast
<!-- q: open id="9c3c64ae" marks="5" -->

Highlight at least five importance of forecasting in manufacturing. (5 marks)

<details><summary>Solution</summary>

A forecast is an estimate of future demand. Any five of these, each with the plan it feeds **(5 marks, 1 each)**:

1. **Production planning and scheduling:** it tells the factory what to make, how many and when.
2. **Inventory and materials planning:** raw materials are bought in time, and not in excess.
3. **Capacity and workforce planning:** it shows whether the machines and workers will be enough.
4. **Budgets and investment:** managers use long-term forecasts to decide on new machines or a new plant.
5. **Less uncertainty:** fewer stock-outs, when goods finish, and less overstock, when goods pile up.
6. **Marketing and pricing:** it shows when a promotion or a price change is needed.

**Revise:** [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

</details>

### (b) Five types of forecasting method
<!-- q: open id="fed09634" marks="5" -->

Categorize five types of forecasting methods and their respective usefulness in manufacturing industry. (5 marks)

<details><summary>Solution</summary>

One mark for each method placed in its category with its use **(5 marks)**:

| Category | Method | Useful for |
| --- | --- | --- |
| Qualitative (people's judgement) | **Delphi method:** experts answer in rounds until they agree | new products and long-range forecasts |
| Qualitative | **Sales-force opinion:** the sellers' own estimates are added up | short-term forecasts, because sellers are closest to the customers |
| Time series (past demand only) | **Moving average:** the mean of the last few periods | steady demand with no trend |
| Time series | **Exponential smoothing:** the old forecast, corrected by part of the last error | short-term forecasts of many items, because it needs little data |
| Causal (demand depends on something else) | **Regression:** a line that links sales to an economic index | demand driven by something you can measure |

Market surveys (qualitative) and trend projection (time series) also earn marks.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (c) Forecasting new technologies
<!-- q: open id="95e13b52" marks="4" -->

Forecasting is crucial in emerging technologies, yet it often presents significant challenges. Propose four major challenges associated with forecasting in emerging technologies. (4 marks)

<details><summary>Solution</summary>

Any four, each explained **(4 marks, 1 each)**:

1. **Little or no past data.** Moving averages and trend lines have nothing to work on.
2. **Fast change and short life cycles.** The product may be out of date before the forecast period ends.
3. **Uncertain adoption.** Nobody knows how many people will accept the product, or how quickly.
4. **Rules and markets can change.** A new law can open or close the market.
5. **Hype.** Early excitement makes people expect too much demand.
6. **New competitors** can change the market suddenly.

**Revise:** [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

</details>

### (d) Apple sales and an economic index
<!-- q: open id="cf6d6604" marks="11" -->

A firm finds the relationship exists between the apple sales of one of its product groups and a given economic indicator. A comparison between the past sales and the corresponding values of the economic indicator reveals the following:

| Period | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sales (₦10,000) | 2.1 | 1.9 | 2.3 | 1.5 | 1.2 | 2.7 | 3.6 | 1.4 | 0.9 | 2 |
| Index | 104 | 101 | 106 | 99 | 95 | 109 | 120 | 98 | 90 | 103 |

(i) Evaluate the strength of the relationship by computing the value of coefficient of correlation for the two variables. (ii) Evaluate the equation of the line of best fit by means of the method least squares. (iii) If the value of the economic index for a future period is expected to be 112, what sales can be expected during that period? (11 marks)

<details><summary>Solution</summary>

The index drives the sales, so the index is $x$ and the sales are $Y$.

| $x$ | $Y$ | $xY$ | $x^2$ | $Y^2$ |
| --- | --- | --- | --- | --- |
| 104 | 2.1 | 218.4 | 10816 | 4.41 |
| 101 | 1.9 | 191.9 | 10201 | 3.61 |
| 106 | 2.3 | 243.8 | 11236 | 5.29 |
| 99 | 1.5 | 148.5 | 9801 | 2.25 |
| 95 | 1.2 | 114.0 | 9025 | 1.44 |
| 109 | 2.7 | 294.3 | 11881 | 7.29 |
| 120 | 3.6 | 432.0 | 14400 | 12.96 |
| 98 | 1.4 | 137.2 | 9604 | 1.96 |
| 90 | 0.9 | 81.0 | 8100 | 0.81 |
| 103 | 2.0 | 206.0 | 10609 | 4.00 |
| **1025** | **19.6** | **2067.1** | **105673** | **44.02** |

**(i) Correlation.** The table is worth 2 marks and the rest 2 **(4 marks)**.

$$\begin{aligned}
r &= \frac{n\sum xY - \sum x\sum Y}{\sqrt{[n\sum x^2 - (\sum x)^2][n\sum Y^2 - (\sum Y)^2]}} &&\text{put the totals in} \\
r &= \frac{10(2067.1) - 1025(19.6)}{\sqrt{[10(105673) - 1025^2][10(44.02) - 19.6^2]}} &&\text{work out each bracket} \\
r &= \frac{581}{\sqrt{6105 \times 56.04}} &&\text{take the root} \\
r &= \frac{581}{584.9} &&\text{divide} \\
r &= \mathbf{0.993}
\end{aligned}$$

This is close to 1, so the relationship is very strong and positive: when the index rises, sales rise.

**(ii) The line of best fit (4 marks).** First the slope, for 2 marks:

$$\begin{aligned}
b &= \frac{n\sum xY - \sum x\sum Y}{n\sum x^2 - (\sum x)^2} &&\text{put in the two values found above} \\
b &= \frac{581}{6105} &&\text{divide} \\
b &= \mathbf{0.0952}
\end{aligned}$$

Then the intercept, for 2 marks. The means are $\bar Y = 1.96$ and $\bar x = 102.5$.

$$\begin{aligned}
a &= \bar Y - b\bar x &&\text{put the values in} \\
a &= 1.96 - 0.09517(102.5) &&\text{multiply} \\
a &= 1.96 - 9.755 &&\text{subtract} \\
a &= \mathbf{-7.79}
\end{aligned}$$

The line is $Y = -7.79 + 0.0952x$.

**(iii) Sales when the index is 112 (3 marks).** Keep more decimal places here, because a small rounding in $b$ is multiplied by 112.

$$\begin{aligned}
Y &= a + bx &&\text{put the values in} \\
Y &= -7.795 + 0.09517(112) &&\text{multiply} \\
Y &= -7.795 + 10.659 &&\text{add} \\
Y &= \mathbf{2.86}
\end{aligned}$$

Sales are in units of ₦10,000, so expect about **₦28,600**.

![Apple sales against the economic index, with the line Y = -7.79 + 0.0952x close to all ten points. At an index of 112 the line gives 2.86](../../production-planning-and-inventory-control/images/ssg439-regression.svg)

**Revise:** [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]].

</details>

## Question 2

### (a) Best practices in forecasting
<!-- q: open id="c45b749d" marks="5" -->

Outline five best practices for effective forecasting. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **Use clean and sufficient data.** Correct mistakes and unusual values first.
2. **Mix numbers with judgement.** Use a calculation, then let people who know the market adjust it.
3. **Fit the method to the demand pattern.** Use a trend line for a trend and a moving average for steady demand.
4. **Measure the error and review it.** The mean absolute deviation shows how big the misses are, and the tracking signal shows whether they lean one way.
5. **Involve sales, marketing and production.** Everybody then works from one forecast.
6. **Update it** when new data arrives, and **write down the assumptions**.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (b) The forecasting process
<!-- q: open id="9f455f36" marks="5" -->

With the aid of a flow chart, describe forecasting process. (5 marks)

<details><summary>Solution</summary>

**The flow chart (3 marks).**

![The forecasting process: purpose, collect data, plot, select a model, forecast the past, measure accuracy, then a decision. If the accuracy is not acceptable, go back and select another model. If it is, forecast ahead, adjust with judgement and monitor](../../production-planning-and-inventory-control/images/ssg439-forecast-process.svg)

**What to check in your drawing:**

- The first boxes run in this order: purpose, collect data, plot the data, select a model.
- The model is tested on past periods before it is used for the future.
- There is a decision box asking whether the accuracy is acceptable, and "No" goes **back** to selecting a model.
- "Yes" leads to forecasting ahead, adjusting with judgement, and monitoring.

**The description (2 marks).** First decide what the forecast is for, then collect past data and plot it to see its pattern. Choose a model that fits the pattern, and use it to "forecast" months that have already passed, so that you can measure its error. If the error is too big, change the model. If it is acceptable, forecast the future, adjust the result with what people know about the market, and keep checking it against what really happens.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (c) The nursing home's medicine
<!-- q: open id="3eedbfdd" marks="5" -->

A nursing home has one year moving average forecasting method to produce a particular medicine requirement. The actual demand for months 1 to 12 is 90, 80, 65, 70, 100, 85, 60, 75, 90, 85, 60, 75. Using the 12th month moving average, find the exponential smoothing forecast for the 14th month. (5 marks)

<details><summary>Solution</summary>

**Step 1: the 12-month moving average (3 marks).** It is the forecast for month 13.

$$\begin{aligned}
F_{13} &= \frac{\sum A}{12} &&\text{add the twelve demands} \\
F_{13} &= \frac{935}{12} &&\text{divide} \\
F_{13} &= \mathbf{77.92}
\end{aligned}$$

**Step 2: smooth it forward to month 14 (2 marks).** $A_{13}$ is the real demand in month 13 and $\alpha$ is the smoothing constant. **The question gives neither**, so say so, and state the values you assume. Here we assume $A_{13} = 80$ and $\alpha = 0.2$.

$$\begin{aligned}
F_{14} &= F_{13} + \alpha(A_{13} - F_{13}) &&\text{put the values in} \\
F_{14} &= 77.92 + 0.2(80 - 77.92) &&\text{work out the bracket} \\
F_{14} &= 77.92 + 0.2(2.08) &&\text{multiply, then add} \\
F_{14} &= \mathbf{78.34}
\end{aligned}$$

If you assume nothing new is known about month 13, the forecast doesn't change and $F_{14} = 77.92$. Either answer is fine when the assumption is written down.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

## Question 3

### (a) Why scheduling is needed
<!-- q: open id="81c74e5a" marks="12" -->

Justify the need for scheduling in an engineering establishment, highlighting its five areas of application and 5 key importance. (12 marks)

<details><summary>Solution</summary>

**The need (2 marks).** Scheduling fixes the date and time each operation starts and finishes. Jobs share the same machines, workers and materials. Without a schedule, some machines have a queue while others stand idle, and nobody can promise a customer a date.

**Five areas of application (5 marks, 1 each):**

1. **Factory floors:** which job goes on which machine, and when.
2. **Construction and projects:** the foundation must be ready before the walls start.
3. **Maintenance:** machines are serviced when production needs them least.
4. **Transport:** bus and airline timetables, and crews.
5. **Hospitals:** operating theatres and clinic appointments.

School and exam timetables also count.

**Five points of importance (5 marks, 1 each):**

1. Work is **delivered on time**.
2. The **workload is balanced**, so there is less idle time and fewer bottlenecks.
3. **Less work waits between machines**, so each job finishes sooner.
4. **Machines and workers are better used**.
5. **Materials, tools and people meet** at the right machine at the right time.

**Revise:** [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]].

</details>

### (b) Flow shop and job shop
<!-- q: open id="c3fd124e" marks="3" -->

Illustrate the key differences between flow shop and job shop scheduling with an example. (3 marks)

<details><summary>Solution</summary>

![In a flow shop, jobs 1 and 2 both go through wash, fill and cap in the same order. In a job shop, job 1 goes from cut to drill to paint while job 2 goes from drill to paint to cut](../../production-planning-and-inventory-control/images/ssg439-m1-flow-job.svg)

| | Flow shop | Job shop |
| --- | --- | --- |
| Route | every job visits the machines in the same order | each job has its own route |
| Scheduling | easier: choose which job goes first | harder: every machine has its own queue |
| Example | a bottling line: wash, fill, cap | a mechanic's workshop, where each repair differs |

One mark for each row **(3 marks)**.

**Revise:** [[production-planning-and-inventory-control/01-production-and-production-systems|Production and Production Systems]], [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]].

</details>

## Question 4

### (a) The elements of PPC
<!-- q: open id="3c16885d" marks="6" -->

Discuss the techniques or elements of production planning and control system. (6 marks)

<details><summary>Solution</summary>

One mark for each element, explained **(6 marks)**:

1. **Planning:** decide in advance what to make, how many, and with what materials, machines and people.
2. **Routing:** choose the path of the work, which means the operations and their order.
3. **Scheduling and loading:** loading gives each job to a machine or worker, and scheduling fixes when it starts and ends.
4. **Dispatching:** give the orders that start the work, and issue the materials and tools.
5. **Follow-up (expediting):** compare progress with the plan, find delays and remove them.
6. **Inspection:** check the quality of the materials, the work in progress and the finished goods.

![The three stages of production planning and control: planning, action and control, with feedback from control to the next plan](../../production-planning-and-inventory-control/images/ssg439-ppc-stages.svg)

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]], [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]], [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (b) Issues in PPC
<!-- q: open id="37c10f76" marks="5" -->

Explain any five (5) issues associated with production planning and control. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **Material shortages:** a late supplier stops the line.
2. **Machine breakdowns:** the planned hours are lost.
3. **Limited working capital:** there isn't enough money to buy materials or hold stock.
4. **Changing demand and rush orders:** they push planned jobs aside.
5. **Keeping quality up:** rejected parts must be made again, which uses time meant for other jobs.
6. **Absent workers:** jobs wait for people with the right skill.
7. **Poor communication between departments:** sales promises a date that production can't meet.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (c) The need for PPC
<!-- q: open id="64015826" marks="4" -->

Describe the need for production planning and control in a manufacturing industry. (4 marks)

<details><summary>Solution</summary>

Any four **(4 marks, 1 each)**:

1. **To increase production**, by keeping machines and people busy on the right work.
2. **To coordinate departments**, so that purchasing, production and sales follow one plan.
3. **To control cost**, by cutting idle time, overtime, rush orders and extra stock.
4. **To serve customers**, with good products, on time, at a fair price.
5. **To control stock**, so that less money is tied up in it.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

## Question 5

### (a) Dispatching forms
<!-- q: open id="23be9e98" marks="4" -->

Mention any four type of forms used in dispatching. (4 marks)

<details><summary>Solution</summary>

Any four **(4 marks, 1 each)**:

1. **Material requisition:** allows the store to release material.
2. **Work order (job order):** allows the work to start.
3. **Tool ticket:** draws tools from the tool store.
4. **Move ticket (internal delivery note):** moves work from one department to the next.
5. **Inspection ticket:** records quality checks.
6. **Time card:** records the time each worker spends.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (b) Dispatching procedures
<!-- q: open id="6aaeb25c" marks="4" -->

List seven (7) procedures for dispatching. (4 marks)

<details><summary>Solution</summary>

All seven for 4 marks; take off half a mark for each one missing **(4 marks)**:

1. Move materials from the store to the first operation, and then between operations.
2. Assign work to machines.
3. Issue tools and fixtures.
4. Issue job orders.
5. Record when each job starts and finishes.
6. Make changes when the plan must change.
7. Liaise with routing, so that the real order of work matches the route sheet.

These are **steps**. The documents in part (a) are the **forms**.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (c) The material control cycle
<!-- q: open id="ffc8c801" marks="3" -->

Discuss steps involve in material control cycle. (3 marks)

<details><summary>Solution</summary>

Half a mark for each step, up to 3 **(3 marks)**:

1. Stock falls to the re-order level, and the store raises a **purchase requisition**.
2. The purchasing department chooses a supplier and sends a **purchase order**.
3. The goods arrive, and a **receiving report** is written.
4. The goods are **inspected**.
5. They are **stored**, and the records are updated.
6. They are **issued** to production against a material requisition.
7. The records are reviewed, and the cycle starts again.

![The material control cycle drawn as a loop: requisition, purchase order, receiving, inspection, storage, issue, and review of records, which starts the cycle again](../../production-planning-and-inventory-control/images/ssg439-material-cycle.svg)

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (d) Tooling and re-tooling
<!-- q: open id="c34b9fae" marks="4" -->

Details procedure for tooling and re-tooling and the steps in tooling. (4 marks)

<details><summary>Solution</summary>

**Steps in tooling (3 marks, half a mark each):**

1. Find out which tools are needed, from the route sheet.
2. Design or select them.
3. Buy or make them.
4. Store them in the tool store, with records.
5. Issue them against tool tickets.
6. Inspect, sharpen and repair them.

**Re-tooling (1 mark).** Worn tools are replaced. When the product, the design or the process changes, new tools and fixtures are prepared and the machines are set up again, following the same steps.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

## Question 6

### (a) Limitations of PPC
<!-- q: open id="1d81a442" marks="5" -->

Outline 5 limitations of production planning and control. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **It rests on assumptions** about orders, materials, machines and power. If they are wrong, the plan fails.
2. **It can be rigid.** Everything is decided in advance, so workers have little room for their own ideas.
3. **It is hard for small firms**, which lack the staff and time.
4. **It costs money**, for planners, dispatchers and computers.
5. **Outside events can upset it**, such as a power failure or a new government rule.
6. **Workers may resist it.**

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (b) Functions of PPC
<!-- q: open id="a834c1f0" marks="5" -->

Mention at least 5 functions of production planning and control. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**: **planning** what to make; **routing** the work; **loading** jobs on machines; **scheduling** the times; **dispatching** the orders; **following up** progress; and **inspecting** quality. Materials control and tool control also count.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (c) The control procedure
<!-- q: open id="7ac3b2b3" marks="2" -->

Discuss the production control procedure. (2 marks)

<details><summary>Solution</summary>

The order is **routing, scheduling, dispatching, follow-up, inspection and corrective action (1 mark)**.

The first two set the plan. Dispatching starts the work, follow-up and inspection compare it with the plan, and corrective action removes any difference, for example by overtime or by moving a job to another machine **(1 mark)**.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (d) What decides the control procedure
<!-- q: open id="7afc20de" marks="3" -->

Describe three factors that determine the production control procedure. (3 marks)

<details><summary>Solution</summary>

One mark each **(3 marks)**:

1. **Nature of production.** Control is easy in continuous production, because the route never changes. It is hard in job production, where every order is different.
2. **Nature of operations.** The more the operations differ in type, order and length, the more detailed the control must be.
3. **Magnitude of operations.** A small firm can control everything from one office. A big one has to share control among departments.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

## About this mock exam

These are the six questions of the 2025/2026 paper, with its marks, its "Question 1 and any three" rule and its 2 hours. They come from the SSG 439 question bank. The paper prints one total for a part, so how the marks are shared inside an answer is ours. Question 2(c) gives no smoothing constant and no demand for month 13, so the 0.2 and the 80 are ours. Every number is checked in `scripts/diagrams/ssg439_mocks.py`, which also draws the new pictures.
