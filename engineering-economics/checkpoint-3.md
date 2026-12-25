---
id: 4c193e3d-a85f-4b85-919e-eaa7d90e4741
kind: checkpoint
minutes: 60
---

# Engineering Economics Checkpoint 3: Risk, Sensitivity, Break-Even and Demand

A 1-hour test on [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]] to [[engineering-economics/29-demand-1|lesson 29]] (Parts 1 to 8), leaning on the newest lessons: risk categories, measuring risk, decision rules, sensitivity, break-even and operating leverage, product mixes, and demand. Take it when you've finished [[engineering-economics/29-demand-1|lesson 29]], before Part 9.

**Instructions:** answer **all 22 questions**. The paper is out of 53 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the sketch, mark yourself against the worked answer after you submit. Every question uses fresh numbers, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="af3670e9" marks="2" -->
A workshop has ten years of breakdown records and estimates a 7% chance its main machine fails in any year. Is this risk or uncertainty? (2 marks)

- [x] Risk, because the probability can be estimated from data
- [ ] Uncertainty, because the failure might not happen
- [ ] Certainty, because the records are complete

<details><summary>Solution</summary>

Risk. The outcome is unknown, but its probability is estimable from historical records — exactly where [[engineering-economics/23-risk-and-uncertainty-2|lesson 23]]'s tools apply.

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|22 — Risk and Uncertainty 1]].

</details>

## Question 2
<!-- q: exact id="c474ef81" marks="3" answer="74" -->
A bet pays −₦40k with probability 0.3, ₦80k with 0.45 and ₦200k with 0.25. What is its expected value, in thousands of naira? (3 marks)

<details><summary>Solution</summary>

$E = 0.3(-40) + 0.45(80) + 0.25(200) = -12 + 36 + 50 = \mathbf{₦74k}$.

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|23 — Risk and Uncertainty 2]].

</details>

## Question 3
<!-- q: exact id="45467f9c" marks="3" answer="88.79" sigfigs="3" tolerance="0.5" -->
A bet pays −₦40k with probability 0.3, ₦80k with 0.45 and ₦200k with 0.25. Its mean is ₦74k. What is its standard deviation, in thousands of naira? (3 marks)

<details><summary>Solution</summary>

$\sigma^2 = 0.3(-114)^2 + 0.45(6)^2 + 0.25(126)^2 = 3898.8 + 16.2 + 3969 = 7884$, so $\sigma = \sqrt{7884} \approx \mathbf{₦88.79k}$.

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|23 — Risk and Uncertainty 2]].

</details>

## Question 4
<!-- q: exact id="f2308a6a" marks="2" answer="0.25" sigfigs="2" -->
A project has expected profit $\mu = ₦200{,}000$ and standard deviation $\sigma = ₦50{,}000$. What is its coefficient of variation? (2 marks)

<details><summary>Solution</summary>

$CV = \sigma/\mu = 50{,}000/200{,}000 = \mathbf{0.25}$.

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|23 — Risk and Uncertainty 2]].

</details>

## Question 5
<!-- q: mcq id="c378c503" marks="2" -->
Two strategies pay, in states Boom and Slump: X pays 30 in Boom and 8 in Slump; Y pays 16 in Boom and 20 in Slump. Which does the Wald (maximin) rule choose? (2 marks)

- [ ] X, because its best payoff is highest
- [x] Y, because its worst payoff (20) is the best worst case
- [ ] X, by Laplace average (19 against 18)

<details><summary>Solution</summary>

Y. Worst payoffs are X: 8, Y: 20 — Wald picks the best of the worsts, 20, which is Y. (Laplace indeed averages X higher, 19 to 18, but Wald explicitly guards the downside.)

**Revise:** [[engineering-economics/24-risk-and-uncertainty-3|24 — Risk and Uncertainty 3]].

</details>

## Question 6
<!-- q: gap id="56dc88fb" marks="3" answers="12;14;X" -->
For the strategies in Question 5 (X: 30 Boom, 8 Slump; Y: 16 Boom, 20 Slump), fill in the gaps for the Savage rule. Maximum regret of X is ___, of Y is ___, so Savage chooses ___. (3 marks)

<details><summary>Solution</summary>

Column bests are 30 (Boom) and 20 (Slump). X regrets: 0, 12 → max **12**. Y regrets: 14, 0 → max **14**. Smallest maximum regret is X's 12, so **X**.

**Revise:** [[engineering-economics/24-risk-and-uncertainty-3|24 — Risk and Uncertainty 3]].

</details>

## Question 7
<!-- q: exact id="4012c90a" marks="2" answer="15" -->
Using the Hurwicz rule with optimism index $\alpha = 0.5$, a strategy's best payoff is 40% and its worst is −10%. What is its Hurwicz score, in percent? (2 marks)

<details><summary>Solution</summary>

$0.5 \times 40 + 0.5 \times (-10) = 20 - 5 = \mathbf{15\%}$.

**Revise:** [[engineering-economics/24-risk-and-uncertainty-3|24 — Risk and Uncertainty 3]].

</details>

## Question 8
<!-- q: exact id="378d8370" marks="3" answer="12.66" sigfigs="3" tolerance="0.05" -->
A project costs ₦48 million and returns an equal benefit each year for 5 years at 10% MARR, $(P/A,10\%,5) = 3.790787$. What is the break-even (switching) annual benefit, in millions of naira? (3 marks)

<details><summary>Solution</summary>

Set PW $= 0$: $A = 48/3.790787 = \mathbf{₦12.66}$m a year.

**Revise:** [[engineering-economics/25-sensitivity-analysis|25 — Sensitivity Analysis]].

</details>

## Question 9
<!-- q: mcq id="95640c59" marks="2" -->
On a spider diagram, the line for "first cost" is steepest. What does this tell you?

- [x] The decision is most sensitive to first cost, so it must be estimated most carefully
- [ ] First cost is the most likely variable to change
- [ ] The project should be rejected
- [ ] PW falls when first cost falls

<details><summary>Solution</summary>

The steepest line is the most sensitive variable: small first-cost errors move PW most. The diagram says nothing about likelihood — that distinction is sensitivity analysis's standing warning.

**Revise:** [[engineering-economics/25-sensitivity-analysis|25 — Sensitivity Analysis]].

</details>

## Question 10
<!-- q: exact id="f6d5f678" marks="2" answer="37" accept="₦37" -->
A product sells for ₦95 with variable cost ₦58 per unit. What is its contribution per unit, in naira? (2 marks)

<details><summary>Solution</summary>

Contribution $= 95 - 58 = \mathbf{₦37}$ per unit.

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

## Question 11
<!-- q: exact id="6ac6cdd0" marks="2" answer="2000" accept="2,000" -->
A product sells for ₦95 with variable cost ₦58 per unit, and fixed costs are ₦74,000. What is its break-even point in units? (2 marks)

<details><summary>Solution</summary>

$BEP = \frac{74{,}000}{37} = \mathbf{2{,}000}$ units.

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

## Question 12
<!-- q: exact id="a2f2c333" marks="2" answer="33.33" sigfigs="3" tolerance="0.1" accept="33.3%|33.33%" -->
A firm budgets sales of ₦285,000 and its break-even sales are ₦190,000. What is its margin of safety as a percentage of budgeted sales? (2 marks)

<details><summary>Solution</summary>

MOS $\% = \frac{285{,}000 - 190{,}000}{285{,}000} \times 100 = \mathbf{33.33\%}$.

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

## Question 13
<!-- q: sketch id="2359b790" marks="4" -->
Draw the break-even chart for a product priced at ₦90, variable cost ₦55 a unit, fixed costs ₦70,000, with budgeted sales of 2,500 units marked. Label the break-even point. (4 marks)

<details><summary>Solution</summary>

![Break-even chart answer for price 90, variable cost 55 and fixed cost 70,000 naira: revenue and total cost cross at 2,000 units, with budgeted sales of 2,500 units beyond break-even giving a margin of safety of 500 units](images/ee-cp3-be-chart.svg)

What to check in your drawing:

- Fixed-cost line flat at ₦70,000; total-cost line rising ₦55 a unit from it; revenue line from the origin at ₦90 a unit.
- Crossing point labelled at **2,000 units** (contribution ₦35; $70{,}000/35 = 2{,}000$).
- Budgeted 2,500 units marked beyond break-even, i.e. a 500-unit margin of safety.

**Revise:** [[engineering-economics/26-break-even-analysis-1|26 — Break-Even Analysis 1]].

</details>

## Question 14
<!-- q: exact id="93cc86d6" marks="3" answer="4" -->
A firm's total contribution margin is ₦480,000 and its net operating income is ₦120,000. What is its degree of operating leverage? (3 marks)

<details><summary>Solution</summary>

$DOL = \frac{480{,}000}{120{,}000} = \mathbf{4}$ — a 1% sales change moves profit by about 4%.

**Revise:** [[engineering-economics/27-break-even-analysis-2|27 — Break-Even Analysis 2]].

</details>

## Question 15
<!-- q: exact id="fec90fdf" marks="3" answer="35" accept="₦35" -->
Product P sells for ₦16 with variable cost ₦10. Product Q sells for ₦24 with variable cost ₦13. They sell in ratio 4P:1Q. What is the contribution per mix, in naira? (3 marks)

<details><summary>Solution</summary>

Contributions: P $= 6$, Q $= 11$. Per mix $= 4 \times 6 + 11 = \mathbf{₦35}$.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

## Question 16
<!-- q: exact id="5cbb6317" marks="2" answer="2000" accept="2,000 mixes" -->
Products P (contribution ₦6) and Q (₦11) sell in ratio 4P:1Q, and fixed cost is ₦70,000. How many mixes are needed to break even? (2 marks)

<details><summary>Solution</summary>

Contribution per mix $= 4(6) + 11 = ₦35$, so mixes $= 70{,}000/35 = \mathbf{2{,}000}$ mixes.

**Revise:** [[engineering-economics/28-break-even-analysis-3|28 — Break-Even Analysis 3]].

</details>

## Question 17
<!-- q: exact id="25e13f77" marks="2" answer="21" -->
At a price of ₦350, buyer A wants 6 units, B wants 11 and C wants 4. They are the only buyers. What is the market quantity demanded at ₦350? (2 marks)

<details><summary>Solution</summary>

Market quantity $= 6 + 11 + 4 = \mathbf{21}$ units — the market schedule sums every buyer at the same price.

**Revise:** [[engineering-economics/29-demand-1|29 — Demand 1]].

</details>

## Question 18
<!-- q: mcq id="00a05aa4" marks="2" -->
Workers' incomes rise and they buy more meat at every price. On a diagram, what happens to meat's demand curve?

- [ ] A movement along the curve
- [x] The curve shifts to the right
- [ ] The curve shifts to the left
- [ ] Nothing, income never affects demand

<details><summary>Solution</summary>

The curve shifts right. Income is a non-price cause, so demand itself increases at every price — a shift, not a movement (own-price changes move you along).

**Revise:** [[engineering-economics/29-demand-1|29 — Demand 1]].

</details>

## Question 19
<!-- q: exact id="7c4099a4" marks="3" answer="24538" sigfigs="3" tolerance="20" accept="24,538|₦24,538" -->
A machine costs ₦3,400,000, gives ₦950,000 a year for 5 years and has no salvage value. The MARR is 12%, so $(P/A, 12\%, 5) = 3.604776$. What is its present worth, in naira? (3 marks)

<details><summary>Solution</summary>

$PW = -3{,}400{,}000 + 950{,}000 \times 3.604776 = -3{,}400{,}000 + 3{,}424{,}538 = \mathbf{₦24{,}538}$ — barely positive: accept, but note how thin the margin is.

**Revise:** [[engineering-economics/11-comparing-alternatives-1|11 — Comparing Alternatives 1]].

</details>

## Question 20
<!-- q: exact id="5b68c2c2" marks="2" answer="21" -->
An asset has a useful life of 6 years. What is the sum of the years' digits? (2 marks)

<details><summary>Solution</summary>

$SYD = \frac{6 \times 7}{2} = \mathbf{21}$ (or $6+5+4+3+2+1$).

**Revise:** [[engineering-economics/17-depreciation-3|17 — Depreciation 3]].

</details>

## Question 21
<!-- q: exact id="bc49917b" marks="2" answer="800000" accept="800,000|₦800,000" -->
A firm charges ₦3,200,000 of depreciation a year and the tax rate is 25%. What is the yearly tax saving from depreciation, in naira? (2 marks)

<details><summary>Solution</summary>

Tax saving $= D \times t = 3{,}200{,}000 \times 0.25 = \mathbf{₦800{,}000}$ a year.

**Revise:** [[engineering-economics/18-depreciation-4|18 — Depreciation 4]].

</details>

## Question 22
<!-- q: mcq id="9ddf454b" marks="2" -->
A government imposes a sudden import duty on foreign machinery and a factory's equipment costs jump. Which category of risk is this?

- [ ] Market
- [ ] Technical
- [x] Regulatory or political
- [ ] Environmental

<details><summary>Solution</summary>

Regulatory or political: a change in government rules. The duty may show up as a higher market price, but its source is the rule change.

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|22 — Risk and Uncertainty 1]].

</details>

## About this checkpoint

Questions are new, written from [[engineering-economics/01-introduction-to-engineering-economics|lesson 01]]–[[engineering-economics/29-demand-1|lesson 29]] with fresh numbers, leaning on Parts 6–8 ([[engineering-economics/22-risk-and-uncertainty-1|lesson 22]]–[[engineering-economics/29-demand-1|lesson 29]] each carry at least one question). Every number is asserted in `check_sweep_numbers_30_38()` in `scripts/diagrams/engineering_economics_sweep.py`; the sketch answer picture (`ee-cp3-be-chart.svg`) is drawn by the same script.
