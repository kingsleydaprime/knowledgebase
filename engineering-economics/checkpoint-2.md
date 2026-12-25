---
id: 7520d22b-84de-4270-9790-31f8e75cdcdb
kind: checkpoint
minutes: 60
---

# Engineering Economics Checkpoint 2: Comparing Alternatives, Depreciation and Estimation

A 1-hour test on [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] to [[engineering-economics/19-cost-estimation-1|lesson 19]] (Parts 1 to 5), leaning on the newest lessons: present worth, annual worth, rate of return, benefit-cost ratio, the depreciation methods, tax, and cost estimation. Take it when you've finished [[engineering-economics/19-cost-estimation-1|lesson 19]], before Part 6.

**Instructions:** answer **all 22 questions**. The paper is out of 57 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the sketch and the note, mark yourself against the worked answer after you submit. Every question uses fresh numbers, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="ae595191" marks="3" answer="-222601" sigfigs="3" tolerance="10" accept="-222,601|₦-222,601" -->
A machine costs ₦2,600,000 and gives ₦750,000 a year for 4 years, with no salvage value. The MARR is 10%, so $(P/A, 10\%, 4) = 3.169865$. What is its present worth, in naira? (3 marks)

<details><summary>Solution</summary>

$PW = -2{,}600{,}000 + 750{,}000 \times 3.169865 = -2{,}600{,}000 + 2{,}377{,}399 = \mathbf{-₦222{,}601}$ — negative, so reject at a 10% MARR.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

## Question 2
<!-- q: exact id="349b47df" marks="3" answer="14245" sigfigs="4" tolerance="10" accept="14,245|₦14,245" -->
A project has present worth ₦54,000 over a 5-year life. At 10%, $(A/P, 10\%, 5) = 0.263797$. What is its annual worth, in naira? (3 marks)

<details><summary>Solution</summary>

$AW = PW \times (A/P) = 54{,}000 \times 0.263797 = \mathbf{₦14{,}245.06}$ a year.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

## Question 3
<!-- q: exact id="ba8641fb" marks="3" answer="15.5" sigfigs="3" tolerance="0.05" accept="15.5%" -->
A project's PW is +₦45 at 14% and −₦15 at 16%. Estimate its IRR by linear interpolation, in percent. (3 marks)

<details><summary>Solution</summary>

$IRR \approx 14 + (16-14) \times \frac{45}{45+15} = 14 + 2 \times 0.75 = \mathbf{15.5\%}$.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

## Question 4
<!-- q: exact id="0b0da9a3" marks="2" answer="1.5" -->
A bridge scheme has present value of benefits ₦27 billion and present value of costs ₦18 billion. What is its benefit-cost ratio? (2 marks)

<details><summary>Solution</summary>

$BCR = 27/18 = \mathbf{1.5}$ — above 1, so accept on the ratio test.

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

## Question 5
<!-- q: exact id="3fe006ae" marks="2" answer="2.5" accept="2.5 years" -->
A machine costs ₦600,000 and brings in ₦200,000 at the end of year 1, ₦250,000 at the end of year 2 and ₦300,000 at the end of year 3. What is its simple payback period, in years? (2 marks)

<details><summary>Solution</summary>

Cumulative inflows: ₦200,000, ₦450,000, ₦750,000 — crossing ₦600,000 during year 3. Payback $= 2 + \frac{600{,}000-450{,}000}{300{,}000} = \mathbf{2.5}$ years.

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

## Question 6
<!-- q: exact id="4a96ebff" marks="2" answer="10000000" accept="10,000,000|₦10,000,000" -->
An asset has first cost ₦11,500,000 and salvage value ₦1,500,000. What is its depreciable amount, in naira? (2 marks)

<details><summary>Solution</summary>

$FC - SV = 11{,}500{,}000 - 1{,}500{,}000 = \mathbf{₦10{,}000{,}000}$.

**Revise:** [[engineering-economics/15-depreciation-1|15 — Depreciation 1]].

</details>

## Question 7
<!-- q: exact id="27c98406" marks="3" answer="1200000" accept="1,200,000|₦1,200,000" -->
A machine costs ₦9,600,000, has salvage ₦1,200,000 and a 7-year life, depreciated by straight line. What is its yearly charge, in naira? (3 marks)

<details><summary>Solution</summary>

$D = \frac{9{,}600{,}000 - 1{,}200{,}000}{7} = \frac{8{,}400{,}000}{7} = \mathbf{₦1{,}200{,}000}$ a year.

**Revise:** [[engineering-economics/16-depreciation-2|16 — Depreciation 2]].

</details>

## Question 8
<!-- q: exact id="2f626079" marks="3" answer="1440000" accept="1,440,000|₦1,440,000" -->
An asset costs ₦6,000,000 with a 5-year life and no salvage value, depreciated by double declining balance. What is the charge in year 2, in naira? (3 marks)

<details><summary>Solution</summary>

$k = 2/5 = 0.4$. Year 1: $0.4 \times 6{,}000{,}000 = ₦2{,}400{,}000$, BV ₦3,600,000. Year 2: $0.4 \times 3{,}600{,}000 = \mathbf{₦1{,}440{,}000}$ — the rate hits the *opening book value*, not the first cost again.

**Revise:** [[engineering-economics/16-depreciation-2|16 — Depreciation 2]].

</details>

## Question 9
<!-- q: sketch id="8a9fd25f" marks="4" -->
Sketch, on the same axes, the book value over 5 years of an asset costing ₦10,000,000 with salvage ₦2,000,000, under (a) straight line and (b) double declining balance. Mark the salvage floor. (4 marks)

<details><summary>Solution</summary>

![Book value sketch answer for a 10,000,000 naira asset with salvage 2,000,000 naira over 5 years: straight line falls in equal 1,600,000 steps to salvage at year 5, while double declining balance falls 10, 6, 3.6, 2.16 million then stops at the 2,000,000 salvage floor from year 4](images/ee-cp2-bv.svg)

What to check in your drawing:

- Straight line: equal steps of ₦1,600,000 a year ($D = (10-2)/5$ million), reaching ₦2,000,000 exactly at year 5.
- Double declining ($k=0.4$): book values 10, 6, 3.6, 2.16 million, then flattening *on* the ₦2,000,000 floor from year 4 — the formula charge there would breach salvage, so only ₦160,000 is charged and year 5 charges 0.
- Both curves start at ₦10,000,000 and end at ₦2,000,000; neither goes below the floor.

**Revise:** [[engineering-economics/16-depreciation-2|16 — Depreciation 2]], [[engineering-economics/17-depreciation-3|17 — Depreciation 3]].

</details>

## Question 10
<!-- q: exact id="a719dbfc" marks="3" answer="685714.29" sigfigs="4" tolerance="10" -->
A machine costs ₦4,200,000, has salvage ₦600,000 and a 6-year life, depreciated by sum-of-the-years digits. What is the charge in year 3, in naira? (3 marks)

<details><summary>Solution</summary>

Depreciable amount $= 3{,}600{,}000$; SYD $= 6 \times 7/2 = 21$. Year 3 has $RF = 4$: $D_3 = \frac{4}{21} \times 3{,}600{,}000 = \mathbf{₦685{,}714.29}$.

**Revise:** [[engineering-economics/17-depreciation-3|17 — Depreciation 3]].

</details>

## Question 11
<!-- q: exact id="228aec20" marks="2" answer="40" accept="₦40" -->
A machine costs ₦12,000,000, has salvage ₦2,000,000 and is expected to produce 250,000 units in its life, depreciated by units of production. What is the depreciation per unit, in naira? (2 marks)

<details><summary>Solution</summary>

Per unit $= \frac{12{,}000{,}000 - 2{,}000{,}000}{250{,}000} = \mathbf{₦40}$ per unit.

**Revise:** [[engineering-economics/17-depreciation-3|17 — Depreciation 3]].

</details>

## Question 12
<!-- q: exact id="c81b99f1" marks="2" answer="600000" accept="600,000|₦600,000" -->
A firm charges ₦2,400,000 of depreciation a year and the tax rate is 25%. What is the yearly tax saving from depreciation, in naira? (2 marks)

<details><summary>Solution</summary>

Tax saving $= D \times t = 2{,}400{,}000 \times 0.25 = \mathbf{₦600{,}000}$ a year.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

## Question 13
<!-- q: exact id="fdfcb252" marks="3" answer="530" -->
A project has sales of 1,500, expenses of 900 and depreciation of 250 in a year. The tax rate is 20%. What is its after-tax cash flow for the year, in the same units? (3 marks)

<details><summary>Solution</summary>

$GP = 1{,}500 - 900 = 600$. $CF = GP(1-t) + D\,t = 600 \times 0.8 + 250 \times 0.2 = 480 + 50 = \mathbf{530}$.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

## Question 14
<!-- q: exact id="674552da" marks="3" answer="57200000" accept="57,200,000|₦57.2M|57.2M" -->
A similar completed 5 km road cost ₦22 million. Using analogy estimation, what would a similar 13 km road cost, in naira? (3 marks)

<details><summary>Solution</summary>

Adjustment factor $= 13/5$: estimate $= 22{,}000{,}000 \times 13/5 = \mathbf{₦57{,}200{,}000}$.

**Revise:** [[engineering-economics/19-cost-estimation-1|19 — Cost Estimation 1]].

</details>

## Question 15
<!-- q: exact id="dbde058b" marks="3" answer="366025" sigfigs="4" tolerance="30" -->
A project has present worth ₦250,000 over a 4-year life. At 10%, $(F/P, 10\%, 4) = 1.4641$. What is its future worth at the end of year 4, in naira? (3 marks)

<details><summary>Solution</summary>

$FW = PW \times (F/P) = 250{,}000 \times 1.4641 = \mathbf{₦366{,}025}$ — the same decision as PW, seen from year 4.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

## Question 16
<!-- q: mcq id="ce53cdc4" marks="3" -->
A firm's five-year-old printers still work, but new printers are twice as fast and use half the power, so the old ones are no longer economical. What cause of depreciation is this? (3 marks)

- [ ] Physical deterioration
- [ ] Depletion
- [x] Technological obsolescence
- [ ] Accident

<details><summary>Solution</summary>

Technological obsolescence: new technology makes the old asset uneconomical even though it still works — functional loss, not physical wear.

**Revise:** [[engineering-economics/15-depreciation-1|15 — Depreciation 1]].

</details>

## Question 17
<!-- q: mcq id="e5f3f9ad" marks="2" -->
A project's revenues and expenses are forecast in nominal naira, rising with inflation. Which of these should NOT be inflated in the cash-flow forecast?

- [ ] Revenues
- [ ] Operating expenses
- [x] Depreciation
- [ ] Maintenance cost

<details><summary>Solution</summary>

Depreciation: it is based on historical cost, so it stays fixed in nominal naira while prices rise — inflating it would understate future tax.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

## Question 18
<!-- q: exact id="759d1bac" marks="2" answer="205144.65" sigfigs="4" tolerance="20" -->
₦150,000 is invested at 11% compounded annually for 3 years. What does it grow to, in naira? (2 marks)

<details><summary>Solution</summary>

$F = 150{,}000 \times 1.11^3 = 150{,}000 \times 1.367631 = \mathbf{₦205{,}144.65}$.

**Revise:** [[engineering-economics/05-time-value-of-money-2|05 — Time Value of Money 2]].

</details>

## Question 19
<!-- q: exact id="f9894fdc" marks="2" answer="0.0938" sigfigs="3" accept="9.38%|9.4%" -->
A nominal rate of 9% a year is compounded monthly. What is the effective annual rate, as a decimal? (2 marks)

<details><summary>Solution</summary>

$i_{\text{eff}} = (1 + 0.09/12)^{12} - 1 = 1.0075^{12} - 1 = \mathbf{0.0938}$, about 9.38%.

**Revise:** [[engineering-economics/08-nominal-and-effective-interest|08 — Nominal and Effective Interest]].

</details>

## Question 20
<!-- q: exact id="451f7fe8" marks="2" answer="0.1556" sigfigs="3" accept="15.56%|15.6%" -->
A firm wants a real return of 7% and inflation is expected to be 8%. What nominal rate should it use, as a decimal? (2 marks)

<details><summary>Solution</summary>

$1 + i_{\text{nominal}} = 1.07 \times 1.08 = 1.1556$, so $i_{\text{nominal}} = \mathbf{0.1556}$, or 15.56% — real plus inflation plus their cross term.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

## Question 21
<!-- q: open id="c6e96930" marks="3" -->
State the four things the MARR depends on, and give the exam one-sentence definition of the MARR. (3 marks)

<details><summary>Solution</summary>

**Depends on (2 marks):** cost of capital; expected inflation; project risk (higher risk, higher MARR); opportunity cost (return from the next best alternative).

**Definition (1 mark):** the MARR is the minimum rate of return an organisation will accept on an investment, set from those four, and every project is judged against it.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

## Question 22
<!-- q: mcq id="9213203e" marks="2" -->
Projects A and B are mutually exclusive and both acceptable. The extra investment in B over A earns an incremental IRR of 18%, and the MARR is 10%. Which project should be chosen? (2 marks)

- [ ] A, because the smaller project always has the higher IRR
- [x] B, because the extra investment earns 18% against a 10% MARR
- [ ] Neither, because incremental IRR cannot be used for ranking

<details><summary>Solution</summary>

B. Incremental IRR checks the *extra* money against the MARR: 18% > 10%, so the bigger project adds value — the same size-blindness cure as [[engineering-economics/13-comparing-alternatives-3|lesson 13]]'s worked example 4.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

## About this checkpoint

Questions are new, written from [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]]–[[engineering-economics/19-cost-estimation-1|lesson 19]] with fresh numbers, leaning on Parts 3–5 ([[engineering-economics/11-comparing-alternatives-1|lesson 11]]–[[engineering-economics/19-cost-estimation-1|lesson 19]] each carry at least one question). Every number is asserted in `check_sweep_numbers_30_38()` in `scripts/diagrams/engineering_economics_sweep.py`; the sketch answer picture (`ee-cp2-bv.svg`) is drawn by the same script.
