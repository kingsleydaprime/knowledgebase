---
id: 7c35a4b1-327c-452c-8d3a-19a94ea09f75
kind: exam
minutes: 120
choose: 3
---

# ECN 451 Mock Exam 1: The 2025/2026 GEG 501 Paper

This is the real 2025/2026 first-semester ECO 471 / GEG 501 (Engineering Economics) exam, set out as a timed paper with worked answers. Sit it like the real thing: closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any two other questions**. Question 1 carries 25 marks and the others 20 each, so the paper is out of 65 marks. Time allowed: **2 hours**. The app counts your best three questions, so answer Question 1: it is worth the most. For the longer parts, write on paper, then mark yourself against the worked answers after you submit.

## Question 1

### (a) Short notes on any two (2.5 marks each)
<!-- q: open id="b716afae" marks="5" -->
Write short notes on any **two** of: (i) Minimum Attractive Rate of Return (MARR); (ii) risk and uncertainty in engineering economic analysis; (iii) sensitivity analysis in engineering economic evaluation; (iv) learning curve theory and its managerial implications. (5 marks)

<details><summary>Solution</summary>

**Any two complete notes score 5 (2.5 each). Model points:**

(i) **MARR (2.5).** The minimum rate of return an organisation will accept on an investment — also called hurdle/cut-off/required rate. It depends on cost of capital, expected inflation, project risk and opportunity cost. Organisations set different MARRs (governments lower than competitive firms; certain cost-reduction projects lower than risky research). Projects are judged against it: PW at MARR positive, or IRR at least MARR.

(ii) **Risk and uncertainty (2.5).** Under risk, outcomes are unknown but probabilities are known or estimable from data (failure records, market data) — expected value and standard deviation apply. Under uncertainty probabilities are also unknown (new technology, sudden policy); assign subjective probabilities (partial ignorance → treat as risk) or use Laplace/Wald/maximax/Savage/Hurwicz (complete ignorance). Five risk categories: market, technical, financial, regulatory/political, environmental — each raises cost, delays work, or reverses verdicts.

(iii) **Sensitivity analysis (2.5).** Test whether the decision changes if one estimate differs: base case PW, vary one variable at a time (±10%, ±20%), recompute, find the switching value where PW = 0, read steepness on a spider diagram. Simple, needs no probabilities, shows which estimates matter; limits: one-at-a-time, no likelihoods, arbitrary ranges. Scenario analysis varies several together.

(iv) **Learning curve (2.5).** Unit cost falls as cumulative output grows, $Y = aX^{b}$, $b<0$; on an 80% curve each doubling cuts unit cost to 80%. Managers: estimate later units with the curve, not unit 1's cost; experienced firms bid lower and still profit; labour per unit falls as production continues; market share becomes a barrier. Limits: flattens, assumes stable product/crew/process, rate is an estimate.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]], [[engineering-economics/22-risk-and-uncertainty-1|22 — Risk and Uncertainty 1]], [[engineering-economics/25-sensitivity-analysis|25 — Sensitivity Analysis]], [[engineering-economics/21-cost-estimation-3|21 — Cost Estimation 3]].

</details>

### (b) Present worth of the automated line
<!-- q: open id="d934b138" marks="5" -->
A manufacturing firm is considering an automated production line costing ₦85 million, generating annual net cash inflows of ₦18 million for 8 years, salvage ₦10 million at the end of year 8. The firm's MARR is 14%. Determine the present worth. (5 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $PW = -C_0 + A(P/A,i,n) + S(P/F,i,n)$.

**Factors (2 marks).** $(P/A,14\%,8) = 4.638864$; $(P/F,14\%,8) = 0.350559$.

**Values (2 marks).** $PW = -85 + 18(4.638864) + 10(0.350559) = -85 + 83.500 + 3.506 = \mathbf{+₦2.01}$ million (2.005 before rounding).

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]], [[engineering-economics/06-interest-factors-1|06 — Interest Factors 1]].

</details>

### (c) Equivalent annual worth
<!-- q: open id="eb678a4f" marks="5" -->
For the line in part (b), compute the equivalent annual worth at the 14% MARR. (5 marks)

<details><summary>Solution</summary>

**Formula (2 marks).** $AW = PW \times (A/P,i,n)$.

**Factor (1 mark).** $(A/P,14\%,8) = 0.215571$.

**Values (2 marks).** $AW = 2.005140 \times 0.215571 = \mathbf{₦0.43}$ million a year (0.4322 before rounding) — positive, matching PW's verdict spread over 8 years.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

### (d) Internal rate of return
<!-- q: open id="f2054205" marks="5" -->
For the line in part (b), determine the internal rate of return by trial and interpolation. (5 marks)

<details><summary>Solution</summary>

**Bracketing trials (3 marks).** At 14%: PW $= +₦2.01$m (part (b)). At 20%: $(P/A,20\%,8) = 3.837160$, $(P/F,20\%,8) = 0.232568$, PW $= -85 + 18(3.837160) + 10(0.232568) = -85 + 69.069 + 2.326 = -₦13.61$m. PW changes sign, so IRR lies between 14% and 20%.

**Interpolation (2 marks).** $IRR \approx 14 + (20-14)\times\frac{2.01}{2.01+13.61} = 14 + 0.77 = \mathbf{14.77\%}$ (about 14.8%; exact IRR ≈ 14.67%). Above the 14% MARR, but only just.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

### (e) Advice
<!-- q: open id="255ca793" marks="2" -->
Based on parts (b)–(d), advise whether the investment should be accepted. (2 marks)

<details><summary>Solution</summary>

**Accept (barely) (2 marks).** PW is positive (+₦2.01m), AW positive, and IRR ≈14.8% exceeds the 14% MARR — but every margin is thin (PW is 2.4% of the ₦85m outlay), so the accept verdict flips if inflows disappoint by even a few percent. Sensitivity-test the ₦18m inflow before committing.

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

### (f) IRR against PW rankings
<!-- q: open id="9a439410" marks="3" -->
Briefly explain why IRR and PW may sometimes give conflicting rankings for mutually exclusive projects. (3 marks)

<details><summary>Solution</summary>

**Size blindness (1 mark).** IRR is a percentage: 30% on ₦1,000 adds less wealth than 25% on ₦2,000. PW measures naira added at the MARR, so the bigger project can win on PW while losing on IRR ([[engineering-economics/13-comparing-alternatives-3|lesson 13]]'s ₦182 vs ₦273 example).

**Reinvestment assumption (1 mark).** IRR implicitly reinvests inflows at the IRR itself; PW reinvests at the MARR. Different timing profiles then rank differently.

**Fix (1 mark).** Use incremental IRR: check the extra investment's IRR against the MARR — it agrees with PW.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

## Question 2

A company purchases industrial equipment for ₦120 million, 6-year life, zero salvage. Corporate tax rate 30%, inflation 9% a year, real MARR 10%.

### (a)(i) Straight-line depreciation
<!-- q: exact id="edd23fab" marks="4" answer="20000000" accept="20,000,000|₦20M|20M" -->
Find the annual depreciation using straight line. (4 marks)

<details><summary>Solution</summary>

$D = \frac{120 - 0}{6} = \mathbf{₦20}$m a year (20,000,000).

**Revise:** [[engineering-economics/16-depreciation-2|16 — Depreciation 2]].

</details>

### (a)(ii) Double declining balance, year 1
<!-- q: exact id="03b44543" marks="4" answer="40000000" accept="40,000,000|₦40M|40M" -->
Find the year-1 depreciation using double declining balance. (4 marks)

<details><summary>Solution</summary>

$k = 2/6 = 1/3$; year 1 $= \frac{1}{3} \times 120 = \mathbf{₦40}$m (40,000,000) — twice the straight-line charge, applied to opening book value.

**Revise:** [[engineering-economics/16-depreciation-2|16 — Depreciation 2]].

</details>

### (b) Tax savings under both methods
<!-- q: gap id="ead00784" marks="4" answers="6000000;12000000" -->
Find the year-1 tax saving from depreciation under straight line and under double declining balance, in naira. Straight line: ___. Double declining: ___. (4 marks)

<details><summary>Solution</summary>

Tax saving $= D \times t$: straight line $20\text{m} \times 0.30 = \mathbf{₦6{,}000{,}000}$; DDB year 1 $40\text{m} \times 0.30 = \mathbf{₦12{,}000{,}000}$. Both methods save the same ₦36m total over the life; DDB merely saves it sooner.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

### (c) Nominal MARR from the Fisher equation
<!-- q: exact id="71966599" marks="3" answer="0.199" sigfigs="3" accept="19.9%|19.9" -->
Convert the real MARR to a nominal MARR using the Fisher equation, as a decimal. (3 marks)

<details><summary>Solution</summary>

$1 + i_{\text{nominal}} = (1.10)(1.09) = 1.199$, so $i_{\text{nominal}} = \mathbf{0.199}$, or 19.9%.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

### (d) How the method affects timing, NPV and tax
<!-- q: open id="01bec3a1" marks="3" -->
Explain how the depreciation method affects (i) cash-flow timing, (ii) net present value, (iii) tax liability. (3 marks)

<details><summary>Solution</summary>

**(i) Timing (1 mark).** Accelerated methods deduct more early: tax lower and cash flow higher in early years, lower later — tax is deferred, an interest-free loan from the government.

**(ii) NPV (1 mark).** Total tax saved is identical (constant rate), but earlier savings discount less, so accelerated methods raise NPV.

**(iii) Tax liability (1 mark).** Total tax over the life is unchanged at a constant rate; only its timing shifts.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

### (e) Real against nominal consistency
<!-- q: open id="cf991d6d" marks="2" -->
Under inflationary conditions, discuss why real-versus-nominal cash-flow consistency is critical in project evaluation. (2 marks)

<details><summary>Solution</summary>

**Nominal flows with a nominal rate, real flows with a real rate (1 mark).** Mixing them double-counts or drops inflation: nominal flows at a real rate overstate NPV (inflation counted as gain); real flows at a nominal rate understate it (inflation deducted twice). Fisher's equation links the rates that must stay paired.

**Depreciation warning (1 mark).** Depreciation stays fixed on historical cost while revenues inflate, so its real tax saving shrinks — it must be entered nominally in a nominal analysis.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]], [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

## Question 3

### (a) Five CVP assumptions
<!-- q: open id="14e5489a" marks="5" -->
Identify and discuss briefly five assumptions underlying cost-volume-profit analysis. (5 marks)

<details><summary>Solution</summary>

1. Selling price constant per unit, whatever the volume.
2. Costs linear: separable into fixed (constant total) and variable (constant per unit) over the relevant range.
3. Fixed costs constant in total and variable cost per unit constant in that range (the fifth assumption many marking schemes expect separately).
4. Sales mix constant in a multi-product firm.
5. Production equals sales: inventories do not change. (1 mark each, with brief discussion.)

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

### (b) XYZ's break-even, in five steps
<!-- q: exact id="7b442fe1" marks="3" answer="30.8" sigfigs="3" -->
XYZ produces M (price ₦7, variable cost ₦2.94) and A (price ₦15, variable cost ₦4.50), selling 5 M for every 1 A. Fixed costs total ₦36,000. (i) Contribution per mix, in naira? (3 marks)

<details><summary>Solution</summary>

Contributions: M $= 7 - 2.94 = 4.06$; A $= 15 - 4.50 = 10.50$. Per mix $= 5(4.06) + 10.50 = \mathbf{₦30.80}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (b)(ii) Break-even mixes
<!-- q: exact id="3698cce6" marks="3" answer="1169" sigfigs="3" tolerance="2" -->
Using the XYZ figures in part (b), how many mixes are needed to break even? (3 marks)

<details><summary>Solution</summary>

Mixes $= 36{,}000/30.80 = 1{,}168.8 \to \mathbf{1{,}169}$ mixes (round up: 1,168 mixes contribute only ₦35,974).

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (b)(iii) Break-even units
<!-- q: gap id="034c18b0" marks="3" answers="5845;1169" -->
Using the XYZ figures, break-even is ___ units of M and ___ units of A. (3 marks)

<details><summary>Solution</summary>

$1{,}169 \times 5 = \mathbf{5{,}845}$ M and $1{,}169 \times 1 = \mathbf{1{,}169}$ A.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (b)(iv) Break-even revenue
<!-- q: exact id="aa3c9b18" marks="3" answer="58450" accept="58,450" -->
Using the XYZ figures, what is break-even revenue, in naira? (3 marks)

<details><summary>Solution</summary>

$5{,}845 \times 7 + 1{,}169 \times 15 = 40{,}915 + 17{,}535 = \mathbf{₦58{,}450}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (b)(v) Break-even sales by average C/S ratio
<!-- q: exact id="768c83c2" marks="3" answer="58442" sigfigs="4" tolerance="5" accept="58,442" -->
Using the XYZ figures, verify break-even sales with the average C/S ratio method, in naira. (3 marks)

<details><summary>Solution</summary>

Revenue per mix $= 5(7) + 15 = 50$; average C/S $= 30.80/50 = 61.6\%$; BEP sales $= 36{,}000/0.616 \approx \mathbf{₦58{,}442}$ — matching ₦58,450 apart from rounding whole mixes up.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

## Question 4

BA produces W (price ₦8, variable cost ₦3.80) and R (price ₦14, variable cost ₦4.20), selling 5 W for every 6 R. Fixed costs are ₦43,000 per period. Budgeted sales revenue is ₦74,400.

### (i) Margin of safety, amount and percentage
<!-- q: exact id="66258cd0" marks="4" answer="7564" accept="7,564" -->
Calculate the margin of safety in sales revenue, in naira. (4 marks)

<details><summary>Solution</summary>

Contribution per mix $= 5(8-3.80) + 6(14-4.20) = 5(4.20) + 6(9.80) = 79.80$; mixes $= 43{,}000/79.80 = 538.8 \to 539$; break-even revenue $= 539 \times (5 \times 8 + 6 \times 14) = 539 \times 124 = ₦66{,}836$. MOS $= 74{,}400 - 66{,}836 = \mathbf{₦7{,}564}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (ii) Contribution per mix
<!-- q: exact id="772bc957" marks="4" answer="79.8" sigfigs="3" -->
Calculate the contribution per mix, in naira. (4 marks)

<details><summary>Solution</summary>

W contribution $= 8 - 3.80 = 4.20$; R $= 14 - 4.20 = 9.80$. Per mix $= 5(4.20) + 6(9.80) = 21 + 58.80 = \mathbf{₦79.80}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (iii) Break-even mixes
<!-- q: exact id="e4fcba0f" marks="4" answer="539" -->
Calculate the break-even point in terms of mixes. (4 marks)

<details><summary>Solution</summary>

Mixes $= 43{,}000/79.80 = 538.8 \to \mathbf{539}$ mixes (rounded up to whole mixes).

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (iv) Break-even units
<!-- q: gap id="f295bd80" marks="4" answers="2695;3234" -->
Calculate the break-even point in units of W and of R. W: ___, R: ___. (4 marks)

<details><summary>Solution</summary>

$539 \times 5 = \mathbf{2{,}695}$ W; $539 \times 6 = \mathbf{3{,}234}$ R.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

### (v) Margin of safety as a percentage
<!-- q: exact id="528971a6" marks="4" answer="10.17" sigfigs="3" tolerance="0.1" accept="10.2%|10.17%" -->
Calculate the margin of safety as a percentage of budgeted sales revenue. (4 marks)

<details><summary>Solution</summary>

MOS $\% = \frac{7{,}564}{74{,}400} \times 100 = \mathbf{10.17\%}$ (10.2% to 3 s.f.) — sales can fall by barely a tenth before BA loses money.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

## About this mock exam

This is the 2025/2026 ECO 471/GEG 501 paper (ECO 471 / GEG 501, 2 hours, "answer Question 1 and any two other questions") recreated as a marked paper: Question 1 compulsory (25 marks: short notes 5 + numeric 20), Questions 2–4 at 20 marks each, 65 marks attempted. Numbers are the paper's own, re-asserted in `check_sweep_numbers_30_38()` in `scripts/diagrams/engineering_economics_sweep.py`. One honesty note carried from the question bank: the scan does not show Question 4's budgeted-sales figure, so ₦74,400 (the figure from a similar worked example on the same products) is supplied in the question — check it against your copy of the paper. The real paper contains no drawing question; sketch skills are tested in the checkpoints and Mocks 3–4.
