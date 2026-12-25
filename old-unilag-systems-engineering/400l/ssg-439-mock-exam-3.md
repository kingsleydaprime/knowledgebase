---
id: b43d959f-b0ca-55cf-879e-6d1ddae00287
kind: exam
minutes: 90
choose: 3
---

# SSG 439 Mock Exam 3: The 2023/2024 Paper

This is the real 2023/2024 SSG 439 (Production Planning and Inventory Control) exam, set out as a timed paper. It is shorter than the later papers and gives you less time, so write quickly. Take it after Mocks 1 and 2. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other two**, three questions in all. Question 1 carries 30 marks and the others 20 each, so the paper is out of 70 marks. Time allowed: **90 minutes**, about 40 minutes for Question 1 and 25 minutes for each of the others. The app counts your best three questions, so make sure Question 1 is one of them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) What decides the control procedure
<!-- q: open id="a9c2e771" marks="4" -->

Discuss factors that determine the nature and magnitude of production control procedure. (4 marks)

<details><summary>Solution</summary>

Three factors, 1 mark each, and 1 mark for an example **(4 marks)**:

1. **Nature of production.** Control is easy in continuous production, because every product follows the same route. It is hard in job production, where each order is different.
2. **Nature of operations.** The more the operations differ in type, order and length, the more detailed the control must be.
3. **Magnitude (size) of operations.** A small firm can control everything from one office. A big one must share control among its departments.

**Example:** a sachet-water plant needs little control, because it makes one product by one route. A furniture workshop needs a separate order, route and schedule for each customer.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (b) The techniques of PPC
<!-- q: open id="8055ec3c" marks="12" -->

Explain in detail the techniques of production planning and control. (12 marks)

<details><summary>Solution</summary>

Two marks for each technique: 1 for what it is, 1 for the detail **(12 marks)**.

1. **Planning.** Decide in advance what to make, how many, and with what materials, machines and people. Everything after it depends on this.
2. **Routing.** Choose the path of the work: which operations, in what order, on which machines. The result is the **route sheet**, which also lists set-up times, run times and tools.
3. **Loading and scheduling.** Loading gives each job to a machine or worker, without giving any of them more than they can do. Scheduling fixes the start and finish times. It runs from the **master** schedule (products and weeks), to the **operation** schedule (each operation), to the **detailed** schedule (every step, with spare time).
4. **Dispatching.** Put the plan into action: issue job orders, materials and tools, and record when each job starts and ends.
5. **Follow-up (expediting).** Compare progress with the plan, find what causes a delay, and remove it, for example with overtime.
6. **Inspection.** Compare quality with the standard, for materials coming in, work in progress and finished goods.

![A route sheet for a drive shaft, listing six operations in order with the work centre, set-up time, run time and tools for each](../../production-planning-and-inventory-control/images/ssg439-route-sheet.svg)

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]], [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]], [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (c) Objectives of production planning
<!-- q: open id="a91d99cc" marks="5" -->

List five objectives of production planning. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. Find out what people, materials and machines are needed.
2. Match production to what customers want.
3. Have materials ready at the right time and in the right amount.
4. Use them economically, to save cost and time.
5. Coordinate the departments.
6. Meet production targets on time.
7. Keep some stock for emergencies.

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (d) Paint demand in week 16
<!-- q: open id="6b01c839" marks="9" -->

A firm producing paint plans to use a simple exponential smoothing to forecast weekly demand and has collected the past data below.

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Demand | 30 | 35 | 20 | 15 | 10 | 10 | 15 | 20 | 30 | 35 | 30 | 10 | 12 | 20 | 30 |

Compute the forecast value using $\alpha = 0.2$ for 16th week; simple moving average may be used for determining forecast of 15th week. (9 marks)

<details><summary>Solution</summary>

**The assumption (1 mark).** The question doesn't say how many weeks to average for week 15. We use all the weeks before it, weeks 1 to 14.

**Step 1: the forecast for week 15 (4 marks).**

$$\begin{aligned}
F_{15} &= \frac{\sum A}{14} &&\text{add the demands of weeks 1 to 14} \\
F_{15} &= \frac{292}{14} &&\text{divide} \\
F_{15} &= \mathbf{20.86}
\end{aligned}$$

**Step 2: the forecast for week 16 (4 marks).** The real demand in week 15 was 30.

$$\begin{aligned}
F_{16} &= F_{15} + \alpha(A_{15} - F_{15}) &&\text{put the values in} \\
F_{16} &= 20.86 + 0.2(30 - 20.86) &&\text{work out the bracket} \\
F_{16} &= 20.86 + 0.2(9.14) &&\text{multiply, then add} \\
F_{16} &= \mathbf{22.69}
\end{aligned}$$

The old forecast was 9.14 too low, so the new one moves up by a fifth of that.

**With a 3-week average instead,** $F_{15} = (10 + 12 + 20)/3 = 14$ and $F_{16} = 14 + 0.2(30 - 14) = 17.2$. That also earns full marks if you state it.

![Weekly paint demand for weeks 1 to 15, with the average of weeks 1 to 14 at 20.86 and the forecast for week 16 a little higher at 22.69](../../production-planning-and-inventory-control/images/ssg439-m3-paint.svg)

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

## Question 2

### (a) The strategic role of forecasting
<!-- q: open id="8a6490b2" marks="5" -->

Write short note on the strategic role of forecasting in production planning. (5 marks)

<details><summary>Solution</summary>

**The main idea (2 marks).** A forecast is the first number in the plan. The amount to make, the materials to buy, and the people and machines to provide all start from it. If the forecast is wrong, every plan built on it is wrong too.

**Three strategic uses (3 marks, 1 each):**

1. **Supply chain:** it tells suppliers how much they must be ready to deliver, and helps to set contracts.
2. **Quality:** it shows how much inspection and after-sales service will be needed.
3. **Long-term plans:** it helps managers decide on new products, new machines or a new plant.

**Revise:** [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

</details>

### (b) The forecasting process
<!-- q: open id="486c3f12" marks="5" -->

Describe forecasting process with the aid of a flow chart. (5 marks)

<details><summary>Solution</summary>

**The flow chart (3 marks).**

![The forecasting process: purpose, collect data, plot, select a model, forecast the past, measure accuracy, then a decision. If the accuracy is not acceptable, go back and select another model. If it is, forecast ahead, adjust with judgement and monitor](../../production-planning-and-inventory-control/images/ssg439-forecast-process.svg)

**What to check in your drawing:**

- The boxes start with the purpose, then collecting data, plotting it and selecting a model.
- The model is tested on past periods, and its accuracy is measured.
- A decision box asks whether the accuracy is acceptable, and "No" goes back to selecting a model.
- "Yes" leads to the real forecast, then judgement, then monitoring.

**The description (2 marks).** Decide what the forecast is for, collect past data and plot it. Choose a model and test it on months that have already passed. If its error is too big, choose another. If not, forecast ahead, adjust the result with market knowledge, and keep comparing it with real demand.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (c) A wholesaler's sales and an index
<!-- q: open id="d6667910" marks="10" -->

A wholesale distributor finds that the number of one of his products sold during past seven years is related to an economic index:

| Economic index | 87 | 122 | 119 | 130 | 93 | 124 | 115 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sales (1000 units) | 13.1 | 17.4 | 15.3 | 22.8 | 11.6 | 19.2 | 14.7 |

(i) Determine the equation of the least squares line that gives the relationship between the economic index and sales. (ii) Determine the coefficient of correlation between the two variables. (iii) If the value of the economic index for a future period is 127, what sales can be expected during that period? (10 marks)

<details><summary>Solution</summary>

The index is $x$ and the sales are $Y$.

| $x$ | $Y$ | $xY$ | $x^2$ | $Y^2$ |
| --- | --- | --- | --- | --- |
| 87 | 13.1 | 1139.7 | 7569 | 171.61 |
| 122 | 17.4 | 2122.8 | 14884 | 302.76 |
| 119 | 15.3 | 1820.7 | 14161 | 234.09 |
| 130 | 22.8 | 2964.0 | 16900 | 519.84 |
| 93 | 11.6 | 1078.8 | 8649 | 134.56 |
| 124 | 19.2 | 2380.8 | 15376 | 368.64 |
| 115 | 14.7 | 1690.5 | 13225 | 216.09 |
| **790** | **114.1** | **13197.3** | **90764** | **1947.59** |

**(i) The line (3 marks).** First the slope:

$$\begin{aligned}
b &= \frac{n\sum xY - \sum x\sum Y}{n\sum x^2 - (\sum x)^2} &&\text{put the totals in} \\
b &= \frac{7(13197.3) - 790(114.1)}{7(90764) - 790^2} &&\text{work out the top and the bottom} \\
b &= \frac{2242.1}{11248} &&\text{divide} \\
b &= \mathbf{0.1993}
\end{aligned}$$

Then the intercept, with $\bar Y = 16.3$ and $\bar x = 112.86$:

$$\begin{aligned}
a &= \bar Y - b\bar x &&\text{put the values in} \\
a &= 16.3 - 0.19933(112.86) &&\text{multiply, then subtract} \\
a &= \mathbf{-6.20}
\end{aligned}$$

The line is $Y = -6.20 + 0.1993x$.

**(ii) Correlation (3 marks).**

$$\begin{aligned}
r &= \frac{n\sum xY - \sum x\sum Y}{\sqrt{[n\sum x^2 - (\sum x)^2][n\sum Y^2 - (\sum Y)^2]}} &&\text{put the totals in; two of them are done} \\
r &= \frac{2242.1}{\sqrt{11248 \times [7(1947.59) - 114.1^2]}} &&\text{work out the bracket} \\
r &= \frac{2242.1}{\sqrt{11248 \times 614.32}} &&\text{take the root, then divide} \\
r &= \mathbf{0.853}
\end{aligned}$$

This is a strong positive relationship.

**(iii) Sales when the index is 127 (4 marks).**

$$\begin{aligned}
Y &= a + bx &&\text{put the values in} \\
Y &= -6.196 + 0.19933(127) &&\text{multiply} \\
Y &= -6.196 + 25.315 &&\text{add} \\
Y &= \mathbf{19.12}
\end{aligned}$$

Expect about 19.12 thousand, which is **19,120 units**.

![Sales against the economic index for seven years, with the line Y = -6.20 + 0.1993x, which gives 19.12 at an index of 127](../../production-planning-and-inventory-control/images/ssg439-m3-distributor.svg)

**Revise:** [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]].

</details>

## Question 3

### (a) Six principles of warehousing
<!-- q: open id="bba0a1e3" marks="6" -->

Warehouse management is commonly associated with six basic principles; discuss them. (6 marks)

<details><summary>Solution</summary>

One mark each **(6 marks)**:

1. **Planning:** decide the layout and the space needed before goods arrive.
2. **Flexibility:** the warehouse can handle more goods, or different ones, without being rebuilt.
3. **Space utilisation:** use the height as well as the floor, and keep aisles no wider than the forklifts need.
4. **Efficient handling:** move goods as few times and as short a distance as possible.
5. **Security and safety:** protect goods from theft and fire, and people from injury.
6. **Accuracy and control:** the records match what is on the shelves, and counts are done regularly.

Order, easy access, cleanliness and record keeping are on some lists, and they also earn marks when explained.

**Revise:** [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]].

</details>

### (b) Handling equipment and storage systems
<!-- q: open id="99700060" marks="5" -->

Explain the importance of handling equipment and storage systems in warehouse logistics management. (5 marks)

<details><summary>Solution</summary>

Handling equipment moves goods: forklifts, pallet jacks and conveyors. Storage systems hold them: pallet racks, shelves, bins and cold rooms. Together they give **(5 marks, 1 each)**:

1. **Faster work:** a forklift moves a whole pallet in one trip.
2. **Better use of space:** racks let you store goods up to the roof.
3. **Less damage and fewer injuries:** people don't carry heavy loads by hand.
4. **Lower labour cost:** fewer people move the same amount of goods.
5. **More orders sent, with fewer mistakes:** every item has a place, so it is easy to find.

**Revise:** [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]].

</details>

### (c) What a WMS is
<!-- q: open id="6814c689" marks="4" -->

Describe Warehouse Management System (WMS). (4 marks)

<details><summary>Solution</summary>

**Definition (1 mark).** A warehouse management system is software that controls and records everything that happens to goods in a warehouse.

**What it covers (2 marks).** It follows goods through receiving, putting away, storage, picking, packing and shipping, and it also handles stock counts and reports.

**How it works (1 mark).** Workers scan a barcode or an RFID (radio) tag at each step. The system then knows where every item is, and tells the worker what to do next.

![Goods flow through receiving, put-away, storage, picking, packing and shipping, while the warehouse management system records every step](../../production-planning-and-inventory-control/images/ssg439-warehouse-flow.svg)

**Revise:** [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]].

</details>

### (d) What managers use a WMS for
<!-- q: open id="7156c309" marks="5" -->

Discuss managerial functions of WMS. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **Planning:** how much space and how many workers next week's goods will need.
2. **Organising:** which goods go where, with fast-selling items near the door.
3. **Directing:** giving each worker or forklift its next task.
4. **Controlling:** comparing the records with the shelves, and measuring picks per hour and order accuracy.
5. **Reporting:** figures that help managers decide.
6. **Linking:** sharing stock figures with sales, purchasing and transport.

**Revise:** [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]].

</details>

## Question 4

### (a) Follow-up for assembly and erection
<!-- q: open id="3ef46390" marks="5" -->

Discuss follow-up for assembly and erection. (5 marks)

<details><summary>Solution</summary>

**What it is (2 marks).** Assembly follow-up makes sure that all the parts of a product are ready together, at the right time and place, before they are put together. Erection follow-up does the same for a structure put up on the customer's site, such as a steel roof.

**Why it matters (1 mark).** One missing part holds up everything. If 99 parts are ready and one is late, the whole product is late.

**What it does (2 marks).** It checks each part against the list of parts, chases the late ones, and agrees with the customer when the site, crane and workers will be ready.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (b) Dispatching forms
<!-- q: open id="acfca7f8" marks="5" -->

Mention various forms used in dispatching. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **Material requisition:** allows the store to release material.
2. **Work order (job order):** allows the work to start.
3. **Control sheet:** follows the order through its operations.
4. **Move ticket (internal delivery note):** moves work between departments.
5. **Tool ticket:** draws tools from the tool store.
6. **Inspection ticket:** records quality checks.
7. **Time card:** records the time each worker spends.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (c) What follow-up does
<!-- q: open id="cd9c395f" marks="5" -->

Details task that follow up or progress reporting actually do. (5 marks)

<details><summary>Solution</summary>

One mark each **(5 marks)**:

1. **Compare** the work done with the work planned.
2. **Find** delays, bottlenecks, breakdowns and shortages.
3. **Report** what caused them.
4. **Start a correction**, such as overtime, a new schedule, or sending work to another firm.
5. **Keep records**, so that the next plan is better.

**Example:** the plan says 160 pumps by Wednesday, but only 120 are ready. Follow-up finds that a part is late, chases the supplier, and books overtime for Thursday.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (d) Planning against control
<!-- q: open id="0eafcd9a" marks="5" -->

Distinguish between production planning and production control. (5 marks)

<details><summary>Solution</summary>

One mark for each row **(5 marks)**:

| | Production planning | Production control |
| --- | --- | --- |
| Purpose | decides what, how, when, where and how many | makes sure it goes to plan, and corrects it |
| When | before production | during production |
| Who | top and middle managers | supervisors on the shop floor |
| How far ahead | long, medium and short term | short term, every day |
| Tools | forecasting, routing, scheduling | dispatching, follow-up, inspection |

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

## Question 5

### (a) Dispatching and its procedures
<!-- q: open id="eab32ec9" marks="5" -->

Discuss dispatching and the procedures involved. (5 marks)

<details><summary>Solution</summary>

**What it is (1 mark).** Dispatching puts the plan into action by giving the orders that start the work, following the route sheet and the schedule.

**The procedures (4 marks; take off half a mark for each one missing):**

1. Move materials to the first operation, and then between operations.
2. Assign work to machines.
3. Issue tools and fixtures.
4. Issue job orders.
5. Record when each job starts and finishes.
6. Make changes when the plan must change.
7. Liaise with routing, so that the work follows the route sheet.

One office may send out every order (centralised), or each department may send out its own (decentralised).

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (b) Functions of dispatching
<!-- q: open id="509c3166" marks="5" -->

Enumerate five functions of dispatching. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. Release work orders.
2. Issue materials and tools.
3. Give each job to a machine and a worker.
4. Record start and finish times, and pass them to follow-up.
5. Move work from one operation to the next.
6. Issue inspection orders.
7. Report idle time and delays.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]].

</details>

### (c) Limitations of the Gantt chart
<!-- q: open id="dfccb259" marks="5" -->

Outline 5 limitations of Gantt chart. (5 marks)

<details><summary>Solution</summary>

A Gantt chart shows each job as a bar against time. Any five **(5 marks, 1 each)**:

1. It must be **redrawn** when the plan changes.
2. It **doesn't show clearly which job depends on which**.
3. It becomes **crowded** when a project has many jobs.
4. It shows **no costs** and no resources.
5. It treats every time as **certain**, though jobs often take longer.
6. Updating it by hand is **slow**.

**Revise:** [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]].

</details>

### (d) Factors affecting scheduling
<!-- q: open id="5a615093" marks="5" -->

Write briefly different factors affecting scheduling. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **Due dates:** urgent orders go first.
2. **Materials:** a job can't start until they arrive.
3. **Machines:** how many there are, how fast they run and whether they are working.
4. **Workers:** how many are available, and their skills.
5. **Order of operations and set-up times:** a long set-up favours big batches.
6. **Maintenance:** a machine being serviced can't be booked.
7. **Batch size and factory layout:** both change how long work takes to move through.

**Revise:** [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]].

</details>

## About this mock exam

These are the five questions of the 2023/2024 paper, with its marks, its "Question 1 and any two" rule and its 90 minutes. They come from the SSG 439 question bank. How the marks are shared inside an answer is ours. Question 1(d) doesn't say how many weeks to average, so averaging all 14 is our choice. Every number is checked in `scripts/diagrams/ssg439_mocks.py`, which also draws the new pictures.
