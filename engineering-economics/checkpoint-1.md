---
id: 254da0fe-c0a2-4310-9b6a-ec5670fde8f7
kind: checkpoint
minutes: 60
---

# Engineering Economics Checkpoint 1: The Basics and the Time Value of Money

A 1-hour test on [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] to [[engineering-economics/10-inflation-2|lesson 10]] (Parts 1 and 2), leaning on the newest lessons: compound interest, the interest factors, gradient series, nominal and effective interest, inflation and tax. Take it when you've finished [[engineering-economics/10-inflation-2|lesson 10]], before Part 3.

**Instructions:** answer **all 20 questions**. The paper is out of 51 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the sketch and the note, mark yourself against the worked answer after you submit. Every question uses fresh numbers, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="fcb1ff85" marks="2" -->
Which idea is the starting point of all economics, including engineering economics? (2 marks)

- [ ] Inflation
- [x] Scarcity
- [ ] Profit maximisation
- [ ] Interest

<details><summary>Solution</summary>

Scarcity. Resources are limited, so choices must be made between alternatives — engineering economics turns that choosing into numbers.

**Revise:** [[engineering-economics/01-introduction-to-engineering-economics|01 — Introduction to Engineering Economics]].

</details>

## Question 2
<!-- q: open id="3c59dd9c" marks="3" -->
List the seven steps of an engineering economic decision, in order. (3 marks)

<details><summary>Solution</summary>

1. Identify the problem or investment need (alternatives, constraints, objectives defined).
2. Develop feasible alternatives.
3. Estimate the cash flows (initial, operating, maintenance, salvage).
4. Compare options using economic criteria (PW, AW, IRR, BCR).
5. Consider risk and uncertainty.
6. Select the best option.
7. Implement and monitor performance.

**Revise:** [[engineering-economics/01-introduction-to-engineering-economics|01 — Introduction to Engineering Economics]].

</details>

## Question 3
<!-- q: exact id="b0e6f34c" marks="2" answer="25000" accept="25,000|₦25,000" -->
A printer's total cost is $y = 25000 + 85x$, where $x$ is copies printed. What is the total cost if it prints nothing at all, in naira? (2 marks)

<details><summary>Solution</summary>

$25{,}000 + 85 \times 0 = \mathbf{₦25{,}000}$. The fixed cost stands even at zero output — that intercept is the whole lesson.

**Revise:** [[engineering-economics/02-cost-concepts-1|02 — Cost Concepts 1]].

</details>

## Question 4
<!-- q: mcq id="72813801" marks="2" -->
A firm spent ₦4 million on a feasibility study last year and is now choosing between two plant designs costing ₦40M and ₦55M in future spend. How should the ₦4M be treated? (2 marks)

- [ ] Added to both designs' costs
- [x] Ignored: it is sunk, the same whichever design is chosen
- [ ] Charged to the cheaper design only
- [ ] Counted as the opportunity cost

<details><summary>Solution</summary>

Ignored. Sunk costs are already committed and unrecoverable; only future costs differ between the designs, and only differences can sway a decision.

**Revise:** [[engineering-economics/02-cost-concepts-1|02 — Cost Concepts 1]].

</details>

## Question 5
<!-- q: exact id="386efbe6" marks="2" answer="80" accept="₦80" -->
A bakery's total cost for one day is ₦48,000 and it bakes 600 loaves. What is the average cost per loaf, in naira? (2 marks)

<details><summary>Solution</summary>

$\text{Average cost} = 48{,}000 \div 600 = \mathbf{₦80}$ a loaf.

**Revise:** [[engineering-economics/03-cost-concepts-2|03 — Cost Concepts 2]].

</details>

## Question 6
<!-- q: exact id="0bb9c469" marks="2" answer="43" accept="₦43" -->
A workshop's total cost of making 40 units is ₦2,960, and of making 41 units is ₦3,003. What is the marginal cost of the 41st unit, in naira? (2 marks)

<details><summary>Solution</summary>

$MC = TC(41) - TC(40) = 3{,}003 - 2{,}960 = \mathbf{₦43}$ — fixed cost cancels in the subtraction.

**Revise:** [[engineering-economics/03-cost-concepts-2|03 — Cost Concepts 2]].

</details>

## Question 7
<!-- q: sketch id="bcb6ef24" marks="4" -->
Draw the cash flow diagram, from the borrower's side, for this loan: borrow ₦6,000 at 7%. At the end of year 1 repay half the principal plus interest; at the end of year 2 repay the other half plus interest. Label every amount. (4 marks)

<details><summary>Solution</summary>

![Checkpoint cash flow diagram: borrowing 6,000 naira at 7 percent, an upward arrow of 6,000 at year 0, downward repayments of 3,420 at the end of year 1 (half principal plus interest on the full 6,000) and 3,210 at the end of year 2 (half principal plus interest on the 3,000 still owed), from the borrower side](images/ee-cp1-cashflow.svg)

What to check in your drawing:

- A horizontal time line marked 0, 1, 2.
- Year 1 repayment is **3,420**, not 3,210: interest $0.07 \times 6{,}000 = 420$ on the full balance, plus ₦3,000 principal.
- Year 2 repayment is **3,210**: interest $0.07 \times 3{,}000 = 210$ on the half still owed.
- Up arrow at 0 (money in), down arrows at 1 and 2 (repayments out), borrower side stated.

**Revise:** [[engineering-economics/04-time-value-of-money-1|04 — Time Value of Money 1]].

</details>

## Question 8
<!-- q: mcq id="bb16a8c9" marks="2" -->
A project pays ₦80,000 insurance on 1 January every year, starting at time 0. Where do the insurance arrows belong? (2 marks)

- [x] At the starts of the periods: years 0, 1 and 2, pointing down
- [ ] At the ends of the periods: years 1, 2 and 3, pointing down
- [ ] Combined into one arrow at year 3

<details><summary>Solution</summary>

Insurance is a start-of-period flow, and the first payment falls at time 0 itself — arrows at years 0, 1 and 2, down (owner paying).

**Revise:** [[engineering-economics/04-time-value-of-money-1|04 — Time Value of Money 1]].

</details>

## Question 9
<!-- q: exact id="d6e5907a" marks="3" answer="233105.22" sigfigs="4" tolerance="5" -->
₦180,000 is invested at 9% compounded annually for 3 years. What does it grow to, in naira? (3 marks)

<details><summary>Solution</summary>

$F = P(1+i)^n = 180{,}000 \times 1.09^3 = 180{,}000 \times 1.295029 = \mathbf{₦233{,}105.22}$.

**Revise:** [[engineering-economics/05-time-value-of-money-2|05 — Time Value of Money 2]].

</details>

## Question 10
<!-- q: exact id="28178676" marks="3" answer="427068.15" sigfigs="4" tolerance="20" -->
You will receive ₦600,000 in 3 years. At 12% compounded annually, what is it worth today, in naira? (3 marks)

<details><summary>Answer</summary>

$P = \frac{F}{(1+i)^n} = \frac{600{,}000}{1.12^3} = \frac{600{,}000}{1.404928} \approx \mathbf{₦427{,}068}$.

**Revise:** [[engineering-economics/05-time-value-of-money-2|05 — Time Value of Money 2]].

</details>

## Question 11
<!-- q: exact id="7d53c2f4" marks="3" answer="416059.17" sigfigs="4" tolerance="20" -->
A project saves ₦90,000 at the end of each year for 6 years. At 8%, what are the savings worth today, in naira? (3 marks)

<details><summary>Solution</summary>

$P = A(P/A, 8\%, 6) = 90{,}000 \times 4.622880 = \mathbf{₦416{,}059.17}$.

**Revise:** [[engineering-economics/06-interest-factors-1|06 — Interest Factors 1]].

</details>

## Question 12
<!-- q: exact id="c4f279ca" marks="3" answer="324684.37" sigfigs="4" tolerance="20" -->
A firm borrows ₦1,200,000 at 11%, to be repaid in 5 equal end-of-year payments. What is each payment, in naira? (3 marks)

<details><summary>Solution</summary>

$A = P(A/P, 11\%, 5) = 1{,}200{,}000 \times 0.270570 = \mathbf{₦324{,}684.37}$ a year.

**Revise:** [[engineering-economics/06-interest-factors-1|06 — Interest Factors 1]].

</details>

## Question 13
<!-- q: exact id="7ffa27ab" marks="3" answer="35860.76" sigfigs="4" tolerance="10" -->
A cost is ₦25,000 in year 1 and rises by ₦6,000 every year for 5 years. At 10%, $(A/G, 10\%, 5) = 1.810126$. What equal yearly amount is the same as these rising costs, in naira? (3 marks)

<details><summary>Solution</summary>

Equal yearly amount $=$ base $+\ G(A/G) = 25{,}000 + 6{,}000 \times 1.810126 = \mathbf{₦35{,}860.76}$ a year (the base goes through as itself; A/G handles only the gradient).

**Revise:** [[engineering-economics/07-interest-factors-2|07 — Interest Factors 2]].

</details>

## Question 14
<!-- q: exact id="492b036b" marks="3" answer="48032.61" sigfigs="4" tolerance="10" -->
A cost has no base amount: ₦0 in year 1, rising by ₦7,000 every year for 5 years. At 10%, $(P/G, 10\%, 5) = 6.861802$. What is its present value, in naira? (3 marks)

<details><summary>Solution</summary>

$P = G(P/G) = 7{,}000 \times 6.861802 = \mathbf{₦48{,}032.61}$ — P/G alone, because there is no base annuity to add.

**Revise:** [[engineering-economics/07-interest-factors-2|07 — Interest Factors 2]].

</details>

## Question 15
<!-- q: exact id="0038ba61" marks="2" answer="0.1587" sigfigs="3" accept="15.87%|15.9%" -->
A nominal rate of 15% a year is compounded quarterly. What is the effective annual rate, as a decimal? (2 marks)

<details><summary>Solution</summary>

$i_{\text{eff}} = (1 + 0.15/4)^4 - 1 = 1.0375^4 - 1 = \mathbf{0.1587}$, about 15.87% — above the stated 15%.

**Revise:** [[engineering-economics/08-nominal-and-effective-interest|08 — Nominal and Effective Interest]].

</details>

## Question 16
<!-- q: exact id="7e9209e1" marks="2" answer="1500000" accept="1,500,000|₦1,500,000" -->
A town wants a fund paying a ₦90,000 yearly bill forever at 6%, without touching the fund. How much must it set aside, in naira? (2 marks)

<details><summary>Solution</summary>

$P = A/i = 90{,}000/0.06 = \mathbf{₦1{,}500{,}000}$. The fund's yearly interest, 6% of ₦1,500,000, is exactly ₦90,000.

**Revise:** [[engineering-economics/08-nominal-and-effective-interest|08 — Nominal and Effective Interest]].

</details>

## Question 17
<!-- q: exact id="5a0c8c52" marks="3" answer="0.0631" sigfigs="3" tolerance="0.0005" accept="6.31%|6.3%" -->
A bank pays a nominal rate of 18% and inflation is 11%. Use the Fisher equation to find the real interest rate, as a decimal. (3 marks)

<details><summary>Solution</summary>

$1 + i_{\text{real}} = \frac{1.18}{1.11} = 1.0631$, so $i_{\text{real}} = \mathbf{0.0631}$, about 6.31%. (Subtracting gives 7% — too high.)

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

## Question 18
<!-- q: exact id="b7c583a9" marks="2" answer="80000" accept="80,000|₦80,000" -->
A worker's nominal wage is ₦88,000 a month and the price index is 1.1. What is the real wage in base-year naira? (2 marks)

<details><summary>Solution</summary>

Real $=$ nominal $\div$ index $= 88{,}000/1.1 = \mathbf{₦80{,}000}$.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

## Question 19
<!-- q: gap id="4b14faee" marks="3" answers="10500;16500;3000" -->
A shop buys 200 units at ₦30, then 200 at ₦45. It sells 300 units at ₦90 each (revenue ₦27,000). Today's replacement price is ₦45. Fill in the gaps. FIFO cost of goods sold is ₦___, FIFO profit is ₦___, and FIFO overstates profit against current cost by ₦___. (3 marks)

<details><summary>Solution</summary>

FIFO cost $= 200 \times 30 + 100 \times 45 = ₦10{,}500$; profit $= 27{,}000 - 10{,}500 = ₦16{,}500$. Current-cost profit $= 27{,}000 - 300 \times 45 = ₦13{,}500$, so overstatement $= 16{,}500 - 13{,}500 = \mathbf{₦3{,}000}$ of holding gain.

**Revise:** [[engineering-economics/10-inflation-2|10 — Inflation 2]].

</details>

## Question 20
<!-- q: mcq id="4beb4c39" marks="2" -->
Inflation is 10%. A tax threshold fixed at ₦1,000,000 is *not* indexed, and a worker earning ₦950,000 gets an exactly-10% pay rise to ₦1,045,000. What happens? (2 marks)

- [ ] Nothing: real income is unchanged, so tax is unchanged
- [x] Bracket creep: nominal income crosses the threshold and more tax is due, on unchanged real income
- [ ] Indexation removes the higher tax automatically

<details><summary>Solution</summary>

Bracket creep. Real income is unchanged ($1{,}045{,}000/1.1 = ₦950{,}000$), but the nominal threshold stayed at ₦1,000,000, so the worker is now taxed in the higher bracket on the same purchasing power. Only indexation of the threshold would stop it.

**Revise:** [[engineering-economics/10-inflation-2|10 — Inflation 2]].

</details>

## About this checkpoint

Questions are new, written from [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]]–[[engineering-economics/10-inflation-2|lesson 10]] with fresh numbers, leaning on Part 2 ([[engineering-economics/04-time-value-of-money-1|lesson 04]]–[[engineering-economics/10-inflation-2|lesson 10]] each carry at least one question). Every number is asserted in `check_sweep_numbers_30_38()` in `scripts/diagrams/engineering_economics_sweep.py` before it enters the paper; the sketch answer picture (`ee-cp1-cashflow.svg`) is drawn by the same script.
