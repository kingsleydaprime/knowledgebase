---
id: 149ca8c4-d99b-5ade-9d17-2ec78e6e938d
kind: exam
minutes: 120
choose: 4
---

# SSG 439 Mock Exam 5

This is a second full practice paper in the format of the 2025/2026 SSG 439 (Production Planning and Inventory Control) exam, with new questions. It covers the remaining topics the past papers left out: line balancing, capacity, quantity discounts, distribution planning, kanban, purchasing and priority rules. It also gives more practice on forecasting. Take it after Mock 4. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Question 1 carries 25 marks and the others 15 each, so the paper is out of 70 marks. Time allowed: **2 hours**, about 40 minutes for Question 1 and 25 minutes for each of the others. The app counts your best four questions, so make sure Question 1 is one of them. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Forecasting with judgement
<!-- q: open id="67252349" marks="4" -->

Describe the Delphi method and the sales-force opinion method. When is each one useful? (4 marks)

<details><summary>Solution</summary>

**Delphi (2 marks).** Experts answer questions separately. They are then shown a summary of all the answers and may change their own, and this repeats until they mostly agree. It suits **new products and long-range forecasts**, where there is no past data.

**Sales-force opinion (2 marks).** Each seller estimates the sales in their own area, and the estimates are added up. It suits **short-term forecasts**, because sellers talk to customers every day. Sellers may guess low so that their targets are easy.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (b) Exponential smoothing
<!-- q: open id="aee9ffa1" marks="6" -->

A shop sold 40, 46, 43, 50 and 48 cartons of milk in weeks 1 to 5. The forecast for week 1 was 40. Use exponential smoothing with $\alpha = 0.4$ to forecast week 6. (6 marks)

<details><summary>Solution</summary>

Each new forecast is the old one, corrected by 0.4 of the last error. Here is week 3 in full **(2 marks)**:

$$\begin{aligned}
F_3 &= F_2 + \alpha(A_2 - F_2) &&\text{put the values in} \\
F_3 &= 40 + 0.4(46 - 40) &&\text{work out the bracket} \\
F_3 &= 40 + 0.4(6) &&\text{multiply, then add} \\
F_3 &= \mathbf{42.4}
\end{aligned}$$

**The whole table (4 marks, 1 for each new forecast from week 2, 4, 5 and 6):**

| Week | Sold $A$ | Forecast $F$ | Error $A - F$ | $0.4 \times$ error |
| --- | --- | --- | --- | --- |
| 1 | 40 | 40 | 0 | 0 |
| 2 | 46 | 40 | 6 | 2.4 |
| 3 | 43 | 42.4 | 0.6 | 0.24 |
| 4 | 50 | 42.64 | 7.36 | 2.944 |
| 5 | 48 | 45.584 | 2.416 | 0.966 |
| **6** | | **46.55** | | |

Expect about **47 cartons** in week 6.

![Milk sales for weeks 1 to 5 as dots, with the smoothed forecast as a line that follows them more slowly and reaches 46.55 in week 6](../../production-planning-and-inventory-control/images/ssg439-m5-smoothing.svg)

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (c) Simple and weighted averages
<!-- q: open id="6a7491a0" marks="3" -->

A phone shop sold 120, 150 and 140 phones in the last three months, oldest first. Forecast next month with (i) a 3-month simple average, and (ii) a weighted average with weights 0.2, 0.3 and 0.5, the largest on the newest month. (3 marks)

<details><summary>Solution</summary>

**(i) Simple (1 mark).**

$$\begin{aligned}
F &= \frac{A_1 + A_2 + A_3}{3} &&\text{put the values in} \\
F &= \frac{120 + 150 + 140}{3} &&\text{add, then divide} \\
F &= \mathbf{136.67}
\end{aligned}$$

**(ii) Weighted (2 marks).**

$$\begin{aligned}
F &= w_1A_1 + w_2A_2 + w_3A_3 &&\text{put the values in} \\
F &= 0.2(120) + 0.3(150) + 0.5(140) &&\text{multiply} \\
F &= 24 + 45 + 70 &&\text{add} \\
F &= \mathbf{139}
\end{aligned}$$

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (d) A trend line
<!-- q: open id="edd9875a" marks="8" -->

A solar company's sales for seven years are:

| Year | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sales (100 panels) | 10 | 12 | 15 | 18 | 19 | 22 | 23 |

Find the least-squares trend line, and forecast year 10. Why should you trust this forecast less than one for year 8? (8 marks)

<details><summary>Solution</summary>

**The table (2 marks).** The year is $x$ and the sales are $Y$.

| $x$ | $Y$ | $xY$ | $x^2$ |
| --- | --- | --- | --- |
| 1 | 10 | 10 | 1 |
| 2 | 12 | 24 | 4 |
| 3 | 15 | 45 | 9 |
| 4 | 18 | 72 | 16 |
| 5 | 19 | 95 | 25 |
| 6 | 22 | 132 | 36 |
| 7 | 23 | 161 | 49 |
| **28** | **119** | **539** | **140** |

**The slope (2 marks).**

$$\begin{aligned}
b &= \frac{n\sum xY - \sum x\sum Y}{n\sum x^2 - (\sum x)^2} &&\text{put the totals in} \\
b &= \frac{7(539) - 28(119)}{7(140) - 28^2} &&\text{work out the top and the bottom} \\
b &= \frac{441}{196} &&\text{divide} \\
b &= \mathbf{2.25}
\end{aligned}$$

**The intercept (1 mark).** The means are $\bar Y = 17$ and $\bar x = 4$.

$$\begin{aligned}
a &= \bar Y - b\bar x &&\text{put the values in} \\
a &= 17 - 2.25(4) &&\text{multiply, then subtract} \\
a &= \mathbf{8}
\end{aligned}$$

**Year 10 (2 marks).**

$$\begin{aligned}
Y &= a + bx &&\text{put } x = 10 \text{ in} \\
Y &= 8 + 2.25(10) &&\text{multiply, then add} \\
Y &= \mathbf{30.5}
\end{aligned}$$

That is about **3,050 panels**.

**Trust (1 mark).** Year 10 is further from the data. The trend may change before then, for example if prices or government policy change.

![Solar panel sales for years 1 to 7 with the trend line Y = 8 + 2.25x, drawn dashed after year 7 up to 30.5 at year 10](../../production-planning-and-inventory-control/images/ssg439-m5-trend.svg)

**Revise:** [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]].

</details>

### (e) Economic indicators
<!-- q: open id="fed64718" marks="4" -->

What is an economic indicator? Explain leading, lagging and coincident indicators, and say which one is best for forecasting. (4 marks)

<details><summary>Solution</summary>

**Meaning (1 mark).** An economic indicator is a published figure that moves with your sales, such as employment or prices.

**The three types (2 marks; take off 1 if one is missing):**

- **Leading:** it changes *before* your sales do. More building permits today mean more cement sold later.
- **Coincident:** it changes *at the same time* as your sales.
- **Lagging:** it changes *after* your sales have changed.

**Best for forecasting (1 mark):** the **leading** one, because it warns you in time to act.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

## Question 2

A line that assembles radios works 450 minutes a day and must make 50 radios a day. The tasks are:

| Task | A | B | C | D | E | F | G |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Time (min) | 4 | 5 | 3 | 6 | 2 | 4 | 5 |
| Must follow | none | A | A | B | C | D, E | F |

### (a) Cycle time and stations
<!-- q: open id="f9c1fb03" marks="4" -->

Find the cycle time and the smallest possible number of workstations. (4 marks)

<details><summary>Solution</summary>

**Cycle time (2 marks).** It is the time each station has for one radio.

$$\begin{aligned}
C &= \frac{\text{time available}}{\text{output needed}} &&\text{put the values in} \\
C &= \frac{450}{50} &&\text{divide} \\
C &= \mathbf{9}
\end{aligned}$$

So each station has 9 minutes.

**Stations (2 marks).** The task times add up to 29 minutes.

$$\begin{aligned}
N_{\min} &= \frac{\sum t}{C} &&\text{put the values in} \\
N_{\min} &= \frac{29}{9} &&\text{divide} \\
N_{\min} &= 3.22 &&\text{round up, because part of a station is still a station} \\
N_{\min} &= \mathbf{4}
\end{aligned}$$

**Revise:** [[production-planning-and-inventory-control/11-assembly-line-balancing|Assembly Line Balancing]].

</details>

### (b) The precedence diagram
<!-- q: sketch id="4445a678" marks="3" -->

Draw the precedence diagram. (3 marks)

<details><summary>Solution</summary>

![Precedence diagram: A leads to B and C, B leads to D, C leads to E, D and E lead to F, and F leads to G. Stations are A and B, C and D, E and F, and G](../../production-planning-and-inventory-control/images/ssg439-m5-precedence.svg)

**What to check in your drawing (3 marks, 1 each):**

- A splits into two paths: A to B to D, and A to C to E.
- D and E both point to F, and F points to G.
- Each task has its time beside it.

The coloured groups are the stations of part (c). You don't need them here.

**Revise:** [[production-planning-and-inventory-control/11-assembly-line-balancing|Assembly Line Balancing]].

</details>

### (c) Balancing the line
<!-- q: open id="e9dffb28" marks="5" -->

The cycle time is 9 minutes. Use the largest-candidate rule to put the tasks into stations. (5 marks)

<details><summary>Solution</summary>

At each station, take the **longest** task that is allowed and still fits. The method is worth 1 mark and each station 1 **(5 marks)**.

| Station | Tasks | Why | Time used | Idle |
| --- | --- | --- | --- | --- |
| 1 | A, B | only A can start; then B (5) is longer than C (3), and it fits | 9 | 0 |
| 2 | D, C | D (6) is longest; then C (3) fits | 9 | 0 |
| 3 | E, F | E is the only one ready; then F (4) fits; G (5) doesn't | 6 | 3 |
| 4 | G | the last task | 5 | 4 |

**Revise:** [[production-planning-and-inventory-control/11-assembly-line-balancing|Assembly Line Balancing]].

</details>

### (d) How well balanced is it?
<!-- q: open id="b5f1d0ac" marks="3" -->

The line has 4 stations, a cycle time of 9 minutes and 29 minutes of work for each radio. Find its efficiency and balance delay. (3 marks)

<details><summary>Solution</summary>

**Efficiency (2 marks).**

$$\begin{aligned}
\text{efficiency} &= \frac{\sum t}{N \times C} &&\text{put the values in} \\
\text{efficiency} &= \frac{29}{4 \times 9} &&\text{divide} \\
\text{efficiency} &= \mathbf{0.806}
\end{aligned}$$

That is **80.6 %**.

**Balance delay (1 mark).** It is the idle share: $100 - 80.6 = \mathbf{19.4}$ %. The 7 idle minutes out of 36 give the same answer.

**Revise:** [[production-planning-and-inventory-control/11-assembly-line-balancing|Assembly Line Balancing]].

</details>

## Question 3

### (a) Utilisation and efficiency
<!-- q: open id="eafe2d0e" marks="4" -->

A bakery oven is designed for 200 loaves an hour. With cleaning and changeovers, 160 an hour is the most it can really do. Last week it made 136 an hour. Find its utilisation and efficiency, and say what each one compares. (4 marks)

<details><summary>Solution</summary>

**Utilisation (2 marks)** compares the output with the **design**.

$$\begin{aligned}
\text{utilisation} &= \frac{\text{actual output}}{\text{design capacity}} &&\text{put the values in} \\
\text{utilisation} &= \frac{136}{200} &&\text{divide} \\
\text{utilisation} &= \mathbf{0.68}
\end{aligned}$$

**Efficiency (2 marks)** compares the output with what is **really possible**.

$$\begin{aligned}
\text{efficiency} &= \frac{\text{actual output}}{\text{effective capacity}} &&\text{put the values in} \\
\text{efficiency} &= \frac{136}{160} &&\text{divide} \\
\text{efficiency} &= \mathbf{0.85}
\end{aligned}$$

So utilisation is **68 %** and efficiency is **85 %**.

**Revise:** [[production-planning-and-inventory-control/10-capacity-planning|Capacity Planning]].

</details>

### (b) A load that doesn't fit
<!-- q: open id="801ed0cd" marks="7" -->

A workshop has 4 machines and works 2 shifts of 8 hours, 5 days a week. The machines run for 90 % of that time. The planned work is 250, 320, 270 and 300 machine hours in weeks 1 to 4. (i) Find the hours available each week. (ii) Which weeks are overloaded? (iii) Can the work be moved so that every week fits? (7 marks)

<details><summary>Solution</summary>

**(i) Hours available (2 marks).**

$$\begin{aligned}
\text{hours} &= \text{machines} \times \text{shifts} \times \text{hours} \times \text{days} \times \text{running share} &&\text{put the values in} \\
\text{hours} &= 4 \times 2 \times 8 \times 5 \times 0.9 &&\text{multiply} \\
\text{hours} &= \mathbf{288}
\end{aligned}$$

**(ii) Overloaded weeks (2 marks).**

| Week | Work | Available | Difference |
| --- | --- | --- | --- |
| 1 | 250 | 288 | 38 spare |
| 2 | 320 | 288 | **32 over** |
| 3 | 270 | 288 | 18 spare |
| 4 | 300 | 288 | **12 over** |

**(iii) Moving the work (3 marks).** Check the total first: the work is 1,140 hours, and there are $4 \times 288 = 1152$. It fits in total, so moving work can solve it.

- Move 32 hours from week 2 back to week 1, which becomes 282.
- Move 12 hours from week 4 back to week 3, which becomes 282.

Now the weeks are 282, 288, 282 and 288, and **every week fits**. Work moves *earlier*, so nothing is late.

![Planned machine hours for four weeks against 288 available. Weeks 2 and 4 are over the line by 32 and 12 hours, and arrows move that work to weeks 1 and 3](../../production-planning-and-inventory-control/images/ssg439-m5-load.svg)

**Revise:** [[production-planning-and-inventory-control/10-capacity-planning|Capacity Planning]].

</details>

### (c) When to add capacity
<!-- q: open id="f0dc47b2" marks="4" -->

A sachet-water company expects demand to grow for years. Explain the lead, lag and match strategies for adding capacity, and say which one suits a company that can't afford idle machines. (4 marks)

<details><summary>Solution</summary>

- **Lead (1 mark):** add machines *before* demand grows. You are never short, but some machines stand idle.
- **Lag (1 mark):** add machines only *after* demand has grown. Nothing is idle, but you lose some sales.
- **Match (1 mark):** add a little at a time, as demand grows.

**Lag** suits a company that can't afford idle machines **(1 mark)**.

**Revise:** [[production-planning-and-inventory-control/10-capacity-planning|Capacity Planning]].

</details>

## Question 4

### (a) What the EOQ takes for granted
<!-- q: open id="9b93de39" marks="4" -->

State four assumptions of the economic order quantity (EOQ) model. Which of its assumptions fails when a supplier gives a discount for large orders? (4 marks)

<details><summary>Solution</summary>

**Any four (3 marks; take off 1 for each one missing):** demand is known and constant; lead time is known and constant; the whole order arrives at once; the ordering cost is fixed; the holding cost is fixed; there are no shortages; there are no quantity discounts.

**The one that fails (1 mark):** no quantity discounts. The price now depends on the order size, so the cost of the goods must be part of the comparison.

**Revise:** [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]].

</details>

### (b) Should we take the discount?
<!-- q: open id="efaaf73f" marks="11" -->

A hotel uses 2,400 light bulbs a year. Each order costs ₦2,700, and holding a bulb for a year costs 20 % of its price. The supplier's prices are:

| Bulbs in an order | 1–399 | 400–799 | 800 or more |
| --- | --- | --- | --- |
| Price of a bulb (₦) | 500 | 480 | 470 |

How many bulbs should the hotel order each time? (11 marks)

<details><summary>Solution</summary>

$D = 2400$ and $S = 2700$. The holding cost $H$ is 20 % of the price $C$, so it changes with the price.

**Step 1: the EOQ at each price (5 marks).** Start with the lowest price, ₦470, where $H = 0.2 \times 470 = 94$.

$$\begin{aligned}
Q^* &= \sqrt{\frac{2DS}{H}} &&\text{put the values in} \\
Q^* &= \sqrt{\frac{2 \times 2400 \times 2700}{94}} &&\text{work it out} \\
Q^* &= \mathbf{371.3}
\end{aligned}$$

The ₦470 price needs 800 bulbs, so this size is not allowed. Next, ₦480, where $H = 96$:

$$\begin{aligned}
Q^* &= \sqrt{\frac{2DS}{H}} &&\text{put the values in} \\
Q^* &= \sqrt{\frac{2 \times 2400 \times 2700}{96}} &&\text{work it out} \\
Q^* &= \mathbf{367.4}
\end{aligned}$$

This price needs 400, so it is not allowed either. Last, ₦500, where $H = 100$:

$$\begin{aligned}
Q^* &= \sqrt{\frac{2DS}{H}} &&\text{put the values in} \\
Q^* &= \sqrt{\frac{2 \times 2400 \times 2700}{100}} &&\text{work it out} \\
Q^* &= \mathbf{360}
\end{aligned}$$

360 is between 1 and 399, so it is **allowed**.

**Step 2: the yearly cost of each choice (5 marks).** Compare 360 with the smallest order that earns each discount, 400 and 800.

$$\begin{aligned}
TC(360) &= \frac{Q}{2}H + \frac{D}{Q}S + DC &&\text{put the values in} \\
TC(360) &= \frac{360}{2}(100) + \frac{2400}{360}(2700) + 2400(500) &&\text{work out each part} \\
TC(360) &= 18{,}000 + 18{,}000 + 1{,}200{,}000 &&\text{add} \\
TC(360) &= \mathbf{1{,}236{,}000}
\end{aligned}$$

$$\begin{aligned}
TC(400) &= \frac{Q}{2}H + \frac{D}{Q}S + DC &&\text{put the values in} \\
TC(400) &= \frac{400}{2}(96) + \frac{2400}{400}(2700) + 2400(480) &&\text{work out each part} \\
TC(400) &= 19{,}200 + 16{,}200 + 1{,}152{,}000 &&\text{add} \\
TC(400) &= \mathbf{1{,}187{,}400}
\end{aligned}$$

$$\begin{aligned}
TC(800) &= \frac{Q}{2}H + \frac{D}{Q}S + DC &&\text{put the values in} \\
TC(800) &= \frac{800}{2}(94) + \frac{2400}{800}(2700) + 2400(470) &&\text{work out each part} \\
TC(800) &= 37{,}600 + 8{,}100 + 1{,}128{,}000 &&\text{add} \\
TC(800) &= \mathbf{1{,}173{,}700}
\end{aligned}$$

**Decision (1 mark).** Order **800 bulbs** at a time, which is 3 orders a year. It saves ₦62,300 a year compared with ordering 360.

![Yearly cost for three choices of order size: 1,236,000 naira at 360 bulbs, 1,187,400 at 400 bulbs, and the lowest, 1,173,700, at 800 bulbs](../../production-planning-and-inventory-control/images/ssg439-m5-discount.svg)

**Revise:** [[production-planning-and-inventory-control/16-purchasing|Purchasing]].

</details>

## Question 5

### (a) Planning a depot
<!-- q: open id="e0cc6ea8" marks="8" -->

A depot in Kano has 220 crates of malt drink. It must never plan to have fewer than 30, which is its safety stock. It orders 250 crates at a time from Lagos, and a delivery takes 1 week. The forecast is:

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Forecast | 90 | 100 | 110 | 100 | 120 | 110 |

Prepare the depot's distribution requirements plan. In which weeks must it place its orders? (8 marks)

<details><summary>Solution</summary>

Take each week's forecast from the stock. If the stock would fall **below 30**, plan for 250 crates to arrive that week.

$$\begin{aligned}
\text{closing stock} &= \text{opening stock} + \text{receipts} - \text{forecast} &&\text{put week 3's values in, with no delivery} \\
\text{closing stock} &= 30 + 0 - 110 &&\text{work it out} \\
\text{closing stock} &= -80 &&\text{too low, so add a delivery} \\
\text{closing stock} &= 30 + 250 - 110 &&\text{work it out again} \\
\text{closing stock} &= \mathbf{170}
\end{aligned}$$

**The plan (6 marks, 1 for each week):**

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Forecast | 90 | 100 | 110 | 100 | 120 | 110 |
| Arrives | | | **250** | | **250** | |
| Closing stock | 130 | 30 | 170 | 70 | 200 | 90 |
| Order placed | | **250** | | **250** | | |

**When to order (2 marks).** Delivery takes 1 week, so it orders **250 in week 2** and **250 in week 4**.

In week 2 the stock is exactly 30. That is allowed, so nothing needs to arrive that week.

![Closing stock at the Kano depot for six weeks: 130, 30, 170, 70, 200 and 90 crates. Deliveries of 250 arrive in weeks 3 and 5, and stock never falls below the safety line of 30](../../production-planning-and-inventory-control/images/ssg439-m5-drp.svg)

**Revise:** [[production-planning-and-inventory-control/19-distribution-requirements-planning|Distribution Requirements Planning]].

</details>

### (b) Stock along the chain
<!-- q: open id="bca80954" marks="3" -->

(i) What is echelon inventory? (ii) What is the bullwhip effect? (3 marks)

<details><summary>Solution</summary>

**(i) (1 mark).** The echelon inventory of a warehouse is its own stock **plus all the stock further down the chain**: on the trucks and in the depots it supplies.

**(ii) (2 marks).** The bullwhip effect is when a small change in what customers buy becomes a bigger and bigger change in orders as you move up the chain. For example, shops sell 5 % more, depots order 10 % more to be safe, and the factory sees orders jump by 20 %.

**Revise:** [[production-planning-and-inventory-control/19-distribution-requirements-planning|Distribution Requirements Planning]].

</details>

### (c) How many kanbans?
<!-- q: open id="100b6b33" marks="4" -->

A kanban is a card that allows one container of parts to be made. A workshop uses 400 parts a day. Refilling a container takes half a day, a container holds 30 parts, and the safety factor is 20 %. (i) How many kanbans are needed? (ii) Is this a push or a pull system, and why? (4 marks)

<details><summary>Solution</summary>

**(i) (3 marks).**

$$\begin{aligned}
N &= \frac{d \times L \times (1 + \alpha)}{C} &&\text{put the values in} \\
N &= \frac{400 \times 0.5 \times 1.2}{30} &&\text{work out the top} \\
N &= \frac{240}{30} &&\text{divide} \\
N &= \mathbf{8}
\end{aligned}$$

**(ii) (1 mark).** It is a **pull** system. Nothing is made until a container has been used and its card comes back.

**Revise:** [[production-planning-and-inventory-control/18-jit-and-kanban|Just-in-Time and Kanban]].

</details>

## Question 6

### (a) Which job first?
<!-- q: open id="153feb7c" marks="9" -->

Four printing jobs wait for one machine:

| Job | V | W | X | Y |
| --- | --- | --- | --- | --- |
| Time (days) | 5 | 3 | 8 | 2 |
| Due day | 7 | 12 | 14 | 5 |

Put them in order by shortest processing time (SPT) and then by earliest due date (EDD). For each rule, find the mean flow time, the mean lateness and the number of late jobs. Which rule should the printer use, and why? (9 marks)

<details><summary>Solution</summary>

The **flow time** of a job is the day it finishes. Its **lateness** is how many days it finishes after its due day, or 0 if it is on time.

**SPT: Y, W, V, X (3 marks).**

| Job | Time | Finishes | Due | Late |
| --- | --- | --- | --- | --- |
| Y | 2 | 2 | 5 | 0 |
| W | 3 | 5 | 12 | 0 |
| V | 5 | 10 | 7 | 3 |
| X | 8 | 18 | 14 | 4 |
| **Total** | | **35** | | **7** |

**EDD: Y, V, W, X (3 marks).**

| Job | Time | Finishes | Due | Late |
| --- | --- | --- | --- | --- |
| Y | 2 | 2 | 5 | 0 |
| V | 5 | 7 | 7 | 0 |
| W | 3 | 10 | 12 | 0 |
| X | 8 | 18 | 14 | 4 |
| **Total** | | **37** | | **4** |

**Comparison (2 marks).** Divide each total by the 4 jobs.

| Rule | Mean flow time | Mean lateness | Late jobs |
| --- | --- | --- | --- |
| SPT | 35 ÷ 4 = **8.75** days | 7 ÷ 4 = **1.75** days | 2 |
| EDD | 37 ÷ 4 = **9.25** days | 4 ÷ 4 = **1** day | 1 |

**Decision (1 mark).** Use **EDD**. Only one customer gets a late job instead of two, and the average job takes only half a day longer.

![Bars for the four jobs under SPT and EDD. Under SPT, jobs V and X finish after their due days. Under EDD only X does](../../production-planning-and-inventory-control/images/ssg439-m5-rules.svg)

**Revise:** [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]].

</details>

### (b) Buying materials
<!-- q: open id="e71623f6" marks="6" -->

(i) State the five "rights" of purchasing. (ii) A factory needs new motors. List the main steps in buying them, from the first request to payment. (6 marks)

<details><summary>Solution</summary>

**(i) (2 marks; take off half a mark for each one missing).** The right **quality**, **quantity**, **time**, **price** and **source** (supplier).

**(ii) (4 marks, half a mark each):**

1. The store or department sends a **purchase requisition**.
2. Describe exactly what is needed, how many and by when.
3. Choose possible suppliers and ask for their prices.
4. Compare the offers, and pick one.
5. Send the **purchase order**.
6. **Follow up**, so that delivery is on time.
7. **Receive and inspect** the motors.
8. Check the **invoice** against the order, and pay.

**Revise:** [[production-planning-and-inventory-control/16-purchasing|Purchasing]].

</details>

## About this mock exam

The questions are new and follow the format of the 2025/2026 paper: Question 1 for 25 marks, any three others for 15 each, and 2 hours. Every number is checked in `scripts/diagrams/ssg439_mocks.py`, which also draws the new pictures.
