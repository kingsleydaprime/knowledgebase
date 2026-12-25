---
id: a1f943d8-e113-48ca-be75-374ccc424f48
kind: exam
minutes: 120
choose: 3
---

# ECN 451 Mock Exam 3

A full 2-hour paper in the genuine GEG 501 format (the 2025/2026 paper: Question 1 compulsory, then any two others), with fresh numbers throughout. Sit it closed-book, on paper, in one go.

**Instructions:** answer **Question 1 and any two other questions**. Question 1 carries 25 marks and the others 20 each, so the paper is out of 65 marks. Time allowed: **2 hours**. The app counts your best three questions, so answer Question 1: it is worth the most. For the longer parts, write on paper, then mark yourself against the worked answers after you submit.

## Question 1

### (a) Short notes on any two (2.5 marks each)
<!-- q: open id="5442d518" marks="5" -->
Write short notes on any **two** of: (i) gradient series; (ii) relevant and sunk costs in project comparison; (iii) the limitations of the payback period. (5 marks)

<details><summary>Solution</summary>

**Any two complete notes score 5 (2.5 each). Model points:**

(i) **Gradient series (2.5).** A cash flow rising by a constant $G$ every period from zero in year 1: split into a level base annuity plus the gradient, valued with A/G (equal yearly amount) or P/G (present worth). Used for rising maintenance, labour or fuel costs. Factors: $(A/G,i,n) = \frac{1}{i} - \frac{n}{(1+i)^n-1}$.

(ii) **Relevant and sunk costs (2.5).** Relevant costs change with the decision (incremental, opportunity, out-of-pocket); irrelevant costs do not and are ignored. Sunk costs — already committed, unrecoverable — are the classic irrelevant cost: the same in every future, so they cannot sway a comparison.

(iii) **Payback limits (2.5).** Simple payback ignores the time value of money and everything after the payback year; discounted payback fixes timing but still ignores post-payback flows and gives no profitability measure. It is a liquidity screen, never a verdict alone — PW/IRR/BCR decide, payback screens.

**Revise:** [[engineering-economics/07-interest-factors-2|07 — Interest Factors 2]], [[engineering-economics/02-cost-concepts-1|02 — Cost Concepts 1]], [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

### (b) Present worth of a new line
<!-- q: open id="556a77ae" marks="5" -->
A firm considers a new line costing ₦45 million, returning ₦12 million a year for 6 years with salvage ₦5 million at year 6. MARR 12%. Determine the present worth. (5 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $PW = -C_0 + A(P/A,i,n) + S(P/F,i,n)$.

**Factors (2 marks).** $(P/A,12\%,6) = 4.111407$; $(P/F,12\%,6) = 0.506631$.

**Values (2 marks).** $PW = -45 + 12(4.111407) + 5(0.506631) = -45 + 49.337 + 2.533 = \mathbf{+₦6.87}$ million (6.870 before rounding).

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

### (c) Annual worth
<!-- q: open id="f9e28b9b" marks="5" -->
Compute the equivalent annual worth of the line in part (b) at 12%. (5 marks)

<details><summary>Solution</summary>

**Formula (2 marks).** $AW = PW \times (A/P,i,n)$.

**Factor (1 mark).** $(A/P,12\%,6) = 0.243227$.

**Values (2 marks).** $AW = 6.870043 \times 0.243227 = \mathbf{₦1.67}$ million a year (1.6710 before rounding) — positive, agreeing with PW.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

### (d) Internal rate of return
<!-- q: open id="bf08ea13" marks="5" -->
Determine the IRR of the line in part (b) by trial and interpolation. (5 marks)

<details><summary>Solution</summary>

**Bracketing trials (3 marks).** At 12%: PW $= +₦6.87$m (part (b)). At 18%: $(P/A,18\%,6) = 3.497604$, $(P/F,18\%,6) = 0.370432$,PW $= -45 + 12(3.497604) + 5(0.370432) = -45 + 41.971 + 1.852 = -₦1.18$m. Sign change, so IRR lies between 15%… check 15% first: PW $= -45 + 12(3.784483) + 5(0.497177) = +₦2.90$m — still positive, so bracket 15–18%.

**Interpolation (2 marks).** $IRR \approx 15 + 3 \times \frac{2.90}{2.90+1.18} = 15 + 2.13 = \mathbf{17.13\%}$ (exact IRR ≈ 17.02%).

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

### (e) Advice
<!-- q: open id="733871a4" marks="2" -->
Advise whether the line should be accepted. (2 marks)

<details><summary>Solution</summary>

**Accept (2 marks).** PW positive (+₦6.87m), AW positive (+₦1.67m/yr) and IRR ≈17% comfortably above the 12% MARR — all three criteria agree, with a healthier margin than Mock 1's project.

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

### (f) The IRR-alone error
<!-- q: open id="f6946382" marks="3" -->
A colleague ranks two mutually exclusive projects by IRR alone and picks the higher percentage. Explain the error and the correct procedure. (3 marks)

<details><summary>Solution</summary>

**Size blindness (1 mark).** IRR is a percentage: a small project can earn 30% on ₦1m (adding ₦182 of PW at 10%) while a bigger one earns 25% on ₦2m (adding ₦273) — [[engineering-economics/13-comparing-alternatives-3|lesson 13]]'s example. Ranking by % picks less wealth.

**Procedure (2 marks).** Ensure both projects are acceptable first (IRR ≥ MARR/PW > 0), then apply *incremental* IRR: form the difference cash flow (bigger − smaller), and accept the bigger project only if the incremental IRR beats the MARR. Incremental IRR and PW always agree.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

## Question 2

A company buys equipment for ₦84 million, 6-year life, zero salvage. Tax rate 30%, inflation 7% a year, real MARR 9%.

### (a)(i) Straight-line depreciation
<!-- q: exact id="a1b9827a" marks="4" answer="14000000" accept="14,000,000|₦14M|14M" -->
Find the annual depreciation using straight line. (4 marks)

<details><summary>Solution</summary>

$D = 84/6 = \mathbf{₦14}$m a year (14,000,000).

**Revise:** [[engineering-economics/16-depreciation-2|16 — Depreciation 2]].

</details>

### (a)(ii) Sum-of-the-years digits, year 1
<!-- q: exact id="531839cb" marks="4" answer="24000000" accept="24,000,000|₦24M|24M" -->
Find the year-1 depreciation using sum-of-the-years digits. (4 marks)

<details><summary>Solution</summary>

SYD $= 21$; year 1 fraction $6/21$: $D_1 = \frac{6}{21} \times 84 = \mathbf{₦24}$m (24,000,000) — accelerated against straight line's ₦14m.

**Revise:** [[engineering-economics/17-depreciation-3|17 — Depreciation 3]].

</details>

### (b) Year-1 tax savings under both
<!-- q: gap id="fcd195bd" marks="4" answers="4200000;7200000" -->
Find the year-1 tax saving from depreciation under straight line and under SYD, in naira. Straight line: ___. SYD: ___. (4 marks)

<details><summary>Solution</summary>

Saving $= D \times 0.30$: straight line $14\text{m} \times 0.30 = \mathbf{₦4{,}200{,}000}$; SYD year 1 $24\text{m} \times 0.30 = \mathbf{₦7{,}200{,}000}$. Same ₦25.2m total shield over the life; SYD simply collects it sooner — worth more today.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

### (c) Nominal MARR
<!-- q: exact id="e221d6c3" marks="3" answer="0.1663" sigfigs="3" accept="16.63%|16.6%" -->
Convert the real MARR to nominal using the Fisher equation, as a decimal. (3 marks)

<details><summary>Solution</summary>

$1 + i_{\text{nominal}} = 1.09 \times 1.07 = 1.1663$, so $i_{\text{nominal}} = \mathbf{0.1663}$, or 16.63%.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

### (d) Method, timing, NPV and tax
<!-- q: open id="b750c2fe" marks="3" -->
Explain how the depreciation method affects (i) cash-flow timing, (ii) net present value, (iii) tax liability. (3 marks)

<details><summary>Solution</summary>

**(i) Timing (1 mark).** SYD deducts ₦24m in year 1 against straight line's ₦14m: tax lower and cash higher early, reversed later — deferred tax, an interest-free government loan.

**(ii) NPV (1 mark).** Identical ₦25.2m total saving, but SYD's arrives earlier, so its present value — and the project's NPV — is higher at any positive MARR.

**(iii) Tax liability (1 mark).** At a constant 30% rate the life-total tax is the same under both methods; only its timing across years 1–6 changes.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

### (e) Inflation consistency
<!-- q: open id="113a6e39" marks="2" -->
Discuss why real-versus-nominal consistency is critical under inflation in project evaluation. (2 marks)

<details><summary>Solution</summary>

**Pairing rule (1 mark).** Nominal (inflation-inclusive) flows must be discounted at nominal rates (16.63% here), real flows at real rates (9%). Mixing them counts inflation twice or drops it entirely, corrupting PW either way.

**Depreciation care (1 mark).** Depreciation is fixed on historical cost in nominal naira; in a nominal analysis it stays uninflated, so its real shield erodes each year — a frequent forecast error.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]], [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

## Question 3

### (a) Five CVP assumptions
<!-- q: open id="43588be3" marks="5" -->
Identify and discuss briefly five assumptions underlying cost-volume-profit analysis. (5 marks)

<details><summary>Solution</summary>

1. Selling price constant per unit at all volumes.
2. Costs linear: cleanly separable into fixed (constant total) and variable (constant per unit) parts.
3. Fixed costs constant in total, variable cost per unit constant, within the relevant range.
4. Sales mix constant in a multi-product firm.
5. Production equals sales (inventories unchanged). (1 mark each with brief discussion.)

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

### (b) A break-even built from raw costs
<!-- q: exact id="1c4ce155" marks="3" answer="105" accept="₦105" -->
A product sells for ₦150. Per unit: materials ₦40, labour ₦35, variable overhead ₦25, delivery ₦5. Fixed factory cost ₦900,000, administration ₦250,000. The selling and distribution total is ₦500,000 at a budget of 10,000 units, including that ₦5 delivery. (i) Variable cost per unit, in naira? (3 marks)

<details><summary>Solution</summary>

Variable cost $= 40 + 35 + 25 + 5 = \mathbf{₦105}$ per unit (system sorting first: every per-unit item in, whatever its account name).

**Revise:** [[engineering-economics/27-break-even-analysis-2|27 — Break-Even Analysis 2]].

</details>

### (b)(ii) Total fixed cost
<!-- q: exact id="9abed826" marks="3" answer="1600000" accept="1,600,000|₦1,600,000" -->
Using the figures in part (b), what is total fixed cost, in naira? (3 marks)

<details><summary>Solution</summary>

Split the mixed selling cost: variable part $5 \times 10{,}000 = ₦50{,}000$, fixed part $500{,}000 - 50{,}000 = ₦450{,}000$. Fixed total $= 900{,}000 + 450{,}000 + 250{,}000 = \mathbf{₦1{,}600{,}000}$.

**Revise:** [[engineering-economics/27-break-even-analysis-2|27 — Break-Even Analysis 2]].

</details>

### (b)(iii) Break-even units
<!-- q: exact id="6c38189b" marks="3" answer="35556" sigfigs="4" tolerance="2" accept="35,556" -->
Using the figures in part (b), what is the break-even point in units? (3 marks)

<details><summary>Solution</summary>

Contribution $= 150 - 105 = ₦45$. BEP $= 1{,}600{,}000/45 = 35{,}555.6 \to \mathbf{35{,}556}$ units (round up: 35,555 units still loses money).

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

### (b)(iv) Units for a target profit
<!-- q: exact id="1c7e6d45" marks="3" answer="40000" accept="40,000" -->
Using the figures in part (b), how many units give a profit of ₦200,000? (3 marks)

<details><summary>Solution</summary>

Units $= \frac{1{,}600{,}000 + 200{,}000}{45} = \mathbf{40{,}000}$ units.

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

### (b)(v) The break-even chart
<!-- q: sketch id="60883e06" marks="3" -->
Draw the break-even chart for the product in part (b) (price ₦150, variable cost ₦105, fixed cost ₦1,600,000), marking break-even and the 40,000-unit target point. (3 marks)

<details><summary>Solution</summary>

![Break-even chart answer for price 150, variable cost 105 and fixed cost 1,600,000 naira: revenue and total cost cross at 35,556 units (35,555.6 exactly), with the target-profit point for 200,000 naira profit at 40,000 units beyond it](../../engineering-economics/images/ee-mock2-be-chart.svg)

What to check in your drawing:

- Fixed-cost line flat at ₦1,600,000; total-cost line rising ₦105 a unit from it; revenue from the origin at ₦150 a unit.
- Crossing labelled at **35,556 units** (the rounded-up whole-unit break-even from part (iii)).
- Target point at **40,000 units** (from part (iv)) sitting beyond break-even, profit growing thereafter.

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

## Question 4

A firm sells P at ₦20 (variable cost ₦11) and Q at ₦26 (variable cost ₦14) in the ratio 3P:2Q. Fixed costs are ₦90,000 and budgeted revenue is ₦260,000.

### (i) Margin of safety, amount and percentage
<!-- q: exact id="096bc800" marks="4" answer="62320" accept="62,320" -->
Calculate the margin of safety in sales revenue, in naira. (4 marks)

<details><summary>Solution</summary>

Contribution per mix $= 3(9) + 2(12) = 51$; mixes $= 90{,}000/51 = 1{,}764.7 \to 1{,}765$; revenue per mix $= 3(20) + 2(26) = 112$; break-even revenue $= 1{,}765 \times 112 = ₦197{,}680$. MOS $= 260{,}000 - 197{,}680 = \mathbf{₦62{,}320}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (ii) Contribution per mix
<!-- q: exact id="50d534f4" marks="4" answer="51" -->
Calculate the contribution per mix, in naira. (4 marks)

<details><summary>Solution</summary>

P contribution $= 20 - 11 = 9$; Q $= 26 - 14 = 12$. Per mix $(3\text{P} + 2\text{Q}) = 3(9) + 2(12) = \mathbf{₦51}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (iii) Break-even mixes
<!-- q: exact id="e00ad4ba" marks="4" answer="1765" accept="1,765" -->
Calculate the break-even point in mixes. (4 marks)

<details><summary>Solution</summary>

Mixes $= 90{,}000/51 = 1{,}764.7 \to \mathbf{1{,}765}$ mixes (round up).

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (iv) Break-even units
<!-- q: gap id="009cc325" marks="4" answers="5295;3530" -->
Calculate break-even units of P and of Q. P: ___, Q: ___. (4 marks)

<details><summary>Solution</summary>

$1{,}765 \times 3 = \mathbf{5{,}295}$ P; $1{,}765 \times 2 = \mathbf{3{,}530}$ Q.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (v) Margin of safety percentage
<!-- q: exact id="be8887c8" marks="4" answer="23.97" sigfigs="3" tolerance="0.1" accept="24%|23.97%" -->
Calculate the margin of safety as a percentage of budgeted revenue. (4 marks)

<details><summary>Solution</summary>

MOS\% $= \frac{62{,}320}{260{,}000} \times 100 = \mathbf{23.97\%}$ — sales can fall by almost a quarter before this firm loses money.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

## About this mock exam

Fresh paper in the 2025/2026 GEG 501 format (Question 1 compulsory at 25 marks, any two others at 20 each, 2 hours), written for this course. Every number is asserted in `check_sweep_numbers_30_38()` in `scripts/diagrams/engineering_economics_sweep.py`; the sketch answer picture (`ee-mock2-be-chart.svg`) is drawn by the same script.
