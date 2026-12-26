---
id: e3c2ba64-d4cf-431b-8d0b-a2842ad7e68d
---

---
---

# Capstone 3: Trend Fit and Report

**Stocktake fits one least-squares line to the daily totals, checks its residuals, flags the extrapolation, and prints the whole report in one run.**

## Before you start
<!-- bite: 451688ce-4b0e-4dbb-a189-5073508e2f49 -->

You need Capstone 2's `daily_totals` (day → total pairs) and the closed-form fit from [[languages/05-cpp/09-modelling-real-data-2|Modelling Real Data 2]] — the same formulas, now in library code with their own tests. The fixture and its known totals ($111$ overall; days $15, 16, 16, 20, 21, 23$) carry over unchanged.

After this lesson you will be able to:

1. Implement `fit_line` and `predict` over day/total points, with the sums visible.
2. Verify a fit three ways: exact fractions, residual sum, and asserted test values.
3. Print a report whose extrapolation flag travels with the prediction, not in a footnote.

Every number below was printed by the compiled programme or asserted by its tests (g++ 16.2.1, CMake 4.3.0) while this lesson was written — and cross-checked against exact fractions computed independently.

## What trend fit and report are
<!-- bite: f8281279-a022-41c0-85a2-72d61d3f533f -->

Counts describe six days; a trend describes change across them. The fit asks for the straight line hugging the daily totals closest under squared residuals, prediction extends it one day past the data — flagged, because day $7$ has no data behind it — and the report puts fixture, totals, simulation-free fit and limits in one place, each claim at the strength its method earned.

## Think of it like this
<!-- bite: abf7d444-19f4-482a-9a07-bb3652d28fde -->

Think of threading a ruler through six pins on a board, one pin per day, higher pins for busier days (the picture from [[languages/05-cpp/09-modelling-real-data-1|Modelling 1]], now with real programme pins). Slide and tilt until the squared gaps to the ruler are smallest. Then step back and look at where the pins stray: that leftover pattern is the board commenting on whether "straight" was even the right shape.

**Where the analogy stops working.** The ruler only ever minimises vertical gaps — a modelling choice, not a law. And past the last pin (day $7$) the ruler is drawn on hope: the programme prints the number anyway, dashed-flagged, because a flagged extrapolation is useful and a silent one is a lie.

## Where we stopped
<!-- bite: 005114a8-9eab-45a5-a20a-a62f991b9015 -->

Capstone 2 left two totals tables summing to $111$, with `daily_totals` returning $\{(1,15), (2,16), (3,16), (4,20), (5,21), (6,23)\}$. This lesson adds `fit_line` and `predict` to the library, grows `main` into the final report, and adds the fit asserts to the tests. Nothing else in the programme changes — the shape from Capstone 1 pays off here.

## Terms used in this lesson
<!-- bite: c927cd2c-248c-428a-ad9d-921541dc3f5b -->

1. **Least squares**: The fit minimising the sum of squared residuals — the closed forms from Modelling.
2. **Fitted value**: The line's prediction at an observed day, $\hat{y} = a + bx$.
3. **Residual**: Observed minus fitted, per day. Their sum is $0$ whenever an intercept is fitted — a built-in check.
4. **Extrapolation**: Predicting outside the observed range (here, day $7$ after days $1$–$6$). Arithmetic, not evidence; always flagged.

## Step 1: the fit, from the four sums
<!-- bite: 1ddc97bd-f4b3-44a7-8451-f3154b9a2571 -->

```cpp
Fit fit_line(const std::vector<std::pair<int, int>> &points) {
    const double n = static_cast<double>(points.size());
    double sx = 0, sy = 0, sxx = 0, sxy = 0;
    for (const auto &[x, y] : points) {
        sx += x;
        sy += y;
        sxx += static_cast<double>(x) * x;
        sxy += static_cast<double>(x) * y;
    }
    const double slope = (n * sxy - sx * sy) / (n * sxx - sx * sx);
    const double intercept = sy / n - slope * (sx / n);
    return {intercept, slope};
}

double predict(const Fit &fit, double x) { return fit.intercept + fit.slope * x; }
```

The closed forms from Modelling, written once, in `double`. For this fixture the sums are $\sum x = 21$, $\sum y = 111$, $\sum x^2 = 91$, $\sum xy = 418$ (cross-products: $15, 32, 48, 80, 105, 138$). The slope and intercept from those sums, one operation per line:

$$\begin{aligned}
b &= \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2} &&\text{put the sums in}\\
&= \frac{6 \times 418 - 21 \times 111}{6 \times 91 - 21^2} &&\text{work out 21 squared}\\
&= \frac{6 \times 418 - 21 \times 111}{6 \times 91 - 441} &&\text{multiply the bottom first product}\\
&= \frac{6 \times 418 - 21 \times 111}{546 - 441} &&\text{multiply the top first product}\\
&= \frac{2508 - 21 \times 111}{546 - 441} &&\text{multiply the top second product}\\
&= \frac{2508 - 2331}{546 - 441} &&\text{subtract the top}\\
&= \frac{177}{546 - 441} &&\text{subtract the bottom}\\
&= \frac{177}{105} &&\text{cancel 3 top and bottom}\\
&= \frac{59}{35} &&\text{now the intercept}\\
a &= \bar{y} - b\bar{x} &&\text{put the values in}\\
&= \frac{111}{6} - \frac{59}{35} \times \frac{21}{6} &&\text{multiply the top}\\
&= \frac{111}{6} - \frac{1239}{35 \times 6} &&\text{multiply the bottom}\\
&= \frac{111}{6} - \frac{1239}{210} &&\text{cancel 3 in the second fraction}\\
&= \frac{111}{6} - \frac{413}{70} &&\text{put over a common denominator}\\
&= \frac{3885}{210} - \frac{1239}{210} &&\text{subtract}\\
&= \frac{2646}{210} &&\text{cancel 42 top and bottom}\\
&= \frac{63}{5}
\end{aligned}$$

Those fractions were computed independently of the programme; the programme must land on them.

## Step 2: the final main
<!-- bite: ad65605d-8553-40ac-817d-a17dd10e5bf5 -->

```cpp
#include "stock.hpp"

#include <fstream>
#include <iomanip>
#include <iostream>

int main(int argc, char *argv[]) {
    const char *path = argc > 1 ? argv[1] : "stock.log";
    std::ifstream in(path);
    if (!in) {
        std::cerr << "cannot open " << path << "\n";
        return 1;
    }
    std::vector<Sale> sales;
    try {
        sales = parse_sales(in);
    } catch (const std::exception &e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }

    std::cout << "items:\n";
    for (const auto &[item, total] : totals_per_item(sales)) {
        std::cout << item << " " << total << "\n";
    }

    const auto days = daily_totals(sales);
    std::cout << "days:\n";
    for (const auto &[day, total] : days) {
        std::cout << day << " " << total << "\n";
    }

    const Fit fit = fit_line(days);
    std::cout << std::fixed << std::setprecision(4)
              << "fit: intercept " << fit.intercept << " slope " << fit.slope << "\n";
    const int last_day = days.back().first;
    std::cout << "day " << (last_day + 1) << " prediction " << predict(fit, last_day + 1)
              << " (extrapolation)\n";
    return 0;
}
```

Built and run on the fixture, it printed exactly:

```text
items:
apples 74
bread 37
days:
1 15
2 16
3 16
4 20
5 21
6 23
fit: intercept 12.6000 slope 1.6857
day 7 prediction 24.4000 (extrapolation)
```

## Worked example 1: checking the fit three ways
<!-- bite: 08284a8b-d041-4b85-af2c-214106222464 -->

**By fractions.** We want $b = ?$ and $a = ?$. Slope $\frac{177}{105}$ cancels by $3$ to $\frac{59}{35} \approx 1.6857$; intercept $\frac{63}{5} = 12.6$ exactly. The programme printed `12.6000` and `1.6857` — the rounded forms of the same numbers.

**By residuals.** Fitted values $\frac{67}$-style exact fractions from Modelling's pattern, here: day $1$: $\frac{100}{7}$, residual $\frac{5}{7}$; day $2$: $\frac{559}{35}$, residual $\frac{1}{35}$; day $3$: $\frac{618}{35}$, residual $-\frac{58}{35}$; day $4$: $\frac{677}{35}$, residual $\frac{23}{35}$; day $5$: $\frac{736}{35}$, residual $-\frac{1}{35}$; day $6$: $\frac{159}{7}$, residual $\frac{2}{7}$. Sum: $\frac{25 + 1 - 58 + 23 - 1 + 10}{35} = 0$ — least squares with an intercept guarantees it, so a non-zero sum in any future edit is a bug alarm, for free.

**By prediction.** Day $7$ from the same fractions, one operation at a time:

$$\begin{aligned}
\hat{y}_x &= \frac{63}{5} + \frac{59}{35} x &&\text{put x = 7 in}\\
\hat{y}_7 &= \frac{63}{5} + \frac{59}{35} \times 7 &&\text{multiply the fraction by 7}\\
&= \frac{63}{5} + \frac{413}{35} &&\text{put over a common denominator}\\
&= \frac{441}{35} + \frac{413}{35} &&\text{add}\\
&= \frac{854}{35} &&\text{cancel 7 top and bottom}\\
&= \frac{122}{5} &&\text{now to a decimal}\\
&= 24.4
\end{aligned}$$

— the programme's `24.4000`, flagged `(extrapolation)` in the same breath.

**Answer:** intercept $12.6$, slope $\frac{59}{35}$, day-$7$ prediction $24.4$ flagged — three independent routes (fractions, residual sum, printed report) landing on one fit.

## Worked example 2: the tests gain the fit
<!-- bite: 6ad3bfa2-d220-4b66-9318-1a36a3628ecc -->

The test suite's fit asserts (on the two-point case, where the line is exact):

```cpp
const Fit fit = fit_line({{1, 15}, {2, 16}});
assert(std::abs(fit.slope - 1.0) < 1e-9);
assert(std::abs(fit.intercept - 14.0) < 1e-9);
```

Two points, slope exactly $1$, intercept exactly $14$ — asserted to $10^{-9}$ and passing in the verified CTest run (`100% tests passed`). A tolerance comparison is the honest form here: `double` arithmetic recomputes the same closed form, so exact equality would mostly pass, but the tolerance states the real claim ("the formula, to rounding") and survives a compiler that reorders the sums.

**Answer:** slope $1$ and intercept $14$ asserted within $10^{-9}$; suite green. Change a fixture count and the *report* changes with it — the asserts on totals (Capstone 2) fire first, which is the behaviours layered correctly.

## The C++ in this lesson
<!-- bite: 282b373c-a63c-4ced-91d3-7fd4d1eedfbf -->

1. **Fit**: closed forms over the four sums, in `double`; structured bindings unpack the points.
2. **Report**: one `main`, thin throughout — parse (throwing, caught once), aggregate, fit, print with `std::fixed`/`setprecision(4)`; paths from `argv` with a fixture default; open-failure and parse-failure both exit $1$ with a named message.
3. **Verification**: fractions computed independently, residual sum pinned to zero, fit asserted in tests with tolerances — three routes, one answer.

## Common pitfalls and traps
<!-- bite: 5f63b0ae-9c07-44ee-a4d8-53f9dec65755 -->

1. **Integer division in the means.** `sy / n` with both `int` silently truncates. The cast to `double` at accumulation time (as written) is the fix — or integer people reach for fractions, as in Modelling.
2. **An unflagged extrapolation.** $24.4$ for day $7$ is arithmetic on a trend fitted to six days. The `(extrapolation)` travels with the number in the same line — separate it and someone will quote the number without the flag.
3. **Exact `double` equality in tests.** Compare with a tolerance (`std::abs(diff) < 1e-9`); the claim is the formula, not the bit pattern.
4. **Residuals summed in floating point and trusted to hit $0$.** The exact sum is $0$ (Worked example 1); in floating point it lands within rounding — another tolerance, not an `==`.
5. **Recomputing sums in `main`.** The sums live in `fit_line` alone; a second copy in the report would drift from the tested one on the first edit.

## Check your understanding
<!-- bite: 0e402068-8988-4ebe-8568-da9610d6b7e0 -->

Try each one before you open the answer.

1. <!-- q: exact id="ede9d84d" answer="12.6000" accept="12.6" -->
   The report's fit line prints the intercept as what (four decimal places)?

   <details><summary>Answer</summary>

   `12.6000` — the fraction $\frac{63}{5}$ in the report's fixed format.

   </details>

2. <!-- q: exact id="c46e7cd1" answer="1.6857" -->
   And the slope, to four places?

   <details><summary>Answer</summary>

   `1.6857` — $\frac{59}{35}$ rounded, matching the independent fraction computation.

   </details>

3. <!-- q: mcq id="2a28a88d" -->
   The day-$7$ prediction is printed with `(extrapolation)` because…

   - [ ] The arithmetic might overflow
   - [x] Day $7$ is outside the observed days $1$–$6$; the line computes happily beyond its evidence
   - [ ] `predict` only works for integer days

   <details><summary>Answer</summary>

   The middle one. The flag is part of the number's meaning: $24.4$ is a formula talking, not data.

   </details>

4. <!-- q: gap id="f7e0167b" answers="residuals" -->
   The six leftover amounts (observed minus fitted) that must sum to ___ when an intercept is fitted — name the quantity checked.

   <details><summary>Answer</summary>

   The residuals: $\frac{5}{7} + \frac{1}{35} - \frac{58}{35} + \frac{23}{35} - \frac{1}{35} + \frac{2}{7} = 0$ exactly — a free bug alarm.

   </details>

5. <!-- q: open id="7c319ae8" -->
   In your own words: why assert the fit with a $10^{-9}$ tolerance instead of `==`?

   <details><summary>Answer</summary>

   Model answer: the claim being tested is "the closed-form formula", and floating-point arithmetic recomputes it with rounding that can differ by compiler or order of operations. A tolerance states that claim honestly and stays green across legitimate implementations, while still catching any real formula error, which would be off by far more.

   </details>

6. <!-- q: exact id="d329d6c0" answer="24.4000" accept="24.4" -->
   Day $7$'s printed prediction, four decimal places?

   <details><summary>Answer</summary>

   `24.4000` — $\frac{122}{5}$ exactly, flagged extrapolation in the same line.

   </details>

## Check your understanding: worked problems
<!-- bite: fde3886a-df25-4851-a461-3465babce622 -->

1. <!-- q: exact id="13d797f9" answer="111" -->
   The sums feeding the fit: $\sum y$ over the six daily totals — what value?

   <details><summary>Answer</summary>

   $111$: $15 + 16 + 16 + 20 + 21 + 23$ — the same grand total both aggregations cross-checked to.

   </details>

2. <!-- q: exact id="962dbdab" answer="418" -->
   $\sum xy$ for the fit (each day times its total, added): what value?

   <details><summary>Answer</summary>

   $418$: $15 + 32 + 48 + 80 + 105 + 138$ — the numerator ingredient that produced $\frac{59}{35}$.

   </details>

3. <!-- q: exact id="bdfc6825" answer="14" -->
   Two-point test: points $(1, 15)$ and $(2, 16)$. What intercept does the assert expect?

   <details><summary>Answer</summary>

   $14$: slope $1$ through $(1, 15)$ gives $15 - 1 \times 1 = 14$ — asserted within $10^{-9}$.

   </details>

4. <!-- q: exact id="08f5d6c4" answer="1" -->
   Exit status when the input file cannot be opened?

   <details><summary>Answer</summary>

   $1$, with `cannot open <path>` on `std::cerr` — the same failure code as a parse error (Capstone 1's bad line).

   </details>

## Practice — independent task
<!-- bite: 9626b890-9b2d-40cd-9402-47b116f1568a -->

Build the finished programme yourself from the three capstone lessons and verify each stage:

1. Recreate the full project (CMakeLists, header, library, main, tests, fixture). Predict the entire report output before running — every line, including `12.6000`, `1.6857`, `24.4000 (extrapolation)`.
2. Add a residuals print (one line per day, observed minus fitted, four decimals) behind a second flag or in the tests; predict the six values $\approx 0.7143, 0.0286, -1.6571, 0.6571, -0.0286, 0.2857$ and that they sum to $\approx 0$.
3. Point the programme at a missing file and at the bad two-line file; predict both messages and exit codes.

**Done when** the project configures from clean, builds warning-free, tests pass, the report matches prediction line for line, and both failure modes refuse by name.

## Tradeoffs, limits and extensions
<!-- bite: eaeff78e-5edd-4648-b9fb-f0b5ffc7b10a -->

The fit is one predictor on six points: transparent, exact, and exactly as trustworthy as six generated days deserve. The report's discipline — flagged extrapolation, asserted fractions, residual check — is worth more than the line itself, and it transfers verbatim to real data with a different `fit_line` behind it. Extensions with real shape: per-item fits (the aggregations already separate them), robust loss instead of squares, and streaming input instead of a whole-file parse. Each keeps the same skeleton: contract in the header, logic in the library, claims at their earned strength in the report.

## Before moving on
<!-- bite: 5ebdfe87-8877-40c2-80ef-82bb85643ce5 -->

The tool parses, aggregates, fits and reports — every number asserted, every failure named, all of it built by the skeleton from lesson 16. The course ends with defending it out loud.

**Next:** [[languages/05-cpp/interview/index|C++ Interview Prep]] — the question bank that probes exactly these moves, from layers and exceptions to templates and threads.

## Related
<!-- bite: 25b354b2-43b5-45d2-bcf9-aa82050ce570 -->

- [[languages/05-cpp/17-capstone-1-the-tool-and-its-shape|17 — Capstone 1: The Tool and Its Shape]] — the parser this report sits on
- [[languages/05-cpp/18-capstone-2-aggregation-and-lookup|18 — Capstone 2: Aggregation and Lookup]] — the totals feeding the fit
- [[languages/05-cpp/09-modelling-real-data-2|09 — Modelling Real Data 2: Worked Examples]] — the fit worked by hand
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 1a2605ec-1df1-40df-82cd-b058cec300ee -->

- **Run:** the finished programme printed the full report — items `apples 74`, `bread 37`; days `15 16 16 20 21 23`; `fit: intercept 12.6000 slope 1.6857`; `day 7 prediction 24.4000 (extrapolation)` — with the test suite passing (`100% tests passed`) and the bad-fixture refusal (`error: bad line 2: 2 bread`, exit $1$) from Capstone 1. Fractions, residuals and the day-$7$ value were computed independently (exact rational arithmetic) before the code ran. g++ 16.2.1, CMake 4.3.0, 2026-12-26.
- **Level:** Intermediate. Capstone 3 of 3 in [[languages/05-cpp/index|C++]]: trend fit and report.
