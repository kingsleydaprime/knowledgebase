---
id: 58f823be-281c-5610-86f9-2c84dd24012e
kind: exam
minutes: 120
choose: 3
---

# SSG 439 Mock Exam 2: The 2024/2025 Paper

This is the real 2024/2025 SSG 439 (Production Planning and Inventory Control) exam, set out as a timed paper. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any 3 of the 5 questions**. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, 40 minutes a question. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Just-in-Time
<!-- q: open id="137ec9e1" marks="8" -->

Explain the Just-in-Time (JIT) inventory system. What are its advantages and disadvantages? (8 marks)

<details><summary>Solution</summary>

**What it is (2 marks).** Just-in-time means making and delivering only what is needed, when it is needed, in the amount needed. It started at Toyota, and its aim is to remove waste.

It is a **pull** system. Nothing is made until the next stage uses something and asks for more, the way a shop refills a shelf only after customers have bought from it.

![A pull loop: the user of the parts empties a container and sends its card back, and the card allows the maker to fill exactly one more container](../../production-planning-and-inventory-control/images/ssg439-kanban.svg)

**Advantages (3 marks, 1 for each of any three):**

1. **Less stock**, so less money is tied up and less space is used.
2. **Better quality**, because a fault shows at once instead of hiding in a pile of stock.
3. **Shorter lead times**, because work doesn't wait in queues.
4. **Less waste**, because goods don't spoil or go out of date.

**Disadvantages (3 marks, 1 for each of any three):**

1. **One late delivery can stop production**, because there is no spare stock.
2. It needs **reliable suppliers and transport**.
3. It needs **steady demand**. A sudden big order can cause a stock-out.
4. It is **costly to introduce**, because set-ups, layout and habits must change.

**Revise:** [[production-planning-and-inventory-control/18-jit-and-kanban|Just-in-Time and Kanban]].

</details>

### (b) The EOQ model
<!-- q: open id="7d23174a" marks="7" -->

What is the Economic Order Quantity (EOQ) model, and what are its key assumptions? (7 marks)

<details><summary>Solution</summary>

**The model (3 marks).** The economic order quantity is the order size that makes the yearly cost of ordering plus holding stock as small as possible. Small orders cost more in ordering, and big orders cost more in storage. The EOQ is the point where the two costs are equal:

$$Q^* = \sqrt{\frac{2DS}{H}}$$

$D$ is the demand in a year, $S$ is the cost of one order, and $H$ is the cost of holding one unit for a year.

**Assumptions (4 marks, 1 for each of any four):**

1. Demand is known and constant.
2. Lead time, the wait between ordering and receiving, is known and constant.
3. The whole order arrives at once.
4. The cost of an order is fixed, whatever its size.
5. The holding cost per unit is fixed.
6. No shortages are allowed.
7. There are no discounts for buying more.

**Revise:** [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]].

</details>

### (c) An order size
<!-- q: open id="2a174797" marks="5" -->

A company has an annual demand of 10,000 units for a product. The ordering cost is ₦50 per order, and the holding cost is ₦2 per unit per year. (i) Calculate the EOQ. (ii) How many orders will the company place each year? (5 marks)

<details><summary>Solution</summary>

**(i) The EOQ (3 marks).** $D = 10{,}000$, $S = 50$, $H = 2$, $Q^* = {?}$

$$\begin{aligned}
Q^* &= \sqrt{\frac{2DS}{H}} &&\text{put the values in} \\
Q^* &= \sqrt{\frac{2 \times 10{,}000 \times 50}{2}} &&\text{work out the fraction} \\
Q^* &= \sqrt{500{,}000} &&\text{take the root} \\
Q^* &= \mathbf{707.1}
\end{aligned}$$

Order about **707 units** each time.

**(ii) Orders a year (2 marks).**

$$\begin{aligned}
N &= \frac{D}{Q^*} &&\text{put the values in} \\
N &= \frac{10{,}000}{707.1} &&\text{divide} \\
N &= \mathbf{14.1}
\end{aligned}$$

That is about **14 orders** a year.

![Yearly cost against order size: the holding cost rises, the ordering cost falls, and the total is lowest at 707 units, where they meet](../../production-planning-and-inventory-control/images/ssg439-eoq-costs.svg)

**Revise:** [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]].

</details>

## Question 2

### (a) Too much stock in a food plant
<!-- q: open id="77d3ec09" marks="12" -->

A food processing plant struggles with excess inventory of finished goods and raw materials, leading to high holding costs and product spoilage. How would you redesign their production planning to align with real-time demand? (12 marks)

<details><summary>Solution</summary>

**The problem (2 marks).** The plant makes and buys to a fixed plan, whatever customers are buying. The redesign must let real sales decide what is made and what is bought.

**The redesign (10 marks, 2 for each of any five: 1 for the change, 1 for how it helps):**

1. **Forecast from real sales.** Take daily sales from shops and distributors, and update the forecast every week. The plan then follows what people are buying now.
2. **Let demand pull production.** Make small batches, and refill only what has been sold. Shorter cleaning and changeover times make small batches affordable.
3. **Plan raw materials with MRP.** Material requirements planning works back from the production schedule, so flour or tomatoes arrive just before they are used.
4. **Issue by expiry date.** First expired, first out (FEFO) means the oldest food leaves first, so less of it spoils.
5. **Classify the stock.** ABC analysis finds the few items that hold most of the money. Control those, and the ones that spoil quickly, most tightly.
6. **Work with suppliers.** Ask for smaller, more frequent deliveries.
7. **See the stock live.** A shared computer system with barcodes shows what is on hand, so nobody re-orders what is already there.
8. **Meet every month.** Sales, production and purchasing agree on one plan.

**An example answer in one line:** if shops sold 900 packs of juice today, tomorrow's plan makes about 900 packs, and only the fruit for those packs is ordered.

**Revise:** [[production-planning-and-inventory-control/18-jit-and-kanban|Just-in-Time and Kanban]], [[production-planning-and-inventory-control/17-material-requirements-planning|Material Requirements Planning]], [[production-planning-and-inventory-control/15-abc-analysis|ABC Analysis]].

</details>

### (b) Raw materials
<!-- q: open id="1cf4f0ce" marks="8" -->

A factory uses 5,000 units of raw materials per year. The cost of placing an order is ₦40, and the annual holding cost is ₦5 per unit. (i) Calculate the EOQ. (ii) Find the total cost of inventory management. (8 marks)

<details><summary>Solution</summary>

$D = 5000$, $S = 40$, $H = 5$.

**(i) The EOQ (4 marks).**

$$\begin{aligned}
Q^* &= \sqrt{\frac{2DS}{H}} &&\text{put the values in} \\
Q^* &= \sqrt{\frac{2 \times 5000 \times 40}{5}} &&\text{work out the fraction} \\
Q^* &= \sqrt{80{,}000} &&\text{take the root} \\
Q^* &= \mathbf{282.8}
\end{aligned}$$

Order about **283 units** each time.

**(ii) The total cost (4 marks).** On average, half an order is in the store.

$$\begin{aligned}
TC &= \frac{Q}{2}H + \frac{D}{Q}S &&\text{put the values in} \\
TC &= \frac{282.8}{2}(5) + \frac{5000}{282.8}(40) &&\text{work out each part} \\
TC &= 707.1 + 707.1 &&\text{add} \\
TC &= \mathbf{1414.2}
\end{aligned}$$

The total is about **₦1,414 a year**. The two parts are equal, which is a good check that the EOQ is right. No unit price is given, so the cost of buying the materials isn't included.

![Yearly cost against order size for 5,000 units a year: holding and ordering cost meet at 283 units, where each is 707 naira and the total is lowest at 1,414 naira](../../production-planning-and-inventory-control/images/ssg439-m2-eoq.svg)

**Revise:** [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]].

</details>

## Question 3

### (a) A supply chain for a new product
<!-- q: open id="6063b8bc" marks="6" -->

A company is designing a supply chain for a new product with high demand uncertainty, high product value-to-weight ratio, short product life cycle and high transportation costs. Propose an appropriate supply chain designs for this product. (6 marks)

<details><summary>Solution</summary>

**The design (1 mark):** a **responsive (agile)** supply chain, one built to react quickly instead of one built to be cheap. A new phone is a product like this.

**Its features (5 marks, 1 each):**

1. **Keep stock in one central place.** High demand in one city cancels low demand in another, so less spare stock is needed.
2. **Send it by air from there.** The product is light for its price, so fast transport is a small part of its value.
3. **Finish the product late.** Keep a general version, and add the final colour or language only when orders come. This is called postponement.
4. **Use flexible suppliers and small batches**, so little is left over when the product goes out of date.
5. **Share daily sales with suppliers**, so that everyone reacts to real demand.

![One central store holds the stock and sends it by air to Lagos, Abuja, Kano and Port Harcourt, while daily sales figures go back to the store](../../production-planning-and-inventory-control/images/ssg439-m2-hub.svg)

**Revise:** [[production-planning-and-inventory-control/19-distribution-requirements-planning|Distribution Requirements Planning]].

</details>

### (b) A 3-month moving average
<!-- q: open id="92995cd7" marks="9" -->

The production data for a toothpaste manufacturing company is given below.

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Orders | blank | 90 | 110 | 120 | 90 | 150 | 140 | 120 | 100 | 110 | 120 |

Compute the 3-month moving average from April to November. (9 marks)

<details><summary>Solution</summary>

**The method (1 mark).** Take each month with the two before it. April is the first month that has three values:

$$\begin{aligned}
MA_{\text{Apr}} &= \frac{A_{\text{Feb}} + A_{\text{Mar}} + A_{\text{Apr}}}{3} &&\text{put the orders in} \\
MA_{\text{Apr}} &= \frac{90 + 110 + 120}{3} &&\text{add, then divide} \\
MA_{\text{Apr}} &= \mathbf{106.67}
\end{aligned}$$

**All eight values (8 marks, 1 each):**

| Month | Three months added | Sum | Average |
| --- | --- | --- | --- |
| April | 90 + 110 + 120 | 320 | **106.67** |
| May | 110 + 120 + 90 | 320 | **106.67** |
| June | 120 + 90 + 150 | 360 | **120.00** |
| July | 90 + 150 + 140 | 380 | **126.67** |
| August | 150 + 140 + 120 | 410 | **136.67** |
| September | 140 + 120 + 100 | 360 | **120.00** |
| October | 120 + 100 + 110 | 330 | **110.00** |
| November | 100 + 110 + 120 | 330 | **110.00** |

**If you use the averages as forecasts,** each one belongs to the *next* month: 106.67 is the forecast for May, and so on up to 110.00 for November. April then has no forecast, because January is blank. Say which way you are using, and either earns the marks.

![Monthly toothpaste orders from February to November as bars, with the 3-month moving average as a smoother line from April to November](../../production-planning-and-inventory-control/images/ssg439-m2-moving.svg)

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

### (c) A weighted moving average
<!-- q: open id="5ff965c3" marks="5" -->

The toothpaste company's orders were 120 in August, 100 in September and 110 in October. Suppose that the weights of the orders for August, September and October are 17 %, 33 % and 50 % respectively; compute the 3-month weighted moving average for November. (5 marks)

<details><summary>Solution</summary>

The weights add up to 100 %, so no division is needed. **The formula and values are worth 3 marks and the answer 2 (5 marks).**

$$\begin{aligned}
F_{\text{Nov}} &= w_1A_{\text{Aug}} + w_2A_{\text{Sep}} + w_3A_{\text{Oct}} &&\text{put the values in} \\
F_{\text{Nov}} &= 0.17(120) + 0.33(100) + 0.50(110) &&\text{multiply} \\
F_{\text{Nov}} &= 20.4 + 33 + 55 &&\text{add} \\
F_{\text{Nov}} &= \mathbf{108.4}
\end{aligned}$$

Expect about **108 orders** in November.

**Revise:** [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

</details>

## Question 4

### (a) The master production schedule
<!-- q: open id="8259fa2c" marks="6" -->

What is a Master Production Schedule? (6 marks)

<details><summary>Solution</summary>

**Definition (2 marks).** A master production schedule (MPS) states **which end products** will be made, **how many** of each, and **in which period**, usually week by week.

**What it does (2 marks).** It breaks the total monthly plan into real products and weeks. It then drives material requirements planning, which works out the parts to order.

**Example (2 marks).** A factory that makes 700 fans in a month:

| Week | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Table fans | 200 | 0 | 200 | 0 |
| Ceiling fans | 0 | 150 | 0 | 150 |

**Revise:** [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]].

</details>

### (b) Forecasting bitters
<!-- q: open id="929c9eb1" marks="14" -->

The production data from a bitters manufacturer is given:

| Period | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Demand | 37 | 40 | 41 | 37 | 45 | 50 | 43 | 47 | 56 | 52 | 55 | 54 |

Use simple linear regression to forecast the demand for the 13th period. (14 marks)

<details><summary>Solution</summary>

**The table (5 marks).** The period is $x$ and the demand is $Y$.

| $x$ | $Y$ | $xY$ | $x^2$ |
| --- | --- | --- | --- |
| 1 | 37 | 37 | 1 |
| 2 | 40 | 80 | 4 |
| 3 | 41 | 123 | 9 |
| 4 | 37 | 148 | 16 |
| 5 | 45 | 225 | 25 |
| 6 | 50 | 300 | 36 |
| 7 | 43 | 301 | 49 |
| 8 | 47 | 376 | 64 |
| 9 | 56 | 504 | 81 |
| 10 | 52 | 520 | 100 |
| 11 | 55 | 605 | 121 |
| 12 | 54 | 648 | 144 |
| **78** | **557** | **3867** | **650** |

**The slope (4 marks).** It is how much demand grows each period.

$$\begin{aligned}
b &= \frac{n\sum xY - \sum x\sum Y}{n\sum x^2 - (\sum x)^2} &&\text{put the totals in} \\
b &= \frac{12(3867) - 78(557)}{12(650) - 78^2} &&\text{work out the top and the bottom} \\
b &= \frac{2958}{1716} &&\text{divide} \\
b &= \mathbf{1.724}
\end{aligned}$$

**The intercept (3 marks).** The means are $\bar Y = 46.42$ and $\bar x = 6.5$.

$$\begin{aligned}
a &= \bar Y - b\bar x &&\text{put the values in} \\
a &= 46.42 - 1.724(6.5) &&\text{multiply, then subtract} \\
a &= \mathbf{35.21}
\end{aligned}$$

**The forecast (2 marks).**

$$\begin{aligned}
Y &= a + bx &&\text{put } x = 13 \text{ in} \\
Y &= 35.21 + 1.724(13) &&\text{multiply, then add} \\
Y &= \mathbf{57.6}
\end{aligned}$$

Demand in the 13th period should be about **58 units**.

![Bitters demand for periods 1 to 12 with the trend line Y = 35.21 + 1.724x, which reaches 57.6 at period 13](../../production-planning-and-inventory-control/images/ssg439-m2-bitters.svg)

**Revise:** [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]].

</details>

## Question 5
<!-- q: open id="91f82c98" marks="20" -->

A food manufacturing plant producing seasonings, cereal and beverages has consistently been missing delivery deadlines due to several machine breakdowns and unplanned downtime. As the Production Manager, write to the management of the company on the essence of production planning and control, highlighting its main elements, characteristics, and limitations. Outline the issues affecting production planning and control and make appropriate recommendations for the production plant. (20 marks)

<details><summary>Solution</summary>

**Memo format (2 marks).**

**TO:** The Management

**FROM:** The Production Manager

**DATE:** 15 January 2025

**SUBJECT:** Using production planning and control to end missed deliveries

**1. The essence of PPC (3 marks).** We have missed delivery dates because machines break down without warning. Production planning decides in advance what to make, how many, when and with what. Production control then checks that this happens, and corrects it when it doesn't. At present we only react. PPC would let us promise dates we can keep.

**2. Main elements (4 marks).**

- *Planning, routing and scheduling:* what to make, the path it follows, and the times.
- *Dispatching:* the orders that start the work.
- *Follow-up:* finding delays early.
- *Inspection:* checking quality at each stage.

**3. Characteristics (2 marks).**

- It joins people, materials and machines under one plan, so that no line is overloaded while another is idle.
- It is continuous: what we learn this week improves next week's plan.

**4. Limitations (3 marks).**

- It rests on assumptions. Ours fails because we assume that the machines will always run.
- It needs staff and money.
- It can't control outside events, such as a power failure.

**5. Issues affecting us (3 marks).**

- Repeated breakdowns and unplanned downtime.
- Rush orders that push planned seasoning, cereal and beverage batches aside.
- Poor communication between maintenance, production and sales.

**6. Recommendations (3 marks, half a mark each).**

- Service the machines on a fixed timetable, before they fail.
- Keep the most important spare parts in stock.
- Leave spare time in the weekly schedule for stoppages.
- Check that the machine hours are enough before accepting an order.
- Train workers to run more than one line.
- Hold a weekly meeting of maintenance, production and sales.

With these steps, we can give customers dates that we will keep.

*Signed,* Production Manager

**Revise:** [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]].

</details>

## About this mock exam

These are the five questions of the 2024/2025 paper, with its marks, its "any three" rule and its 2 hours. They come from the SSG 439 question bank. How the marks are shared inside an answer is ours. In Question 3(c), the three months' orders are repeated from 3(b) so that the part stands alone. Every number is checked in `scripts/diagrams/ssg439_mocks.py`, which also draws the new pictures.
