---
id: aeb7598b-d7da-40fc-811b-7caac1e50f0e
kind: reference
---

# SSG 439 Question Bank

Past questions for SSG 439 Production Planning and Control (Production Planning and Inventory Control), with worked answers. Each question points to the lesson that teaches it. Answers sit in a hidden "Check" block.

**How to use this:** attempt each question closed-book, on paper, then open the Check block. If you are off, go to the linked lesson. For regression questions, lay out the full table ($x$, $Y$, $xY$, $x^2$, $Y^2$) before computing anything.

**To sit a whole paper against the clock:** the three papers are also [[old-unilag-systems-engineering/400l/ssg-439-mock-exam-1|Mock Exam 1]] (2025/26), [[old-unilag-systems-engineering/400l/ssg-439-mock-exam-2|Mock Exam 2]] (2024/25) and [[old-unilag-systems-engineering/400l/ssg-439-mock-exam-3|Mock Exam 3]] (2023/24), with full working and marks.

**Paper format:** 2023/24: 90 minutes, Question 1 and any two others. 2024/25: 2 hours, any three. 2025/26: 2 hours, Question 1 and any three others. The class test: 45 minutes, answer all.

**What comes up every year:** a forecasting calculation in Question 1 (least squares and correlation against an economic index, exponential smoothing, moving averages); the forecasting process flow chart; the elements of PPC; dispatching procedures and forms; limitations and functions of PPC; factors deciding the production control procedure. 2024/25 added JIT, EOQ and supply chain design.

---

## 2025/26 paper

SSG 439, first semester 2025/2026 (Question 1 and any other three; 2 hours).

### Question 1

- **(a)** Highlight at least five importance of forecasting in manufacturing. (5 marks) → [[production-planning-and-inventory-control/06-demand-types|Demand Types]]

  <details><summary>Check</summary>

  Basis for production planning and scheduling; inventory and materials planning; capacity and workforce planning; budgeting and investment decisions; less uncertainty, fewer stock-outs and less overstock; support for marketing and pricing.

  </details>

- **(b)** Categorize five types of forecasting methods and their respective usefulness in manufacturing industry. (5 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  Qualitative: Delphi (expert consensus for new products and long range), sales-force composite (short-term, uses people closest to customers), market survey (new products). Time series: moving average and exponential smoothing (stable short-term demand), trend projection (steady growth). Causal: regression on an economic indicator (demand driven by a measurable factor).

  </details>

- **(c)** Forecasting is crucial in emerging technologies, yet it often presents significant challenges. Propose four major challenges associated with forecasting in emerging technologies. (4 marks) → [[production-planning-and-inventory-control/06-demand-types|Demand Types]]

  <details><summary>Check</summary>

  Little or no historical data; rapid change and short life cycles; uncertain adoption and customer behaviour; regulatory and market uncertainty; hype bias; disruptive competitors.

  </details>

- **(d)** A firm finds the relationship exists between the apple sales of one of its product groups and a given economic indicator. A comparison between the past sales and the corresponding values of the economic indicator reveals the following: periods 1 to 10, sales (₦10,000) 2.1, 1.9, 2.3, 1.5, 1.2, 2.7, 3.6, 1.4, 0.9, 2; index 104, 101, 106, 99, 95, 109, 120, 98, 90, 103. Evaluate the strength of the relationship by computing the value of coefficient of correlation for the two variables. (4 marks) (i) Evaluate the equation of the line of best fit by means of the method least squares. (4 marks) (ii) If the value of the economic index for a future period is expected to be 112, what sales can be expected during that period? (3 marks) → [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]]

  <details><summary>Check</summary>

  $\sum x = 1025$, $\sum Y = 19.6$, $\sum xY = 2067.1$, $\sum x^2 = 105673$, $\sum Y^2 = 44.02$. $r = 581/\sqrt{6105 \times 56.04} = 0.993$ (very high positive). $b = 581/6105 = 0.0952$, $a = -7.79$: $Y = -7.79 + 0.0952x$. At $x = 112$: $Y = 2.86$, about ₦28,600.

  </details>

### Question 2

- **(a)** Outline five best practices for effective forecasting. (5 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  Clean, sufficient data; combine quantitative and qualitative methods; fit the method to the pattern and horizon; measure accuracy (MAD, MAPE, tracking signal) and review it; collaborate across sales, marketing and operations; update with new data; document assumptions.

  </details>

- **(b)** With the aid of a flow chart, describe forecasting process. (5 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  Purpose; collect data; plot and find patterns; select a model; forecast past periods; measure accuracy; if not acceptable, back to model selection; if acceptable, forecast the horizon; adjust with judgement; monitor (feedback).

  </details>

- **(c)** A nursing home has one year moving average forecasting method to produce a particular medicine requirement. The actual demand for months 1 to 12 is 90, 80, 65, 70, 100, 85, 60, 75, 90, 85, 60, 75. Using the 12th month moving average, find the exponential smoothing forecast for the 14th month. (5 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  12-month average $= 935/12 = 77.92$ = $F_{13}$, the starting value. $F_{14} = F_{13} + \alpha(A_{13} - F_{13})$. The paper gives no month-13 demand or $\alpha$; with no new data $F_{14} = 77.92$. State the $\alpha$ and $A_{13}$ you assume if you use them.

  </details>

### Question 3

- **(a)** Justify the need for scheduling in an engineering establishment, highlighting its five areas of application and 5 key importance. (12 marks) → [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]

  <details><summary>Check</summary>

  Importance: on-time delivery; balanced workload, no idle time or bottlenecks; lower WIP and lead time; better machine and labour use; coordination of materials, tools and people. Areas: manufacturing shop floors, construction and project management, hospitals, transport, education timetables, maintenance.

  </details>

- **(b)** Illustrate the key differences between flow shop and job shop scheduling with an example. (3 marks) → [[production-planning-and-inventory-control/01-production-and-production-systems|Production and Production Systems]]

  <details><summary>Check</summary>

  Flow shop: every job follows the same machine sequence (bottling line); scheduling is sequencing on a fixed route (Johnson's rule) and line balancing. Job shop: each job has its own route (machine shop, hospital); queues at every machine and priority rules make it far more complex.

  </details>

### Question 4

- **(a)** Discuss the techniques or elements of production planning and control system. (6 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Planning, routing, scheduling (and loading), dispatching, follow-up and expediting, inspection; each in a sentence (see [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|lesson 03]] and [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|lesson 04]]).

  </details>

- **(b)** Explain any five (5) issues associated with production planning and control. (5 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Material shortages; machine breakdowns; optimum use of resources; limited working capital; product quality; balancing demand and supply, rush orders; absenteeism; poor coordination and communication.

  </details>

- **(c)** Describe the need for production planning and control in a manufacturing industry. (4 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Increase production; coordinate departments; control cost; rationalise production; serve customers on time at fair prices; better inventory control and use of facilities.

  </details>

### Question 5

- **(a)** Mention any four type of forms used in dispatching. (4 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Material requisition; work (job) order; control sheet; internal delivery note or move ticket; tool and gauge ticket; inspection ticket; time card.

  </details>

- **(b)** List seven (7) procedures for dispatching. (4 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Move materials between processes; assign work to machines; issue tools; issue job orders; record start and finish times; make necessary changes; liaise with routing.

  </details>

- **(c)** Discuss steps involve in material control cycle. (3 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Purchase requisition at re-order level; purchase order; receiving and report; inspection; storage and record update; issue against material requisition; records posted and stock reviewed.

  </details>

- **(d)** Details procedure for tooling and re-tooling and the steps in tooling. (4 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Identify needs from the route sheet; design or select; buy or make; store in the tool crib with records; issue against tool tickets; inspect, maintain, recondition; replace worn tools and re-tool when product, design or process changes.

  </details>

### Question 6

- **(a)** Outline 5 limitations of production planning and control. (5 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Based on assumptions; rigidity; difficult for small firms; costly; dependent on external factors; time-consuming; resisted by workers.

  </details>

- **(b)** Mention at least 5 functions of production planning and control. (5 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Planning, routing, loading, scheduling, dispatching, follow-up and expediting, inspection (also materials and tool control, estimating, evaluation).

  </details>

- **(c)** Discuss the production control procedure. (2 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Routing, scheduling, dispatching, follow-up, inspection, corrective action.

  </details>

- **(d)** Describe three factors that determine the production control procedure. (3 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Nature of production (easy for continuous, hard for job); nature of operations (variety of kind, sequence and duration); magnitude of operations (centralised when small, decentralised as it grows).

  </details>

---

## 2024/25 paper

SSG 439, first semester 2024/2025 (any three questions; 2 hours).

### Question 1

- **(a)** Explain the Just-in-Time (JIT) inventory system. What are its advantages and disadvantages? (8 marks) → [[production-planning-and-inventory-control/18-jit-and-kanban|Just-in-Time and Kanban]]

  <details><summary>Check</summary>

  Pull production of the right items, quantity and time, eliminating waste (Toyota). Advantages: less inventory and holding cost, less waste and space, better quality, shorter lead times, faster response. Disadvantages: exposed to supply disruption, needs reliable suppliers and stable demand, stock-out risk, costly to introduce.

  </details>

- **(b)** What is the Economic Order Quantity (EOQ) model, and what are its key assumptions? (7 marks) → [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]]

  <details><summary>Check</summary>

  The order size minimising holding plus ordering cost, $Q^* = \sqrt{2DS/H}$. Assumptions: known constant demand; constant lead time; whole order at once; fixed ordering cost; fixed holding cost; no shortages; no discounts; single item.

  </details>

- **(c)** A company has an annual demand of 10,000 units for a product. The ordering cost is ₦50 per order, and the holding cost is ₦2 per unit per year. (i) Calculate the EOQ. (3 marks) (ii) How many orders will the company place each year? (2 marks) → [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]]

  <details><summary>Check</summary>

  (i) $\sqrt{2 \times 10000 \times 50/2} = 707.1 \approx 707$ units. (ii) $10000/707.1 = 14.1 \approx 14$ orders.

  </details>

### Question 2

- **(a)** A food processing plant struggles with excess inventory of finished goods and raw materials, leading to high holding costs and product spoilage. How would you redesign their production planning to align with real-time demand? (12 marks) → [[production-planning-and-inventory-control/18-jit-and-kanban|Just-in-Time and Kanban]]

  <details><summary>Check</summary>

  Demand-driven forecasting from point-of-sale data; pull/JIT with small batches and short set-ups; MRP with accurate BOMs and lead times; FIFO/FEFO rotation; ABC and shelf-life classes; supplier collaboration (VMI, frequent deliveries); monthly sales and operations planning; real-time visibility through ERP/WMS.

  </details>

- **(b)** A factory uses 5,000 units of raw materials per year. The cost of placing an order is ₦40, and the annual holding cost is ₦5 per unit. (i) Calculate the EOQ. (4 marks) (ii) Find the total cost of inventory management. (4 marks) → [[production-planning-and-inventory-control/14-inventory-costs|Inventory Costs]]

  <details><summary>Check</summary>

  (i) $\sqrt{2 \times 5000 \times 40/5} = 282.8 \approx 283$ units. (ii) $707.1 + 707.1 = ₦1414.21$ a year (no unit price given, so no purchase cost).

  </details>

### Question 3

- **(a)** A company is designing a supply chain for a new product with high demand uncertainty, high product value-to-weight ratio, short product life cycle and high transportation costs. Propose an appropriate supply chain designs for this product. (6 marks) → [[production-planning-and-inventory-control/19-distribution-requirements-planning|Distribution Requirements Planning]]

  <details><summary>Check</summary>

  A responsive (agile) chain: centralised stock at a hub to pool uncertainty; fast (air) shipping, affordable for high value-to-weight; postponement; flexible suppliers; small batches; information sharing and build-to-order.

  </details>

- **(b)** Given the production data below for a toothpaste manufacturing company: orders per month February 90, March 110, April 120, May 90, June 150, July 140, August 120, September 100, October 110, November 120 (January blank). Compute the 3-month moving average from April to November. (9 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  As forecasts for the next month: May 106.67, Jun 106.67, Jul 120.00, Aug 126.67, Sep 136.67, Oct 120.00, Nov 110.00 (April needs January, which is blank). Placed against the last month of each window, the same values run April to October, and November is 110.

  </details>

- **(c)** Suppose that the weights of the orders (above) for August, September and October are 17 %, 33 % and 50 % respectively; compute the 3-month weighted moving average for November. (5 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  $0.17(120) + 0.33(100) + 0.50(110) = 108.4$.

  </details>

### Question 4

- **(a)** What is a Master Production Schedule? (6 marks) → [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]

  <details><summary>Check</summary>

  A plan of which end products, in what quantities, in each period (usually weeks); it breaks down the aggregate plan and drives MRP. Give a small table as an example.

  </details>

- **(b)** The production data from a bitters manufacturer is given: periods 1 to 12, demand 37, 40, 41, 37, 45, 50, 43, 47, 56, 52, 55, 54. Use simple linear regression to forecast the demand for the 13th period. (14 marks) → [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]]

  <details><summary>Check</summary>

  $\sum x = 78$, $\sum Y = 557$, $\sum xY = 3867$, $\sum x^2 = 650$. $b = 2958/1716 = 1.724$, $a = 35.21$. $Y = 35.2 + 1.72x$; period 13: 57.6.

  </details>

### Question 5

- A food manufacturing plant producing seasonings, cereal and beverages has consistently been missing delivery deadlines due to several machine breakdowns and unplanned downtime. As the Production Manager, write to the management of the company on the essence of production planning and control, highlighting its main elements, characteristics, and limitations. Outline the issues affecting production planning and control and make appropriate recommendations for the production plant. (20 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  The memo outline in [[production-planning-and-inventory-control/02-production-planning-and-control|lesson 02]]'s worked example: essence; elements; characteristics; limitations; issues (breakdowns, rush orders, coordination); recommendations (preventive maintenance, schedules with buffers, capacity planning, MRP, monitoring, cross-training, coordination meetings). Use memo format.

  </details>

---

## 2023/24 paper

SSG 439, first semester 2023/2024 (Question 1 and any two others; 90 minutes).

### Question 1

- **(a)** Discuss factors that determine the nature and magnitude of production control procedure. (4 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Nature of production; nature of operations; magnitude of operations (as in 2025/26 Q6d).

  </details>

- **(b)** Explain in detail the techniques of production planning and control. (12 marks) → [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]

  <details><summary>Check</summary>

  Planning, routing (with procedure and route sheet), loading, scheduling (master, operation, detailed), dispatching, follow-up, inspection; see [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|lesson 03]] and [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|lesson 04]].

  </details>

- **(c)** List five objectives of production planning. (5 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Determine requirements of men, materials and machines; match schedules to demand; inputs at the right time and quantity; economical use of inputs; coordinate departments; meet targets; stock for contingencies.

  </details>

- **(d)** A firm producing paint plans to use a simple exponential smoothing to forecast weekly demand and has collected the past data for weeks 1 to 15: 30, 35, 20, 15, 10, 10, 15, 20, 30, 35, 30, 10, 12, 20, 30. Compute the forecast value using $\alpha = 0.2$ for 16th week; simple moving average may be used for determining forecast of 15th week. (9 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  $F_{15} = 292/14 = 20.86$ (average of weeks 1–14); $F_{16} = 20.86 + 0.2(30 - 20.86) = 22.69$. With a 3-week average instead, $F_{15} = 14$ and $F_{16} = 17.2$. State your choice.

  </details>

### Question 2

- **(a)** Write short note on the strategic role of forecasting in production planning. (5 marks) → [[production-planning-and-inventory-control/06-demand-types|Demand Types]]

  <details><summary>Check</summary>

  Forecasts drive supply chain planning (supplier capacity), quality management and strategic planning (new products, facilities, capacity); every other plan starts from the forecast.

  </details>

- **(b)** Describe forecasting process with the aid of a flow chart. (5 marks) → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  As in 2025/26 Q2b.

  </details>

- **(c)** A wholesale distributor finds that the number of one of his products sold during past seven years is related to an economic index: index 87, 122, 119, 130, 93, 124, 115; sales (1000 units) 13.1, 17.4, 15.3, 22.8, 11.6, 19.2, 14.7. (a) Determine the equation of the least squares line that gives the relationship between the economic index and sales. (3 marks) (b) Determine the coefficient of correlation between the two variables. (3 marks) (c) If the value of the economic index for a future period is 127, what sales can be expected during that period? (4 marks) → [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]]

  <details><summary>Check</summary>

  (a) $Y = -6.20 + 0.1993x$. (b) $r = 0.853$, high. (c) $19.12$ thousand units.

  </details>

### Question 3

- **(a)** Warehouse management is commonly associated with six basic principles; discuss them. (6 marks) → [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]]

  <details><summary>Check</summary>

  Planning; flexibility; space utilisation; material handling efficiency; security and safety; accuracy and control; each explained in a sentence.

  </details>

- **(b)** Explain the importance of handling equipment and storage systems in warehouse logistics management. (5 marks) → [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]]

  <details><summary>Check</summary>

  Faster movement and picking; better use of space; fewer damages and injuries; lower labour cost; higher throughput and accuracy; with examples of equipment and storage.

  </details>

- **(c)** Describe Warehouse Management System (WMS). (4 marks) → [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]]

  <details><summary>Check</summary>

  Software controlling and recording receiving, put-away, locations, tracking (barcode/RFID), picking, packing, shipping, cycle counts and reports.

  </details>

- **(d)** Discuss managerial functions of WMS. (5 marks) → [[production-planning-and-inventory-control/20-warehouse-control|Warehouse Control]]

  <details><summary>Check</summary>

  Planning, organising, directing, controlling, reporting and decision support, integration with ERP and transport.

  </details>

### Question 4

- **(a)** Discuss follow-up for assembly and erection. (5 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Making sure all components and sub-assemblies are available together at the right time and place, so assembly or site erection is not held up by one missing part; coordinating with the customer's site.

  </details>

- **(b)** Mention various forms used in dispatching. (5 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  As in 2025/26 Q5a.

  </details>

- **(c)** Details task that follow up or progress reporting actually do. (5 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Compare actual with planned progress; identify delays, bottlenecks, breakdowns, shortages; report causes; start corrective action; keep records for planning.

  </details>

- **(d)** Distinguish between production planning and production control. (5 marks) → [[production-planning-and-inventory-control/02-production-planning-and-control|Production Planning and Control]]

  <details><summary>Check</summary>

  Planning: before production, decides what, how, when, where, how much; top and middle level; long to short range. Control: during production, checks and corrects; shop floor; short range; feeds back to planning.

  </details>

### Question 5

- **(a)** Discuss dispatching and the procedures involved. (5 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Definition, then the seven procedures (as in 2025/26 Q5b).

  </details>

- **(b)** Enumerate five functions of dispatching. (5 marks) → [[production-planning-and-inventory-control/04-dispatching-follow-up-and-inspection|Dispatching, Follow-up and Inspection]]

  <details><summary>Check</summary>

  Release work orders; issue materials and tools; assign jobs; record times; move work; issue inspection orders; report idle time and delays.

  </details>

- **(c)** Outline 5 limitations of Gantt chart. (5 marks) → [[production-planning-and-inventory-control/05-sequencing-and-gantt-charts|Sequencing and Gantt Charts]]

  <details><summary>Check</summary>

  Redrawn when plans change; dependencies unclear; unwieldy for big projects; no cost or resource detail; no uncertainty; slow to update by hand.

  </details>

- **(d)** Write briefly different factors affecting scheduling. (5 marks) → [[production-planning-and-inventory-control/03-routing-loading-and-scheduling|Routing, Loading and Scheduling]]

  <details><summary>Check</summary>

  Due dates and priorities; materials; machine capacity and condition; manpower and skills; sequence and set-ups; lot sizes; layout and handling; maintenance; quality requirements.

  </details>

---

## Class test

Production Planning and Scheduling (SSG 439) test, 45 minutes, answer all.

- **(a)** Outline five forecasting methods. → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  Delphi; sales-force composite; market survey; moving average; exponential smoothing; trend projection; regression on an economic indicator (any five).

  </details>

- **(b)** The paint data of 2023/24 Q1d: compute the forecast value using $\alpha = 0.2$ for the 16th week using simple moving average. → [[production-planning-and-inventory-control/07-forecasting|Forecasting]]

  <details><summary>Check</summary>

  As 2023/24 Q1d: 22.69 (or 17.2 with a 3-week average), assumption stated.

  </details>

- **(c)** The apple sales data of 2025/26 Q1d: (i) the coefficient of correlation; (ii) the line of best fit by least squares; (iii) expected sales at an index of 112. → [[production-planning-and-inventory-control/08-forecasting-by-regression-and-correlation|Forecasting by Regression and Correlation]]

  <details><summary>Check</summary>

  $r = 0.993$; $Y = -7.79 + 0.0952x$; 2.86 (₦28,600).

  </details>
