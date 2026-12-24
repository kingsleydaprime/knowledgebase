---
id: 3e357810-a1d6-4e80-8c2a-76901c14b960
kind: exam
minutes: 120
choose: 3
---

# ECN 451 Mock Exam 2: The 2024/2025 GEG 501 Paper

This is the real 2024/2025 first-semester ECN 471 / GEG 501 (Engineering Economics) exam, set out as a timed paper. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other two**, three questions in all. Question 1 carries 30 marks and the others 20 each, so the paper is out of 70 marks. Time allowed: **2 hours**: about 50 minutes for Question 1 and 35 minutes for each of the others. The app counts your best three questions, so make sure Question 1 is one of them. Worked answers open after you submit; mark your answers against them honestly, step by step.

## Question 1

### (i) What linear programming is
<!-- q: open id="5b72ccc8" marks="2" -->

What is linear programming? (2 marks)

<details><summary>Solution</summary>

**Linear programming is a method for finding the best value of a linear objective, such as the highest profit or the lowest cost, subject to limits that are also linear (1 mark).** Linear means that each quantity is only multiplied by a number and added, with no squares and no products such as $X_1X_2$.

**Example (1 mark).** A bakery wants the most profit from bread and cake, but it has only so much flour and so many oven hours. The amounts of bread and cake are the decision variables, profit is the objective, and flour and oven hours are the constraints.

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (ii) The steps of the simplex method
<!-- q: open id="ddea4771" marks="8" -->

Identify and explain the basic steps in solving a linear programming problem using the simplex method. (8 marks)

<details><summary>Solution</summary>

The simplex method starts at one corner of the region of allowed answers and moves to a better corner each time, until no move helps. One mark for each step, explained:

1. **Formulate the problem (1 mark).** Name the decision variables, then write the objective and the constraints.
2. **Put it in standard form (1 mark).** Add a slack variable to each $\le$ constraint to turn it into an equation. A slack is the amount of that resource left unused.
3. **Set up the first tableau (1 mark).** Write the equations in a table, with the objective in its own row as $Z - 5X_1 - \dots = 0$. The slacks are the first basic variables, so we start with nothing made and $Z = 0$.
4. **Test for the best answer (1 mark).** When maximising, if no number in the $Z$ row is negative, stop: this answer is the best one.
5. **Choose the entering variable (1 mark).** Take the column with the most negative number in the $Z$ row. It raises $Z$ fastest for each unit.
6. **Choose the leaving variable (1 mark).** Divide each right-hand side by the positive number in the entering column. The row with the smallest ratio leaves, because that limit is reached first. If the column has no positive number, the problem is unbounded.
7. **Pivot (1 mark).** Divide the leaving row by its number in the entering column (the pivot), so that it becomes 1. Then subtract multiples of that new row from the other rows, so the rest of the column becomes 0.
8. **Repeat, then read the answer (1 mark).** Go back to step 4. At the end, each basic variable equals its right-hand side, and every other variable is 0.

**Revise:** [[operations-research/04-the-simplex-method|The Simplex Method]].

</details>

### (iii) A problem solved by the simplex method
<!-- q: open id="daf70085" marks="20" -->

Use the simplex method to solve this linear programming problem:

$$\text{Max } Z = 5X_1 + 4X_2$$

Subject to

$$\begin{aligned}
6X_1 + 4X_2 &\le 24 \\
X_1 + 2X_2 &\le 6 \\
-X_1 + X_2 &\le 1 \\
X_2 &\le 2 \\
X_1, X_2 &\ge 0
\end{aligned}$$

(20 marks)

<details><summary>Solution</summary>

**Step 1: standard form (3 marks).** Add one slack to each constraint, and move everything in the objective to the left:

$$\begin{aligned}
Z - 5X_1 - 4X_2 &= 0 \\
6X_1 + 4X_2 + S_1 &= 24 \\
X_1 + 2X_2 + S_2 &= 6 \\
-X_1 + X_2 + S_3 &= 1 \\
X_2 + S_4 &= 2
\end{aligned}$$

**Step 2: the first tableau (3 marks).** The slacks are basic, so $X_1 = X_2 = 0$ and $Z = 0$. RHS is the right-hand side.

| Basis | $X_1$ | $X_2$ | $S_1$ | $S_2$ | $S_3$ | $S_4$ | RHS | Ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $S_1$ | **6** | 4 | 1 | 0 | 0 | 0 | 24 | 24 ÷ 6 = **4** |
| $S_2$ | 1 | 2 | 0 | 1 | 0 | 0 | 6 | 6 ÷ 1 = 6 |
| $S_3$ | −1 | 1 | 0 | 0 | 1 | 0 | 1 | none (−1) |
| $S_4$ | 0 | 1 | 0 | 0 | 0 | 1 | 2 | none (0) |
| $Z$ | −5 | −4 | 0 | 0 | 0 | 0 | 0 | |

**Step 3: first choice (2 marks).** The most negative number in the $Z$ row is −5, so $X_1$ **enters**. The smallest ratio is 4, so $S_1$ **leaves**. The pivot is 6.

**Step 4: first pivot (4 marks).**

- New $X_1$ row = old $S_1$ row ÷ 6
- New $S_2$ row = old $S_2$ row − 1 × new $X_1$ row
- New $S_3$ row = old $S_3$ row + 1 × new $X_1$ row
- The $S_4$ row already has 0 in the column, so it stays the same
- New $Z$ row = old $Z$ row + 5 × new $X_1$ row

| Basis | $X_1$ | $X_2$ | $S_1$ | $S_2$ | $S_3$ | $S_4$ | RHS | Ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $X_1$ | 1 | 2/3 | 1/6 | 0 | 0 | 0 | 4 | 4 ÷ 2/3 = 6 |
| $S_2$ | 0 | **4/3** | −1/6 | 1 | 0 | 0 | 2 | 2 ÷ 4/3 = **1.5** |
| $S_3$ | 0 | 5/3 | 1/6 | 0 | 1 | 0 | 5 | 5 ÷ 5/3 = 3 |
| $S_4$ | 0 | 1 | 0 | 0 | 0 | 1 | 2 | 2 ÷ 1 = 2 |
| $Z$ | 0 | −2/3 | 5/6 | 0 | 0 | 0 | 20 | |

**Step 5: second choice (2 marks).** Only −2/3 is negative, so $X_2$ **enters**. The smallest ratio is 1.5, so $S_2$ **leaves**. The pivot is 4/3.

**Step 6: second pivot (4 marks).**

- New $X_2$ row = old $S_2$ row ÷ 4/3
- New $X_1$ row = old $X_1$ row − 2/3 × new $X_2$ row
- New $S_3$ row = old $S_3$ row − 5/3 × new $X_2$ row
- New $S_4$ row = old $S_4$ row − 1 × new $X_2$ row
- New $Z$ row = old $Z$ row + 2/3 × new $X_2$ row

| Basis | $X_1$ | $X_2$ | $S_1$ | $S_2$ | $S_3$ | $S_4$ | RHS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $X_1$ | 1 | 0 | 1/4 | −1/2 | 0 | 0 | 3 |
| $X_2$ | 0 | 1 | −1/8 | 3/4 | 0 | 0 | 3/2 |
| $S_3$ | 0 | 0 | 3/8 | −5/4 | 1 | 0 | 5/2 |
| $S_4$ | 0 | 0 | 1/8 | −3/4 | 0 | 1 | 1/2 |
| $Z$ | 0 | 0 | 3/4 | 1/2 | 0 | 0 | 21 |

**Step 7: the answer (2 marks).** No number in the $Z$ row is negative, so stop. The best answer is $X_1 = 3$ and $X_2 = 1.5$, with $Z = 21$. Check it in the objective:

$$\begin{aligned}
Z &= 5X_1 + 4X_2 &&\text{put the values in} \\
Z &= 5(3) + 4(1.5) &&\text{multiply} \\
Z &= 15 + 6 &&\text{add} \\
Z &= 21
\end{aligned}$$

![The region of allowed answers with its corners. The simplex method starts at (0, 0) where Z is 0, moves along the bottom edge to (4, 0) where Z is 20, then up to (3, 1.5) where Z is 21, the best corner](../../engineering-economics/images/ecn451-m2-simplex-path.svg)

The first two constraints are used up completely, because $S_1 = S_2 = 0$. The other two have some left: $S_3 = 2.5$ and $S_4 = 0.5$.

**Revise:** [[operations-research/04-the-simplex-method|The Simplex Method]], and [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]] for the picture.

</details>

## Question 2

### (a)(i) Net present value
<!-- q: open id="a6446a47" marks="10" -->

An Engineering project has a current cost estimate of ₦4 million. The expected net cash flows for the first 5 years are ₦900,000, ₦1.3 million, ₦1.2 million, ₦1.5 million, and ₦900,000, with a discount rate of 12%. If maintenance costs are ₦120,000 per year (for all years) and the salvage value is ₦600,000 in the final year, calculate the Net Present Value (NPV) and state whether the project is a viable option. (10 marks)

<details><summary>Solution</summary>

**Net present value (NPV) is what all the money in and out of a project is worth today.** The question gives maintenance on its own, so take it off each year's cash flow.

**Step 1: the net flow of each year (3 marks).** In thousands of naira:

| Year | Cash flow | Maintenance | Salvage | Net flow |
| --- | --- | --- | --- | --- |
| 0 | −4,000 | | | −4,000 |
| 1 | 900 | −120 | | 780 |
| 2 | 1,300 | −120 | | 1,180 |
| 3 | 1,200 | −120 | | 1,080 |
| 4 | 1,500 | −120 | | 1,380 |
| 5 | 900 | −120 | 600 | 1,380 |

![Cash flow diagram of the project: 4 million naira down today, then net money in of 780,000, 1,180,000, 1,080,000, 1,380,000 and 1,380,000 naira at the end of years 1 to 5](../../engineering-economics/images/ecn451-m2-npv-flows.svg)

**Step 2: bring each one back to today (4 marks).** The formula is $PV = F \times \frac{1}{(1 + i)^n}$, where $F$ is the net flow, $i = 0.12$ and $n$ is the year.

| Year | Net flow (₦000) | $\frac{1}{1.12^n}$ | Present value (₦000) |
| --- | --- | --- | --- |
| 1 | 780 | 0.892857 | 696.43 |
| 2 | 1,180 | 0.797194 | 940.69 |
| 3 | 1,080 | 0.711780 | 768.72 |
| 4 | 1,380 | 0.635518 | 877.01 |
| 5 | 1,380 | 0.567427 | 783.05 |
| **Total** | | | **4,065.90** |

**Step 3: the NPV (2 marks).** In thousands of naira:

$$\begin{aligned}
NPV &= \sum PV - \text{cost today} &&\text{put the values in} \\
NPV &= 4065.90 - 4000 &&\text{subtract} \\
NPV &= 65.90
\end{aligned}$$

**Step 4: the decision (1 mark).** The NPV is about **+₦65,900**. It is above zero, so the project **is viable**, but only just: ₦65,900 is under 2% of the ₦4 million cost.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]], [[engineering-economics/06-interest-factors-1|06 — Interest Factors 1]].

</details>

### (a)(ii) Extra spending
<!-- q: open id="bb3a02e0" marks="4" -->

An Engineering project has a current cost estimate of ₦4 million. The expected net cash flows for the first 5 years are ₦900,000, ₦1.3 million, ₦1.2 million, ₦1.5 million, and ₦900,000, with a discount rate of 12%. Maintenance costs are ₦120,000 per year (for all years) and the salvage value is ₦600,000 in the final year. If ₦250,000 is spent in the first year and ₦500,000 in the third year, will the project remain viable? (4 marks)

<details><summary>Solution</summary>

Without the extra spending, the NPV is about ₦65,900 (the net flows after maintenance and salvage, brought back at 12%, less the ₦4 million). Now take away what the extra spending is worth today.

**Step 1: the present value of the extra spending (2 marks).**

$$\begin{aligned}
PV &= \frac{F_1}{(1 + i)^1} + \frac{F_3}{(1 + i)^3} &&\text{put the values in} \\
PV &= \frac{250000}{1.12} + \frac{500000}{1.12^3} &&\text{divide each one} \\
PV &= 223214 + 355890 &&\text{add} \\
PV &= 579104
\end{aligned}$$

**Step 2: the new NPV (1 mark).**

$$\begin{aligned}
\text{new } NPV &= \text{old } NPV - PV &&\text{put the values in} \\
\text{new } NPV &= 65904 - 579104 &&\text{subtract} \\
\text{new } NPV &= -513200
\end{aligned}$$

**Step 3: the decision (1 mark).** **No.** The NPV falls to about −₦513,200, so the project is no longer viable. It could only have taken about ₦65,900 of extra cost, measured in today's money.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

### (b) Internal rate of return
<!-- q: open id="09318dc3" marks="6" -->

An organization invests ₦50 million now and receives ₦70 million in 5 years. What is the IRR? (6 marks)

<details><summary>Solution</summary>

**The internal rate of return (IRR) is the interest rate that makes the NPV exactly zero.** With one payment out and one payment in, it is the rate that grows ₦50 million into ₦70 million in 5 years.

**What we know (1 mark):** $P = 50$, $F = 70$ (in millions of naira) and $n = 5$. **What we want:** $i = ?$

**Working (4 marks):**

$$\begin{aligned}
F &= P(1 + i)^n &&\text{put the values in} \\
70 &= 50(1 + i)^5 &&\text{divide both sides by 50} \\
1.4 &= (1 + i)^5 &&\text{take the fifth root of both sides} \\
1.0696 &= 1 + i &&\text{subtract 1 from both sides} \\
0.0696 &= i
\end{aligned}$$

**Answer (1 mark):** the IRR is about **6.96% a year**. The investment is worth making only if the organisation's minimum rate of return is below that.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

## Question 3

### (a) Accounting rate of return
<!-- q: open id="6d00a146" marks="10" -->

A project costs ₦200,000 and has a scrap value of ₦40,000. The stream of income before depreciation and taxes is ₦70,000, ₦90,000, and ₦100,000 for the first three years. The tax rate is 35%, and depreciation is calculated using the sum of the years' digits method. Calculate the ARR of the project. (10 marks)

<details><summary>Solution</summary>

**The accounting rate of return (ARR) is the average yearly profit after depreciation and tax, as a percentage of the average money tied up in the project.** The income covers three years, so take the life as $n = 3$.

**Step 1: the sum of the digits (1 mark).**

$$\begin{aligned}
SYD &= \frac{n(n + 1)}{2} &&\text{put the value in} \\
SYD &= \frac{3 \times 4}{2} &&\text{multiply, then divide} \\
SYD &= 6
\end{aligned}$$

**Step 2: the amount to depreciate (1 mark).**

$$\begin{aligned}
\text{amount} &= \text{cost} - \text{scrap} &&\text{put the values in} \\
\text{amount} &= 200000 - 40000 &&\text{subtract} \\
\text{amount} &= 160000
\end{aligned}$$

**Step 3: depreciation, tax and profit for each year (5 marks: 2 for depreciation, 1 each for profit before tax, tax, and profit after tax).** The biggest share goes first: 3/6, then 2/6, then 1/6.

| | Year 1 | Year 2 | Year 3 | Total |
| --- | --- | --- | --- | --- |
| Income | 70,000 | 90,000 | 100,000 | 260,000 |
| Share of 160,000 | 3/6 | 2/6 | 1/6 | 1 |
| Depreciation | 80,000 | 53,333 | 26,667 | 160,000 |
| Profit before tax | −10,000 | 36,667 | 73,333 | 100,000 |
| Tax at 35% | −3,500 | 12,833 | 25,667 | 35,000 |
| Profit after tax | −6,500 | 23,833 | 47,667 | **65,000** |

Year 1 makes a loss. The table lets that loss save ₦3,500 of tax. If the firm carries the loss forward to Year 2 instead, the total tax is still ₦35,000, so the ARR doesn't change.

**Step 4: the average profit (1 mark).**

$$\begin{aligned}
\text{average profit} &= \frac{\text{total profit after tax}}{n} &&\text{put the values in} \\
\text{average profit} &= \frac{65000}{3} &&\text{divide} \\
\text{average profit} &= 21667
\end{aligned}$$

**Step 5: the average investment (1 mark).** The value falls from the cost to the scrap value, so take the middle.

$$\begin{aligned}
\text{average investment} &= \frac{\text{cost} + \text{scrap}}{2} &&\text{put the values in} \\
\text{average investment} &= \frac{200000 + 40000}{2} &&\text{add, then divide} \\
\text{average investment} &= 120000
\end{aligned}$$

**Step 6: the ARR (1 mark).**

$$\begin{aligned}
ARR &= \frac{\text{average profit}}{\text{average investment}} \times 100 &&\text{put the values in} \\
ARR &= \frac{21667}{120000} \times 100 &&\text{divide, then multiply by 100} \\
ARR &\approx 18.06\%
\end{aligned}$$

Some books divide by the first cost instead. That gives 21,667 ÷ 200,000 = 10.83%. Both are used, so write down which one you chose.

**Revise:** the accounting rate of return in [[engineering-economics/18-depreciation-4|18 — Depreciation 4]], and sum-of-the-years digits in [[engineering-economics/17-depreciation-3|17 — Depreciation 3]].

</details>

### (b)(i) Payback period
<!-- q: open id="66278be9" marks="6" -->

A project requires an initial investment of ₦400,000 and is expected to generate cash inflows of ₦120,000 in Year 1, ₦150,000 in Year 2, ₦170,000 in Year 3, and ₦100,000 in Year 4. The project has an operational cost of ₦30,000 per year. Calculate the payback period. (6 marks)

<details><summary>Solution</summary>

**The payback period is the time a project takes to earn back the money put into it.**

**Step 1: the net inflow and the running total (3 marks).**

| Year | Inflow | Running cost | Net inflow | Still to recover |
| --- | --- | --- | --- | --- |
| 0 | | | | 400,000 |
| 1 | 120,000 | 30,000 | 90,000 | 310,000 |
| 2 | 150,000 | 30,000 | 120,000 | 190,000 |
| 3 | 170,000 | 30,000 | 140,000 | 50,000 |
| 4 | 100,000 | 30,000 | 70,000 | 0, with 20,000 over |

After 3 years, ₦50,000 is still to be recovered. Year 4 brings ₦70,000, so the project pays back during Year 4.

**Step 2: the part of Year 4 (3 marks).** Take the money as coming in evenly through the year.

$$\begin{aligned}
\text{payback} &= \text{full years} + \frac{\text{still to recover}}{\text{next net inflow}} &&\text{put the values in} \\
\text{payback} &= 3 + \frac{50000}{70000} &&\text{divide, then add} \\
\text{payback} &\approx 3.71 \text{ years}
\end{aligned}$$

That is about **3 years and 9 months**.

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

### (b)(ii) Payback after an unexpected cost
<!-- q: open id="7ab577dc" marks="4" -->

A project requires an initial investment of ₦400,000 and is expected to generate cash inflows of ₦120,000 in Year 1, ₦150,000 in Year 2, ₦170,000 in Year 3, and ₦100,000 in Year 4. The project has an operational cost of ₦30,000 per year. If an unexpected cost of ₦50,000 arises in Year 2, how does the payback period change? (4 marks)

<details><summary>Solution</summary>

**Step 1: the new Year 2 (1 mark).**

$$\begin{aligned}
\text{net inflow} &= \text{inflow} - \text{running cost} - \text{extra cost} &&\text{put the values in} \\
\text{net inflow} &= 150000 - 30000 - 50000 &&\text{subtract} \\
\text{net inflow} &= 70000
\end{aligned}$$

**Step 2: the four years together (2 marks).**

$$\begin{aligned}
\text{total} &= \text{Year 1} + \text{Year 2} + \text{Year 3} + \text{Year 4} &&\text{put the values in} \\
\text{total} &= 90000 + 70000 + 140000 + 70000 &&\text{add} \\
\text{total} &= 370000
\end{aligned}$$

**Step 3: what changes (1 mark).** ₦370,000 is ₦30,000 short of ₦400,000, so the project **no longer pays back within its four years**. Before the extra cost it paid back in about 3.71 years.

![Money recovered year by year against the 400,000 naira needed. As planned it reaches 90,000, 210,000, 350,000 and 420,000, crossing the line at about 3.71 years. With the extra cost it reaches 90,000, 160,000, 300,000 and 370,000 and never crosses](../../engineering-economics/images/ecn451-m2-payback.svg)

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

## Question 4

### (a) Explicit and implicit costs
<!-- q: open id="61ab25e2" marks="4" -->

With relevant example, differentiate between explicit cost and implicit costs. (4 marks)

<details><summary>Solution</summary>

**An explicit cost is money the business actually pays out to someone else (1 mark).** It has a receipt and goes in the accounts. **Example (1 mark):** a tailor pays ₦50,000 a month for shop rent and ₦80,000 to an assistant.

**An implicit cost is the value of something the owner already has and uses in the business, so no money is paid (1 mark).** It is what that thing could have earned elsewhere, which is its opportunity cost. **Example (1 mark):** the same tailor left a job that paid ₦150,000 a month. No one sends a bill for that ₦150,000, but it is a real cost of running the shop.

| | Explicit | Implicit |
| --- | --- | --- |
| Is money paid? | yes | no |
| Is it in the accounts? | yes | no |
| Accounting profit | taken off | left out |
| Economic profit | taken off | taken off |

**Revise:** explicit and implicit cost in [[engineering-economics/02-cost-concepts-1|02 — Cost Concepts 1]].

</details>

### (b) AFC, AVC and MC from AC
<!-- q: open id="486dabad" marks="6" -->

Given that

$$AC = 1.6Q^2 + 4Q + \frac{6}{Q}$$

derive the AFC, AVC, and MC. (6 marks)

<details><summary>Solution</summary>

$AC$ is the average cost, $AFC$ the average fixed cost, $AVC$ the average variable cost and $MC$ the marginal cost, which is the cost of one more unit.

**Step 1: the total cost (2 marks).**

$$\begin{aligned}
TC &= AC \times Q &&\text{put } AC \text{ in} \\
TC &= \left(1.6Q^2 + 4Q + \frac{6}{Q}\right) \times Q &&\text{multiply each term by } Q \\
TC &= 1.6Q^3 + 4Q^2 + 6
\end{aligned}$$

The 6 has no $Q$, so it is the total fixed cost ($TFC$). The rest changes with output, so $TVC = 1.6Q^3 + 4Q^2$.

**Step 2: the average fixed cost (1 mark).**

$$\begin{aligned}
AFC &= \frac{TFC}{Q} &&\text{put } TFC \text{ in} \\
AFC &= \frac{6}{Q}
\end{aligned}$$

**Step 3: the average variable cost (1 mark).**

$$\begin{aligned}
AVC &= \frac{TVC}{Q} &&\text{put } TVC \text{ in} \\
AVC &= \frac{1.6Q^3 + 4Q^2}{Q} &&\text{divide each term by } Q \\
AVC &= 1.6Q^2 + 4Q
\end{aligned}$$

**Step 4: the marginal cost (2 marks).** It is how fast the total cost rises with output, so differentiate.

$$\begin{aligned}
MC &= \frac{d(TC)}{dQ} &&\text{put } TC \text{ in} \\
MC &= \frac{d}{dQ}\left(1.6Q^3 + 4Q^2 + 6\right) &&\text{differentiate each term} \\
MC &= 4.8Q^2 + 8Q
\end{aligned}$$

**Check:** $AFC + AVC = \frac{6}{Q} + 1.6Q^2 + 4Q$, which is the $AC$ we were given.

**Revise:** [[engineering-economics/03-cost-concepts-2|03 — Cost Concepts 2]], [[engineering-economics/32-production-2|32 — Production 2]].

</details>

### (c) MC equals AC at the lowest AC
<!-- q: open id="c699eea0" marks="6" -->

Given $TC = Q^3 - 21Q^2 + 500Q$, demonstrate vigorously that MC = AC when AC is at Minimum. (6 marks)

<details><summary>Solution</summary>

**Step 1: the average cost (1 mark).**

$$\begin{aligned}
AC &= \frac{TC}{Q} &&\text{put } TC \text{ in} \\
AC &= \frac{Q^3 - 21Q^2 + 500Q}{Q} &&\text{divide each term by } Q \\
AC &= Q^2 - 21Q + 500
\end{aligned}$$

**Step 2: where AC is lowest (2 marks).** At the lowest point the slope is zero.

$$\begin{aligned}
\frac{d(AC)}{dQ} &= 0 &&\text{put } AC \text{ in and differentiate} \\
2Q - 21 &= 0 &&\text{add 21 to both sides} \\
2Q &= 21 &&\text{divide both sides by 2} \\
Q &= 10.5
\end{aligned}$$

It is a minimum and not a maximum, because the second derivative of $AC$ is 2, which is above zero.

**Step 3: AC at that output (1 mark).**

$$\begin{aligned}
AC &= Q^2 - 21Q + 500 &&\text{put } Q = 10.5 \text{ in} \\
AC &= 10.5^2 - 21(10.5) + 500 &&\text{work out each term} \\
AC &= 110.25 - 220.5 + 500 &&\text{subtract, then add} \\
AC &= 389.75
\end{aligned}$$

**Step 4: MC at that output (2 marks).**

$$\begin{aligned}
MC &= \frac{d(TC)}{dQ} &&\text{put } TC \text{ in and differentiate} \\
MC &= 3Q^2 - 42Q + 500 &&\text{put } Q = 10.5 \text{ in} \\
MC &= 3(10.5)^2 - 42(10.5) + 500 &&\text{work out each term} \\
MC &= 330.75 - 441 + 500 &&\text{subtract, then add} \\
MC &= 389.75
\end{aligned}$$

Both are **389.75** at $Q = 10.5$, so $MC = AC$ where $AC$ is at its minimum.

![Average cost and marginal cost against output. Marginal cost is below average cost while average cost falls, crosses it at the lowest point, output 10.5 and cost 389.75, and is above it afterwards](../../engineering-economics/images/ecn451-m2-ac-mc.svg)

**Why it always works.** Below the average, the next unit pulls the average down. Above it, the next unit pulls the average up. So the average stops falling exactly where the two are equal.

**Revise:** [[engineering-economics/32-production-2|32 — Production 2]].

</details>

### (d) Internal and external economies of scale
<!-- q: open id="d2fceb3d" marks="4" -->

Briefly distinguish between internal economies of scale and external economies of scale. (4 marks)

<details><summary>Solution</summary>

Economies of scale means that the cost of each unit falls as more is produced.

**Internal economies come from the firm itself growing (1 mark).** They belong to that firm alone. **Example (1 mark):** a cement company buys limestone in bulk at a lower price and spreads the cost of one large kiln over more bags.

**External economies come from the whole industry or area growing (1 mark).** Every firm there gains, even one that stays small. **Example (1 mark):** many computer sellers gather in Ikeja's Computer Village. Suppliers, repairers and trained workers come to them, so each shop's costs fall.

**Revise:** internal and external economies of scale in [[engineering-economics/20-cost-estimation-2|20 — Cost Estimation 2]].

</details>

## Question 5

### (a) Break-even analysis
<!-- q: open id="7beb278c" marks="6" -->

What is break-even analysis, and how can it be used to determine the sustainability of a business? Provide a numerical example. (6 marks)

<details><summary>Solution</summary>

**Break-even analysis finds the level of sales at which total revenue equals total cost, so the business makes no profit and no loss (1 mark).**

**How it shows whether a business can last (2 marks):**

1. Compare expected sales with the break-even point. A business that keeps selling below it loses money and can't go on for long (1 mark).
2. The gap above it is the **margin of safety**: how far sales can fall before losses start. It also lets the owner test a change in price, rent or cost before making it (1 mark).

**Example (3 marks).** A water factory has a fixed cost of ₦600,000 a month. It sells a bag of sachet water for ₦400, and each bag costs ₦250 to make. It expects to sell 5,000 bags.

$$\begin{aligned}
\text{break-even} &= \frac{\text{fixed cost}}{\text{price} - \text{variable cost}} &&\text{put the values in} \\
\text{break-even} &= \frac{600000}{400 - 250} &&\text{subtract at the bottom} \\
\text{break-even} &= \frac{600000}{150} &&\text{divide} \\
\text{break-even} &= 4000 \text{ bags}
\end{aligned}$$

$$\begin{aligned}
\text{margin of safety} &= \frac{\text{expected} - \text{break-even}}{\text{expected}} \times 100 &&\text{put the values in} \\
\text{margin of safety} &= \frac{5000 - 4000}{5000} \times 100 &&\text{subtract, divide, then multiply by 100} \\
\text{margin of safety} &= 20\%
\end{aligned}$$

The factory can last as long as it sells more than 4,000 bags a month. Its sales can fall by 20% before it starts to lose money.

![Break-even chart of the water factory. Total cost starts at 600,000 naira and revenue starts at zero; they cross at 4,000 bags and 1.6 million naira. At the expected 5,000 bags the revenue is 2 million and the cost 1.85 million](../../engineering-economics/images/ecn451-m2-break-even.svg)

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

### (b) Two kinds of cash flow diagram
<!-- q: open id="bfca0f3e" marks="4" -->

Compare and contrast revenue-dominated and cost-dominated cash flow diagrams. Provide an example of each. (4 marks)

<details><summary>Solution</summary>

**How they are alike (1 mark).** Both show money on a time line, with arrows up for money in and arrows down for money out. Both usually start with a large cost at year 0.

**How they differ (1 mark).** In a **revenue-dominated** diagram most of the arrows point up, because the project earns money. We pick the option with the highest present worth. In a **cost-dominated** diagram most or all of the arrows point down, and the only money in may be the salvage value. We pick the option with the lowest cost.

**Example of revenue-dominated (1 mark).** A bus costs ₦10 million and brings in ₦4 million a year for 4 years.

**Example of cost-dominated (1 mark).** A hospital's standby generator costs ₦10 million, takes ₦2 million a year to run for 4 years and is sold for ₦1 million at the end.

![Two cash flow diagrams. The bus: 10 million down at year 0, then 4 million up in each of years 1 to 4. The generator: 10 million down at year 0, 2 million down in each of years 1 to 4, and only 1 million up, the salvage value in year 4](../../engineering-economics/images/ecn451-m2-two-diagrams.svg)

**Revise:** the two kinds of cash flow diagram in [[engineering-economics/04-time-value-of-money-1|04 — Time Value of Money 1]].

</details>

### (c) Profitability index
<!-- q: open id="28ab094b" marks="10" -->

An Engineering firm invests ₦180,000 in a project with annual cash inflows of ₦55,000 for six years. It incurs ₦10,000 maintenance cost annually, and at the end of year 6, it has a salvage value of ₦40,000. The discount rate is 9%. Compute the Profitability Index (PI) and interpret your result. (10 marks)

<details><summary>Solution</summary>

**The profitability index (PI) is the present value of the money a project brings in, divided by the money put in at the start.** Above 1, the project earns more than it costs.

**Step 1: the net inflow each year (1 mark).**

$$\begin{aligned}
A &= \text{inflow} - \text{maintenance} &&\text{put the values in} \\
A &= 55000 - 10000 &&\text{subtract} \\
A &= 45000
\end{aligned}$$

**Step 2: the present value of the six equal inflows (3 marks).**

$$\begin{aligned}
PV_1 &= A \times \frac{1 - (1 + i)^{-n}}{i} &&\text{put the values in} \\
PV_1 &= 45000 \times \frac{1 - 1.09^{-6}}{0.09} &&\text{work out the fraction} \\
PV_1 &= 45000 \times 4.485919 &&\text{multiply} \\
PV_1 &= 201866
\end{aligned}$$

**Step 3: the present value of the salvage (2 marks).**

$$\begin{aligned}
PV_2 &= \frac{S}{(1 + i)^n} &&\text{put the values in} \\
PV_2 &= \frac{40000}{1.09^6} &&\text{divide} \\
PV_2 &= 23851
\end{aligned}$$

**Step 4: the total (1 mark).**

$$\begin{aligned}
PV &= PV_1 + PV_2 &&\text{put the values in} \\
PV &= 201866 + 23851 &&\text{add} \\
PV &= 225717
\end{aligned}$$

**Step 5: the profitability index (2 marks).**

$$\begin{aligned}
PI &= \frac{PV}{\text{investment}} &&\text{put the values in} \\
PI &= \frac{225717}{180000} &&\text{divide} \\
PI &\approx 1.25
\end{aligned}$$

**Step 6: what it means (1 mark).** The PI is above 1, so **accept the project**. Each ₦1 invested brings back about ₦1.25 in today's money. That agrees with the NPV, which is 225,717 − 180,000 = +₦45,717.

**Revise:** the profitability index in [[engineering-economics/36-capital-budgeting-2|36 — Capital Budgeting 2]], and present worth in [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

## About this mock exam

These are the questions and marks of the 2024/2025 ECN 471 / GEG 501 paper. The data at the top of Questions 2 (a) and 3 (b) is repeated in each part, so that each part can be read on its own. The examples in Questions 4 (a), 4 (d), 5 (a) and 5 (b) are ours, because the paper asks for an example and gives none. `scripts/diagrams/ecn451_mocks.py` works out every number again and draws the pictures.
