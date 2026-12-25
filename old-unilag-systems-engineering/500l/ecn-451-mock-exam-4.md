---
id: 6e432478-7fac-4aa3-96b6-5d299b555b78
kind: exam
minutes: 120
choose: 3
---

# ECN 451 Mock Exam 4

A full 2-hour paper in the 2025/2026 GEG 501 format (Question 1 compulsory, then any two others), with fresh numbers throughout and a wider spread across the subject than Mocks 1 and 3. Sit it closed-book, on paper, in one go.

**Instructions:** answer **Question 1 and any two other questions**. Question 1 carries 25 marks and the others 20 each, so the paper is out of 65 marks. Time allowed: **2 hours**. The app counts your best three questions, so answer Question 1: it is worth the most. For the longer parts, write on paper, then mark yourself against the worked answers after you submit.

## Question 1

### (a) Short notes on any two (2.5 marks each)
<!-- q: open id="edc184a2" marks="5" -->
Write short notes on any **two** of: (i) the MARR and what it depends on; (ii) why IRR and PW can rank mutually exclusive projects differently; (iii) the learning curve and its managerial implications. (5 marks)

<details><summary>Solution</summary>

**Any two complete notes score 5 (2.5 each). Model points:**

(i) **MARR (2.5).** Minimum attractive rate of return (hurdle/cut-off/required rate): the lowest return an organisation accepts. Depends on cost of capital, expected inflation, project risk and opportunity cost. Set differently by organisation and project certainty (governments lower than competitive firms). Judging rule: PW at MARR > 0, or IRR ≥ MARR.

(ii) **IRR vs PW rankings (2.5).** IRR is scale-blind (a percentage): 30% on ₦1,000 adds less wealth than 25% on ₦2,000, so PW can rank the bigger project first while IRR ranks the smaller. Timing assumptions also differ (IRR reinvests at IRR, PW at MARR). Cure: incremental IRR on the difference cash flow, checked against the MARR — it agrees with PW.

(iii) **Learning curve (2.5).** Unit cost falls as cumulative output grows, $Y = aX^{b}$, $b<0$; e.g. 80% curve: each doubling cuts unit cost to 80%. Managers: budget later units with the curve, not unit 1's cost; experienced firms bid lower profitably; labour needs fall as production continues; cumulative volume is a competitive barrier. Limits: flattens, assumes stable product/crew/process, rate is an estimate.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]], [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]], [[engineering-economics/21-cost-estimation-3|21 — Cost Estimation 3]].

</details>

### (b) Present worth
<!-- q: open id="472bf40f" marks="5" -->
A firm considers a line costing ₦60 million, returning ₦15 million a year for 5 years with salvage ₦8 million. MARR 10%. Determine the present worth. (5 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $PW = -C_0 + A(P/A,i,n) + S(P/F,i,n)$.

**Factors (2 marks).** $(P/A,10\%,5) = 3.790787$; $(P/F,10\%,5) = 0.620921$.

**Values (2 marks).** $PW = -60 + 15(3.790787) + 8(0.620921) = -60 + 56.862 + 4.967 = \mathbf{+₦1.83}$m (1.829 before rounding).

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

### (c) Annual worth
<!-- q: open id="d2147db8" marks="5" -->
Compute the equivalent annual worth of the line in part (b) at 10%. (5 marks)

<details><summary>Solution</summary>

**Formula (2 marks).** $AW = PW \times (A/P,i,n)$.

**Factor (1 mark).** $(A/P,10\%,5) = 0.263797$.

**Values (2 marks).** $AW = 1.829172 \times 0.263797 = \mathbf{₦0.48}$m a year (0.4825 before rounding) — positive, agreeing with PW.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

### (d) Internal rate of return
<!-- q: open id="c5347436" marks="5" -->
Determine the IRR of the line in part (b) by trial and interpolation. (5 marks)

<details><summary>Solution</summary>

**Bracketing trials (3 marks).** At 10%: PW $= +₦1.83$m (part (b)). At 12%: $(P/A,12\%,5) = 3.604776$, $(P/F,12\%,5) = 0.567427$, PW $= -60 + 15(3.604776) + 8(0.567427) = -60 + 54.072 + 4.539 = -₦1.39$m. Sign change, so IRR lies between 10% and 12%.

**Interpolation (2 marks).** $IRR \approx 10 + 2 \times \frac{1.83}{1.83+1.39} = 10 + 1.14 = \mathbf{11.14\%}$ (exact IRR ≈ 11.12%).

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

### (e) Advice
<!-- q: open id="2e89b07c" marks="2" -->
Advise whether the line should be accepted. (2 marks)

<details><summary>Solution</summary>

**Accept, marginally (2 marks).** PW positive (+₦1.83m on ₦60m outlay, 3%), AW positive, IRR 11.1% above the 10% MARR — every criterion passes, but the cushion is thin: sensitivity-test the ₦15m inflow before committing (a fall of more than about 3% flips PW negative).

**Revise:** [[engineering-economics/14-comparing-alternatives-4|14 — Comparing Alternatives 4]].

</details>

### (f) Ranking conflicts
<!-- q: open id="bc89815b" marks="3" -->
Explain briefly why IRR and PW can conflict for mutually exclusive projects, and how to resolve the conflict. (3 marks)

<details><summary>Solution</summary>

**Size (1 mark).** IRR is a percentage and ignores scale: high % on a small outlay can add less wealth than a lower % on a large one, which PW (naira at the MARR) sees correctly.

**Timing/reinvestment (1 mark).** IRR assumes inflows reinvested at the IRR; PW assumes reinvestment at the MARR. Differing timing profiles can therefore rank differently.

**Resolution (1 mark).** Incremental IRR on the difference cash flow against the MARR — agrees with PW whenever the increment's sign pattern is conventional.

**Revise:** [[engineering-economics/13-comparing-alternatives-3|13 — Comparing Alternatives 3]].

</details>

## Question 2

Machine A costs ₦3,000,000, earns ₦900,000 a year for 5 years, salvage ₦200,000. Pumps for the same job (MARR 10% throughout): X costs ₦24,000, lasts 4 years, runs ₦3,000 a year; Y costs ₦30,000, lasts 8 years, runs ₦2,400 a year; $(A/P,10\%,4) = 0.3155$, $(A/P,10\%,8) = 0.1874$. A real amount of ₦600,000 is due in 3 years; real rate 8%, inflation 6%.

### (a)(i) Present worth of Machine A
<!-- q: exact id="ff891ddb" marks="4" answer="357784" sigfigs="4" tolerance="20" accept="357,784" -->
At a 12% MARR, $(P/A,12\%,5) = 3.604776$ and $(P/F,12\%,5) = 0.567427$, what is Machine A's present worth, in naira? (4 marks)

<details><summary>Solution</summary>

$PW = -3{,}000{,}000 + 900{,}000(3.604776) + 200{,}000(0.567427) = -3{,}000{,}000 + 3{,}244{,}298 + 113{,}485 = \mathbf{₦357{,}784}$.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

### (a)(ii) Annual worth of Machine A
<!-- q: exact id="e873eed6" marks="4" answer="99253" sigfigs="4" tolerance="20" accept="99,253" -->
What is Machine A's annual worth at 12%, with $(A/P,12\%,5) = 0.277410$? (4 marks)

<details><summary>Solution</summary>

$AW = 357{,}784 \times 0.277410 = \mathbf{₦99{,}253}$ a year (99,252.75 unrounded).

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

### (b) Cheaper pump per year
<!-- q: exact id="44da68bc" marks="4" answer="8022" accept="8,022" -->
What is pump Y's equivalent annual cost, in naira? (4 marks)

<details><summary>Solution</summary>

$EAC(Y) = 30{,}000(0.1874) + 2{,}400 = 5{,}622 + 2{,}400 = \mathbf{₦8{,}022}$ a year — below X's $24{,}000(0.3155) + 3{,}000 = ₦10{,}572$, so Y is cheaper per year despite different lives.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

### (c) Discounting a nominal amount
<!-- q: exact id="4d831657" marks="3" answer="399910" sigfigs="4" tolerance="20" accept="399,910" -->
A contract will pay a nominal ₦600,000 in 3 years. The real rate is 8% and inflation is 6%. Discount it at the combined (nominal) rate. What is its present worth, in naira? (3 marks)

<details><summary>Solution</summary>

Combined $d = 0.08 + 0.06 + 0.08 \times 0.06 = 0.1448$. $P = 600{,}000/1.1448^3 = \mathbf{₦399{,}910}$ (399,910.11 unrounded).

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

### (d) Different lives, honestly
<!-- q: open id="e673160f" marks="3" -->
Explain why present worth over each pump's own life is unfair here, and what annual worth assumes instead. (3 marks)

<details><summary>Solution</summary>

**Unfair PW (1 mark).** X's 4-year PW and Y's 8-year PW cover different spans of service, so the totals are not comparable (ground rule 2, [[engineering-economics/11-comparing-alternatives-1|lesson 11]]).

**AW assumption (2 marks).** EAC compares cost *per year*, assuming X is replaced by an identical pump at year 4 (repeatability) — the standard assumption, stated openly in part (b)'s method. If no replacement will ever be bought, the comparison itself must change.

**Revise:** [[engineering-economics/12-comparing-alternatives-2|12 — Comparing Alternatives 2]].

</details>

### (e) Pairing real and nominal
<!-- q: open id="2b1c77af" marks="2" -->
State the rule for pairing cash flows with discount rates under inflation. (2 marks)

<details><summary>Solution</summary>

**Real flows at real rates, nominal flows at nominal rates (2 marks)** — Fisher-linked. Mixing them deducts inflation twice (real flows at nominal) or counts it as gain (nominal at real); depreciation, fixed nominally, must enter a nominal analysis uninflated.

**Revise:** [[engineering-economics/09-inflation-1|09 — Inflation 1]].

</details>

## Question 3

A firm can choose Low, Medium or High market-entry strategies. Returns (%) by state:

| Strategy | Boom | Normal | Slump |
| --- | --- | --- | --- |
| Low | 10 | 12 | 8 |
| Medium | 25 | 15 | −5 |
| High | 45 | 10 | −25 |

### (a) Expected value under known probabilities
<!-- q: exact id="c2249af9" marks="5" answer="10" accept="10%" -->
With probabilities Boom 0.25, Normal 0.50, Slump 0.25, what is the High strategy's expected return, in percent? (5 marks)

<details><summary>Solution</summary>

$E = 0.25(45) + 0.50(10) + 0.25(-25) = 11.25 + 5 - 6.25 = \mathbf{10\%}$.

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|23 — Risk and Uncertainty 2]].

</details>

### (b) Wald choice
<!-- q: mcq id="d63ea53d" marks="3" -->
Which strategy does the Wald (maximin) rule choose on this table?

- [ ] High, because its best payoff is 45
- [ ] Medium, because its average is highest
- [x] Low, because its worst payoff (8) is the best worst case

<details><summary>Solution</summary>

Low. Worst payoffs: Low 8, Medium −5, High −25; the best of the worsts is 8 (Low) — Wald guards the downside above all.

**Revise:** [[engineering-economics/24-risk-and-uncertainty-3|24 — Risk and Uncertainty 3]].

</details>

### (c) Savage maximum regret
<!-- q: exact id="ab9219a9" marks="3" answer="20" -->
What is the Medium strategy's maximum regret under the Savage rule, in percent? (3 marks)

<details><summary>Solution</summary>

Column bests: Boom 45, Normal 15, Slump 8. Medium regrets: $45-25=20$, $15-15=0$, $8-(-5)=13$; maximum $= \mathbf{20\%}$. (For reference: Low's maximum regret is 35 — regrets 35, 3, 0 — and High's is 33 — regrets 0, 5, 33 — so Savage picks Medium, the smallest maximum regret.)

**Revise:** [[engineering-economics/24-risk-and-uncertainty-3|24 — Risk and Uncertainty 3]].

</details>

### (d) Hurwicz score
<!-- q: exact id="b1cb2eae" marks="3" answer="17" -->
With optimism index $\alpha = 0.6$, what is the High strategy's Hurwicz score, in percent? (3 marks)

<details><summary>Solution</summary>

$0.6 \times 45 + 0.4 \times (-25) = 27 - 10 = \mathbf{17\%}$ — the optimistic Hurwicz choice (Medium scores 13, Low 9.2).

**Revise:** [[engineering-economics/24-risk-and-uncertainty-3|24 — Risk and Uncertainty 3]].

</details>

### (e) Equilibrium sketch
<!-- q: sketch id="ee47f437" marks="6" -->
On one axes, sketch demand $Q_d = 120 - 3P$ and supply $Q_s = 30 + 2P$, and mark the equilibrium price and quantity. (6 marks)

<details><summary>Solution</summary>

![Equilibrium sketch answer for demand Qd equals 120 minus 3P and supply Qs equals 30 plus 2P: the curves cross at price 18 and quantity 66](../../engineering-economics/images/ee-mock3-equilibrium.svg)

What to check in your drawing:

- Demand sloping down ($Q_d = 120 - 3P$, intercepts 120 units / ₦40), supply sloping up ($Q_s = 30 + 2P$).
- Crossing point labelled **P = 18, Q = 66** (check both: $120-54=66$ and $30+36=66$).
- Axes labelled (quantity horizontal, price vertical) with the intersection dot on both lines.

**Revise:** [[engineering-economics/33-supply-and-market-equilibrium|33 — Supply and Market Equilibrium]].

</details>

## Question 4

### (a) Price elasticity from two points
<!-- q: exact id="38b07aab" marks="4" answer="2" sigfigs="2" -->
Price rises 25% and quantity demanded falls 50%. What is the price elasticity of demand (absolute value)? (4 marks)

<details><summary>Solution</summary>

$e_p = \frac{50\%}{25\%} = \mathbf{2.0}$ — relatively elastic.

**Revise:** [[engineering-economics/30-demand-2|30 — Demand 2]].

</details>

### (b) Switching benefit
<!-- q: exact id="69d10118" marks="4" answer="14.51" sigfigs="3" tolerance="0.05" -->
A project costs ₦55 million and returns an equal benefit for 5 years at 10% MARR, $(P/A,10\%,5) = 3.790787$. What is the break-even annual benefit, in millions of naira? (4 marks)

<details><summary>Solution</summary>

Set PW $= 0$: $A = 55/3.790787 = \mathbf{₦14.51}$m a year (14.509 before rounding).

**Revise:** [[engineering-economics/25-sensitivity-analysis|25 — Sensitivity Analysis]].

</details>

### (c) Reading a spider diagram
<!-- q: mcq id="38114300" marks="4" -->
On a spider diagram, the "selling price" line is steepest and crosses zero at −8%, while "interest rate" is nearly flat. What is the correct reading?

- [ ] Selling price is the most likely variable to change
- [x] The decision is most sensitive to selling price, and an 8% fall alone would flip it
- [ ] Interest rate should be ignored in the study
- [ ] The project must be rejected

<details><summary>Solution</summary>

Steepest line = most sensitive variable, and its zero crossing is its switching value: selling price can fall only 8% before PW hits zero. Likelihood is a separate question sensitivity analysis never answers.

**Revise:** [[engineering-economics/25-sensitivity-analysis|25 — Sensitivity Analysis]].

</details>

### (d) Income elasticity
<!-- q: exact id="3556c6e0" marks="4" answer="0.5" sigfigs="2" accept="+0.5" -->
Household income rises 40% and bread bought rises 20%. What is the income elasticity of demand for bread? (4 marks)

<details><summary>Solution</summary>

$e_i = \frac{+20\%}{+40\%} = \mathbf{+0.5}$ — positive, so bread is a normal (necessity-leaning) good here.

**Revise:** [[engineering-economics/30-demand-2|30 — Demand 2]].

</details>

### (e) Worst-case present worth
<!-- q: exact id="4fb90a57" marks="4" answer="0.65" sigfigs="2" tolerance="0.05" accept="0.65m|₦0.65m" -->
A project costs ₦55 million (part (b)) with expected benefit ₦18 million a year for 5 years. In a worst case, benefit falls 10%, cost rises 5%, and MARR rises to 12% with $(P/A,12\%,5) = 3.604776$. What is the worst-case PW, in millions of naira? (4 marks)

<details><summary>Solution</summary>

Worst-case benefit $= 18 \times 0.9 = 16.2$; cost $= 55 \times 1.05 = 57.75$. $PW = -57.75 + 16.2 \times 3.604776 = -57.75 + 58.40 = \mathbf{+₦0.65}$m — still (barely) acceptable even compounded.

**Revise:** [[engineering-economics/25-sensitivity-analysis|25 — Sensitivity Analysis]].

</details>

## About this mock exam

Fresh paper in the 2025/2026 GEG 501 format (Question 1 compulsory at 25 marks, any two others at 20 each, 2 hours), written for this course with a wider spread — risk decisions, equilibrium and elasticity join the comparing-alternatives core. Every number is asserted in `check_sweep_numbers_30_38()` in `scripts/diagrams/engineering_economics_sweep.py`; the sketch answer picture (`ee-mock3-equilibrium.svg`) is drawn by the same script. Question 3(c)'s solution spells out all three maximum regrets (Low 35, Medium 20, High 33) so the Savage winner, Medium, is checkable at a glance.
