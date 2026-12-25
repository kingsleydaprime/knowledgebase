---
id: e570dc5e-38f2-5f70-890e-0f59d508edfa
kind: exam
minutes: 120
choose: 4
---

# SSG 439 Mock Exam 4

This is a full practice paper in the format of the 2025/2026 SSG 439 (Production Planning and Inventory Control) exam, with new questions. It leans on topics the past papers left out: aggregate planning, stock levels, ABC analysis, Johnson's rule, material requirements planning and forecast errors. Take it after Mocks 1 to 3. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Question 1 carries 25 marks and the others 15 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 40 minutes for Question 1 and 25 minutes for each of the others. The app counts your best four questions, so make sure Question 1 is one of them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Two kinds of demand
<!-- q: open id="6c76967e" marks="4" -->

Differentiate between independent demand and dependent demand, with an example of each. How is each one planned? (4 marks)

<details><summary>Solution</summary>

**Independent demand (2 marks).** Demand that comes straight from customers, such as people buying bread. Nobody can calculate it, so it is **forecast**.

**Dependent demand (2 marks).** Demand that comes from making another item, such as the flour for that bread. Once you know how many loaves you will bake, you can **calculate** the flour, using material requirements planning (MRP).

**Revise:** [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

</details>

### (b) The four components of demand
<!-- q: sketch id="d0efd54a" marks="4" -->

Sketch and name the four components of demand over time. (4 marks)

<details><summary>Solution</summary>

![Four small graphs of demand against time: a trend that rises steadily, a seasonal pattern that repeats each year, a slow cycle over several years, and random variation](../../production-planning-and-inventory-control/images/ssg439-demand-components.svg)

**What to check in your drawing (4 marks, 1 for each named sketch):**

- **Trend:** a line that keeps rising or falling.
- **Seasonal:** a wave that repeats within each year.
- **Cycle:** a slower wave that takes several years.
- **Random:** jagged ups and downs with no pattern.

**Revise:** [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

</details>

### (c) Cement sales and building permits
<!-- q: open id="f17e4ef5" marks="11" -->

A cement dealer compares yearly sales with an index of building permits:

| Permit index | 80 | 90 | 100 | 110 | 120 |
| --- | --- | --- | --- | --- | --- |
| Sales (1000 bags) | 12 | 15 | 17 | 22 | 24 |

(i) Find the coefficient of correlation and say what it means. (ii) Find the least-squares line. (iii) Forecast the sales when the index is 115. (11 marks)

<details><summary>Solution</summary>

The index is $x$ and the sales are $Y$.

| $x$ | $Y$ | $xY$ | $x^2$ | $Y^2$ |
| --- | --- | --- | --- | --- |
| 80 | 12 | 960 | 6400 | 144 |
| 90 | 15 | 1350 | 8100 | 225 |
| 100 | 17 | 1700 | 10000 | 289 |
| 110 | 22 | 2420 | 12100 | 484 |
| 120 | 24 | 2880 | 14400 | 576 |
| **500** | **90** | **9310** | **51000** | **1718** |

**(i) Correlation.** The table is worth 2 marks, the working 2 and the meaning 1 **(5 marks)**.

$$\begin{aligned}
r &= \frac{n\sum xY - \sum x\sum Y}{\sqrt{[n\sum x^2 - (\sum x)^2][n\sum Y^2 - (\sum Y)^2]}} &&\text{put the totals in} \\
r &= \frac{5(9310) - 500(90)}{\sqrt{[5(51000) - 500^2][5(1718) - 90^2]}} &&\text{work out each bracket} \\
r &= \frac{1550}{\sqrt{5000 \times 490}} &&\text{take the root, then divide} \\
r &= \mathbf{0.990}
\end{aligned}$$

It is very close to 1, so sales rise strongly when the permit index rises.

**(ii) The line (4 marks).** First the slope:

$$\begin{aligned}
b &= \frac{n\sum xY - \sum x\sum Y}{n\sum x^2 - (\sum x)^2} &&\text{put in the two values found above} \\
b &= \frac{1550}{5000} &&\text{divide} \\
b &= \mathbf{0.31}
\end{aligned}$$

Then the intercept, with $\bar Y = 18$ and $\bar x = 100$:

$$\begin{aligned}
a &= \bar Y - b\bar x &&\text{put the values in} \\
a &= 18 - 0.31(100) &&\text{multiply, then subtract} \\
a &= \mathbf{-13}
\end{aligned}$$

The line is $Y = -13 + 0.31x$.

**(iii) The forecast (2 marks).**

$$\begin{aligned}
Y &= a + bx &&\text{put } x = 115 \text{ in} \\
Y &= -13 + 0.31(115) &&\text{multiply, then add} \\
Y &= \mathbf{22.65}
\end{aligned}$$

Expect about **22,650 bags**.

![Cement sales against the permit index, with the line Y = -13 + 0.31x, which gives 22.65 at an index of 115](../../production-planning-and-inventory-control/images/ssg439-m4-cement.svg)

**Revise:** [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]].

</details>

### (d) How good is the forecast?
<!-- q: open id="be2368a1" marks="6" -->

A bakery compares its forecasts with real demand, in hundreds of loaves:

| Week | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Demand | 50 | 54 | 46 | 60 | 58 |
| Forecast | 48 | 50 | 50 | 54 | 56 |

Find the mean absolute deviation (MAD), the mean squared error (MSE) and the tracking signal. Is the forecast biased? (6 marks)

<details><summary>Solution</summary>

**The errors (2 marks).** The error is $e = \text{demand} - \text{forecast}$, and $|e|$ is its size without the sign.

| Week | $e$ | $\lvert e \rvert$ | $e^2$ |
| --- | --- | --- | --- |
| 1 | 2 | 2 | 4 |
| 2 | 4 | 4 | 16 |
| 3 | −4 | 4 | 16 |
| 4 | 6 | 6 | 36 |
| 5 | 2 | 2 | 4 |
| **Total** | **10** | **18** | **76** |

**MAD (1 mark).**

$$\begin{aligned}
\text{MAD} &= \frac{\sum |e|}{n} &&\text{put the values in} \\
\text{MAD} &= \frac{18}{5} &&\text{divide} \\
\text{MAD} &= \mathbf{3.6}
\end{aligned}$$

**MSE (1 mark).**

$$\begin{aligned}
\text{MSE} &= \frac{\sum e^2}{n} &&\text{put the values in} \\
\text{MSE} &= \frac{76}{5} &&\text{divide} \\
\text{MSE} &= \mathbf{15.2}
\end{aligned}$$

**Tracking signal (1 mark).**

$$\begin{aligned}
TS &= \frac{\sum e}{\text{MAD}} &&\text{put the values in} \\
TS &= \frac{10}{3.6} &&\text{divide} \\
TS &= \mathbf{2.78}
\end{aligned}$$

**Is it biased? (1 mark).** Biased means that it keeps missing on the same side. The usual limit is about ±4, and 2.78 is inside it, so there is **no clear bias yet**. It leans low, though, so keep watching it.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

## Question 2

A school-bag factory expects this demand over five months:

| Month | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Demand (bags) | 800 | 1000 | 1200 | 1500 | 1200 |

It has 300 bags in stock, and wants 100 left at the end of month 5. One worker makes 50 bags a month, and there are 18 workers now. Hiring a worker costs ₦20,000, laying one off costs ₦30,000, and keeping a bag in stock costs ₦50 for each month, charged on the closing stock.

### (a) The level plan
<!-- q: open id="762e2560" marks="4" -->

A level plan makes the same number of bags every month. Find that number, and the number of workers needed. (4 marks)

<details><summary>Solution</summary>

**Bags a month (3 marks).**

$$\begin{aligned}
\text{rate} &= \frac{\text{total demand} - \text{opening stock} + \text{closing stock}}{\text{months}} &&\text{put the values in} \\
\text{rate} &= \frac{5700 - 300 + 100}{5} &&\text{work out the top} \\
\text{rate} &= \frac{5500}{5} &&\text{divide} \\
\text{rate} &= \mathbf{1100}
\end{aligned}$$

**Workers (1 mark).** $1100 \div 50 = \mathbf{22}$ workers, so hire 4 more.

**Revise:** [[production-planning-and-inventory-control/09-aggregate-planning|Aggregate Planning]].

</details>

### (b) The stock each month
<!-- q: open id="25f7cb84" marks="4" -->

A level plan of 1,100 bags a month is chosen. Find the closing stock for each month, and draw a graph of production against demand. (4 marks)

<details><summary>Solution</summary>

**The table (3 marks).** Closing stock = opening stock + production − demand.

| Month | Opening | Production | Demand | Closing |
| --- | --- | --- | --- | --- |
| 1 | 300 | 1100 | 800 | **600** |
| 2 | 600 | 1100 | 1000 | **700** |
| 3 | 700 | 1100 | 1200 | **600** |
| 4 | 600 | 1100 | 1500 | **200** |
| 5 | 200 | 1100 | 1200 | **100** |

It ends at 100, as the factory wants, and stock never runs out.

**The graph (1 mark).**

![Demand as bars of 800, 1000, 1200, 1500 and 1200 bags, with level production as a flat line at 1100. Stock builds in months 1 and 2 and is used from month 3](../../production-planning-and-inventory-control/images/ssg439-m4-aggregate.svg)

**What to check in your drawing:** production is a flat line at 1,100, and the demand bars rise above it from month 3.

**Revise:** [[production-planning-and-inventory-control/09-aggregate-planning|Aggregate Planning]].

</details>

### (c) Level against chase
<!-- q: open id="4bad1c89" marks="7" -->

A chase plan makes 500, 1,000, 1,200, 1,500 and 1,300 bags in the five months, and has no closing stock until the last 100 bags. The level plan hires 4 workers at the start and has closing stocks of 600, 700, 600, 200 and 100 bags. Find the cost of each plan. Which is cheaper? (7 marks)

<details><summary>Solution</summary>

**The level plan (2 marks).** The stocks add up to 2,200 bags.

$$\begin{aligned}
\text{cost} &= \text{hiring} + \text{holding} &&\text{put the values in} \\
\text{cost} &= 4(20{,}000) + 2200(50) &&\text{multiply} \\
\text{cost} &= 80{,}000 + 110{,}000 &&\text{add} \\
\text{cost} &= \mathbf{190{,}000}
\end{aligned}$$

**The chase plan's workers (2 marks).** Divide each month's bags by 50, starting from 18 workers.

| Month | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Workers | 10 | 20 | 24 | 30 | 26 |
| Change | −8 | +10 | +4 | +6 | −4 |

That is 20 workers hired and 12 laid off.

**The chase plan's cost (2 marks).**

$$\begin{aligned}
\text{cost} &= \text{hiring} + \text{laying off} + \text{holding} &&\text{put the values in} \\
\text{cost} &= 20(20{,}000) + 12(30{,}000) + 100(50) &&\text{multiply} \\
\text{cost} &= 400{,}000 + 360{,}000 + 5{,}000 &&\text{add} \\
\text{cost} &= \mathbf{765{,}000}
\end{aligned}$$

**Decision (1 mark).** The **level plan** is cheaper: ₦190,000 against ₦765,000. Changing the number of workers costs far more here than storing bags.

**Revise:** [[production-planning-and-inventory-control/09-aggregate-planning|Aggregate Planning]].

</details>

## Question 3

### (a) Setting the stock levels
<!-- q: open id="bc0e58a4" marks="7" -->

A factory uses between 20 and 60 bearings a day, and normally 40. Delivery takes 5 to 9 days, and normally 7. Each order is for 500 bearings, and an emergency delivery takes 2 days. Find the re-order, maximum, minimum and danger levels. (7 marks)

<details><summary>Solution</summary>

**Re-order level (2 marks).** It covers the worst case: the fastest use and the slowest delivery.

$$\begin{aligned}
\text{re-order} &= \text{maximum use} \times \text{maximum lead time} &&\text{put the values in} \\
\text{re-order} &= 60 \times 9 &&\text{multiply} \\
\text{re-order} &= \mathbf{540}
\end{aligned}$$

**Maximum level (2 marks).** It is the most stock there can be: slow use and a fast delivery.

$$\begin{aligned}
\text{maximum} &= \text{re-order} + \text{order size} - (\text{minimum use} \times \text{minimum lead time}) &&\text{put the values in} \\
\text{maximum} &= 540 + 500 - (20 \times 5) &&\text{multiply, then add and subtract} \\
\text{maximum} &= \mathbf{940}
\end{aligned}$$

**Minimum level (2 marks).** It is what is left when a normal order arrives.

$$\begin{aligned}
\text{minimum} &= \text{re-order} - (\text{normal use} \times \text{normal lead time}) &&\text{put the values in} \\
\text{minimum} &= 540 - (40 \times 7) &&\text{multiply, then subtract} \\
\text{minimum} &= \mathbf{260}
\end{aligned}$$

**Danger level (1 mark).** $\text{normal use} \times \text{emergency time} = 40 \times 2 = \mathbf{80}$. Below this, buy in a hurry.

![Stock of bearings falls with use, an order goes out at 540, and 500 bearings arrive when stock reaches 260. The maximum is 940 and the danger level is 80](../../production-planning-and-inventory-control/images/ssg439-m4-levels.svg)

**Revise:** [[production-planning-and-inventory-control/12-inventory-in-manufacturing-and-distribution|Inventory in Manufacturing and Distribution]].

</details>

### (b) ABC analysis
<!-- q: open id="280655e6" marks="8" -->

A store keeps eight items. Classify them using ABC analysis: class A covers the first 70 % of the yearly value, class B the next 20 % or so, and class C the rest.

| Item | Yearly demand | Unit cost (₦) |
| --- | --- | --- |
| P | 2000 | 1.50 |
| Q | 500 | 80 |
| R | 340 | 5 |
| S | 1000 | 10 |
| T | 5000 | 0.50 |
| U | 100 | 300 |
| V | 600 | 8 |
| W | 400 | 20 |

How should the store control each class? (8 marks)

<details><summary>Solution</summary>

**The table.** Yearly value = demand × unit cost, for 3 marks. Ranking and adding up the shares is worth 2 marks **(5 marks)**.

| Rank | Item | Yearly value (₦) | Share | Running total | Class |
| --- | --- | --- | --- | --- | --- |
| 1 | Q | 40,000 | 40.0 % | 40.0 % | **A** |
| 2 | U | 30,000 | 30.0 % | 70.0 % | **A** |
| 3 | S | 10,000 | 10.0 % | 80.0 % | **B** |
| 4 | W | 8,000 | 8.0 % | 88.0 % | **B** |
| 5 | V | 4,800 | 4.8 % | 92.8 % | **C** |
| 6 | P | 3,000 | 3.0 % | 95.8 % | **C** |
| 7 | T | 2,500 | 2.5 % | 98.3 % | **C** |
| 8 | R | 1,700 | 1.7 % | 100.0 % | **C** |
| | **Total** | **100,000** | | | |

**Control (3 marks, 1 each).**

- **A (Q and U):** close control, with frequent checks, careful forecasts and small orders.
- **B (S and W):** normal control, with a check every month or so.
- **C (V, P, T and R):** simple control, with a few large orders and some spare stock.

T has the highest demand but is a C item, because the money matters, not the count.

![The running share of value for eight items in rank order: Q and U reach 70 percent, S and W reach 88 percent, and the last four add only 12 percent](../../production-planning-and-inventory-control/images/ssg439-m4-abc.svg)

**Revise:** [[production-planning-and-inventory-control/15-abc-analysis|ABC Analysis]].

</details>

## Question 4

Five shirt orders go through cutting and then sewing. The times are in hours:

| Order | P | Q | R | S | T |
| --- | --- | --- | --- | --- | --- |
| Cutting | 4 | 7 | 2 | 8 | 6 |
| Sewing | 6 | 3 | 5 | 7 | 9 |

### (a) Johnson's rule
<!-- q: open id="0621bd96" marks="4" -->

Use Johnson's rule to find the order that finishes everything earliest. Show each step. (4 marks)

<details><summary>Solution</summary>

Find the smallest time left. If it is in cutting, that order goes as **early** as possible. If it is in sewing, it goes as **late** as possible.

1. The smallest is 2 (R, cutting), so R goes **first**.
2. Next is 3 (Q, sewing), so Q goes **last**.
3. Next is 4 (P, cutting), so P goes **second**.
4. Next is 6 (T, cutting), so T goes **third**, and S takes the place left.

The steps are worth 3 marks and the sequence 1 **(4 marks)**: **R, P, T, S, Q**.

**Revise:** [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]].

</details>

### (b) The Gantt chart
<!-- q: sketch id="43af91ba" marks="7" -->

The orders are done in the sequence R, P, T, S, Q. Draw a Gantt chart for cutting and sewing, and state the makespan, which is the time when everything is finished. (7 marks)

<details><summary>Solution</summary>

![Gantt chart for the sequence R, P, T, S, Q. Cutting runs without a gap from 0 to 27. Sewing starts at 2 and runs without a gap to 32](../../production-planning-and-inventory-control/images/ssg439-m4-gantt.svg)

| Order | Cutting | Sewing |
| --- | --- | --- |
| R | 0–2 | 2–7 |
| P | 2–6 | 7–13 |
| T | 6–12 | 13–22 |
| S | 12–20 | 22–29 |
| Q | 20–27 | 29–32 |

**What to check in your drawing:**

- There is one row for cutting and one for sewing, above a time axis (1 mark).
- Cutting has no gaps and ends at 27 (2 marks).
- No order starts sewing before its cutting is finished, and sewing does one order at a time (2 marks).
- Sewing runs from 2 to 32 (1 mark).
- The makespan is **32 hours** (1 mark).

In the plain order P, Q, R, S, T it would take 37 hours.

**Revise:** [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]].

</details>

### (c) Choosing a rule for one machine
<!-- q: open id="53fa7137" marks="4" -->

(i) What are the shortest processing time (SPT) and earliest due date (EDD) rules, and what is each one good for? (ii) An order is due in 12 days and still needs 15 days of work. Find its critical ratio, and say what it tells you. (4 marks)

<details><summary>Solution</summary>

**(i) The rules (2 marks).** **SPT** does the shortest job first, so jobs spend the least time waiting on average. **EDD** does the job with the nearest due date first, so the latest job is late by as little as possible.

**(ii) The critical ratio (2 marks).**

$$\begin{aligned}
CR &= \frac{\text{time to due date}}{\text{work remaining}} &&\text{put the values in} \\
CR &= \frac{12}{15} &&\text{divide} \\
CR &= \mathbf{0.8}
\end{aligned}$$

It is below 1, so the order is **behind schedule**. Give it priority, or add overtime.

**Revise:** [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]].

</details>

## Question 5

A fan is assembled from 1 motor and 3 blades. Each motor needs 2 coils. The factory must have 100 fans ready in week 8. Lead time is the time an item takes to arrive or be made:

| Item | Fan | Motor | Blade | Coil |
| --- | --- | --- | --- | --- |
| Lead time (weeks) | 1 | 2 | 1 | 2 |
| In stock | 0 | 30 | 50 | 40 |

### (a) What MRP takes in and gives out
<!-- q: open id="50bf3a3d" marks="4" -->

State three inputs of a material requirements planning (MRP) system, and one output. (4 marks)

<details><summary>Solution</summary>

**Inputs (3 marks, 1 each):**

1. **Master production schedule:** which products are due, how many and when.
2. **Bill of materials:** what goes into each product, and how many.
3. **Inventory records:** what is in stock or on order, and the lead times.

**Output (1 mark):** planned order releases, which say what to order, how many and when. Messages to move or cancel an order also count.

**Revise:** [[production-planning-and-inventory-control/17-material-requirements-planning|Material Requirements Planning]].

</details>

### (b) The product structure
<!-- q: sketch id="881b8a51" marks="3" -->

Draw the bill of materials for the fan as a tree. (3 marks)

<details><summary>Solution</summary>

![Tree for a fan: the fan is at level 0, one motor and three blades are at level 1, and two coils are at level 2 under the motor](../../production-planning-and-inventory-control/images/ssg439-m4-bom.svg)

**What to check in your drawing (3 marks, 1 each):**

- The fan is alone at the top (level 0).
- 1 motor and 3 blades are joined to the fan (level 1).
- 2 coils are joined to the **motor**, not to the fan (level 2).

**Revise:** [[production-planning-and-inventory-control/17-material-requirements-planning|Material Requirements Planning]].

</details>

### (c) When to order, and how many
<!-- q: open id="1bd7dcbb" marks="8" -->

Each item is ordered in exactly the amount needed. Work out how many of each item to order, and in which week. (8 marks)

<details><summary>Solution</summary>

Take away what is in stock, then go back by the lead time. The order week of the parent is the week its parts are needed.

**Fan (1 mark).** 100 are needed in week 8 and none are in stock, so start **100 fans in week 7**.

**Motor (2 marks).** Needed in week 7:

$$\begin{aligned}
\text{net need} &= \text{number per fan} \times \text{fans started} - \text{stock} &&\text{put the values in} \\
\text{net need} &= 1 \times 100 - 30 &&\text{work it out} \\
\text{net need} &= \mathbf{70}
\end{aligned}$$

Lead time is 2 weeks, so order **70 motors in week 5**.

**Blade (2 marks).** Needed in week 7:

$$\begin{aligned}
\text{net need} &= \text{number per fan} \times \text{fans started} - \text{stock} &&\text{put the values in} \\
\text{net need} &= 3 \times 100 - 50 &&\text{work it out} \\
\text{net need} &= \mathbf{250}
\end{aligned}$$

Lead time is 1 week, so order **250 blades in week 6**.

**Coil (3 marks).** Needed in week 5, when the motors are started. Use the **70** motors being made, not 100, because the 30 motors in stock already have their coils.

$$\begin{aligned}
\text{net need} &= \text{number per motor} \times \text{motors started} - \text{stock} &&\text{put the values in} \\
\text{net need} &= 2 \times 70 - 40 &&\text{work it out} \\
\text{net need} &= \mathbf{100}
\end{aligned}$$

Lead time is 2 weeks, so order **100 coils in week 3**.

**Revise:** [[production-planning-and-inventory-control/17-material-requirements-planning|Material Requirements Planning]].

</details>

## Question 6

### (a) Three levels of scheduling
<!-- q: open id="d4c1a11d" marks="6" -->

Explain the three levels of scheduling, with an example of each from a bread factory. (6 marks)

<details><summary>Solution</summary>

Two marks each: 1 for the meaning, 1 for the example **(6 marks)**.

1. **Master scheduling:** which products, how many, and in which week. *Example:* 20,000 family loaves and 8,000 small loaves in week 1.
2. **Operation scheduling:** the order and times of the operations. *Example:* mix at 5 a.m., bake at 7 a.m., slice at 9 a.m.
3. **Detailed scheduling:** every step, with its worker, machine, what it depends on, and some spare time. *Example:* oven 2, run by Musa, takes batch 14 from 7:10 to 7:45, once batch 13 is out.

**Revise:** [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]].

</details>

### (b) Centralised and decentralised dispatching
<!-- q: open id="371cf4e0" marks="4" -->

Compare centralised and decentralised dispatching, and say which one suits a small workshop. (4 marks)

<details><summary>Solution</summary>

**Centralised (1 mark):** one office sends out every order in the plant.

**Decentralised (1 mark):** each department sends out its own orders, inside the overall schedule.

**Comparison (1 mark):** one office sees the whole plant, but it can be slow in a big one. Departments react faster, but they can drift apart.

**A small workshop (1 mark)** suits **centralised** dispatching, because one person can see everything.

**Revise:** [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]], [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

### (c) Waste
<!-- q: open id="f62ab2d1" marks="5" -->

Just-in-time production aims to remove waste. Explain any five of the seven wastes, with an example of each from a restaurant. (5 marks)

<details><summary>Solution</summary>

Any five **(5 marks, 1 each)**:

1. **Overproduction:** cooking 100 plates when 60 will be sold.
2. **Waiting:** waiters stand idle while the rice cooks.
3. **Transport:** food is carried from a kitchen far from the tables.
4. **Over-processing:** decorating a plate that the customer doesn't care about.
5. **Excess stock:** buying so many tomatoes that some go bad.
6. **Motion:** the cook walks across the kitchen for salt each time.
7. **Defects:** burnt food that must be cooked again.

**Revise:** [[production-planning-and-inventory-control/18-jit-and-kanban|Just-in-Time and Kanban]].

</details>

## About this mock exam

The questions are new and follow the format of the 2025/2026 paper: Question 1 for 25 marks, any three others for 15 each, and 2 hours. Every number is checked in `scripts/diagrams/ssg439_mocks.py`, which also draws the new pictures.
