---
id: 7ad6dc2c-e02b-45df-b5cd-7909f7fb1f8f
---

# Forecasting

**Forecasting methods are either qualitative (expert judgement, surveys) or quantitative (time series and causal models); the time-series workhorses are the moving average, the weighted moving average and exponential smoothing, and every forecast is checked by measuring its errors inside a step-by-step process.**

## Before you start
<!-- bite: 6e22f46b-8e17-4115-9c1f-b44c0fba2670 -->

You should have worked through [[production-planning-and-inventory-control/06-demand-types|Demand Types]].

After this lesson you will be able to:

1. categorise forecasting methods and say what each is useful for;
2. describe the forecasting process with a flow chart, and give best practices;
3. compute simple and weighted moving averages;
4. compute exponential smoothing forecasts;
5. measure forecast error with MAD, MSE, MAPE and the tracking signal.

## What a forecasting method is
<!-- bite: 06f09148-84af-4132-ad23-bf40973bcf16 -->

A **forecasting method** is a fixed recipe for turning information into an estimate of future demand. The recipe matters because a forecast that anyone can repeat can also be checked and improved.

**Criteria for choosing one:** time available for analysis; availability and accuracy of past data; length of the forecast period; accuracy expected; cost of developing and using it; and simplicity, flexibility and durability.

## Think of it like this
<!-- bite: 6880795b-c366-4d18-8bce-b0d279478ce4 -->

Think of guessing how many people will come to church next Sunday. You could ask the ushers (judgement). You could average the last three Sundays (moving average). You could take last week's guess and nudge it toward last week's actual count (exponential smoothing). You could notice that attendance rises with the number of weddings booked (a causal model).

Where it stops matching: a factory can measure how wrong each method has been, week after week, and switch when one keeps missing.

## Categories of forecasting methods
<!-- bite: 7dc8f25b-33aa-423e-ba2f-be98c92df75d -->

| Category | Methods | Useful when |
| :--- | :--- | :--- |
| **Qualitative (judgemental)** | Delphi method; collective opinion of the sales force; executive opinion; market or consumer surveys; test marketing | new products, no data, long range |
| **Time series** | simple and weighted moving average; exponential smoothing; trend projection (least squares) | stable patterns, short to medium range |
| **Causal** | simple and multiple regression; economic indicators | demand driven by a measurable factor |

**Delphi:** a panel of experts answers anonymously in rounds, sees a summary of the others' answers, and revises until it converges. **Sales-force opinion:** simple, needs no statistics, uses the people who carry the targets and helps with new products; but it suits only the short term, salespeople may under-estimate to make targets easy, and the estimates may be unreliable.

## Economic indicators
<!-- bite: 41b7fd12-7247-4626-9e84-4e45cca7f981 -->

A causal method uses a published series that moves with your sales: gross national income, consumer prices, employment, bank deposits, industrial production, wholesale prices. Three types:

- **leading**: its value now affects sales in a later period (useful for forecasting);
- **lagging**: it reflects sales in an earlier period;
- **coincident**: it moves with sales in the same period.

Limitations: you must find a suitable indicator; it differs by product; there may be none; it may not cover the right period; and it does not work for new products. Fitting sales to an indicator is done by least squares, in the next lesson.

## The forecasting process
<!-- bite: 7a5ee6d4-2140-4104-839b-d09955e22b5a -->

1. Identify the purpose of the forecast.
2. Collect historical data.
3. Plot the data and identify patterns.
4. Select a forecast model that seems appropriate.
5. Compute forecasts for the periods of historical data.
6. Check the accuracy with one or more error measures.
7. Is the accuracy acceptable? If **no**, choose another model or adjust its parameters (back to step 4). If **yes**, go on.
8. Forecast over the planning horizon.
9. Adjust the forecast with qualitative information and insight.
10. Monitor results and measure accuracy (feedback).

## Seeing the process
<!-- bite: 9a6a566e-85ec-45af-bc90-c60cb5600f08 -->

![The forecasting process as a flow chart: purpose, collect data, plot and look for patterns, choose a model, compute forecasts for the past, check accuracy; if not acceptable go back and choose again, if acceptable forecast the planning horizon, adjust with judgement, and monitor](images/ssg439-forecast-process.svg)

The loop at "Acceptable?" is what makes it a process rather than a formula.

**Best practices:** use clean, sufficient data; combine quantitative and qualitative methods; fit the method to the pattern and horizon; measure accuracy and review it regularly; involve sales, marketing and operations together; update as new data arrives; write down the assumptions.

## Moving averages
<!-- bite: 5b2e15d2-2de7-4f87-9785-af0e4faefcc7 -->

The **simple moving average** of the last $n$ periods is the forecast for the next:

$F_{t+1} = (A_t + A_{t-1} + \dots + A_{t-n+1}) / n$

A larger $n$ smooths more but reacts more slowly.

The **weighted moving average** gives recent periods more weight: $F_{t+1} = \sum w_i A_i$, with the weights adding to 1 and the most recent heaviest.

## Worked example 1: moving averages
<!-- bite: a5113dc9-afb3-4760-bb38-6e647f37c0e5 -->

Heartland Produce had orders of 50, 75, 130, 110 and 90 from June to October.

**3-month moving average for November:** $(130 + 110 + 90)/3 = 330/3 = 110$ orders.

**Weighted, with 50 % on October, 33 % on September and 17 % on August:** $0.50(90) + 0.33(110) + 0.17(130) = 45 + 36.3 + 22.1 = 103.4$ orders.

The weighted forecast is lower because it leans on the falling recent months.

## Worked example 2: the toothpaste orders (2024/25)
<!-- bite: 287d914a-ffe6-4a07-ba0f-5a05ae7b1ce6 -->

Orders were Feb 90, Mar 110, Apr 120, May 90, Jun 150, Jul 140, Aug 120, Sep 100, Oct 110, Nov 120 (January blank).

Each 3-month average forecasts the month after its window:

| Month | May | Jun | Jul | Aug | Sep | Oct | Nov |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3-month MA | 106.67 | 106.67 | 120.00 | 126.67 | 136.67 | 120.00 | 110.00 |

May is $(90 + 110 + 120)/3 = 106.67$. April cannot be forecast this way, because January is blank. (If your table puts each average against the *last* month of its window, the same numbers start at April; say which convention you use.)

**Weighted for November**, with August 17 %, September 33 %, October 50 %: $0.17(120) + 0.33(100) + 0.50(110) = 20.4 + 33 + 55 = 108.4$.

## Exponential smoothing
<!-- bite: 357be5f9-e3bc-4ead-b591-80656da8fded -->

$F_{t+1} = F_t + \alpha (A_t - F_t) = \alpha A_t + (1 - \alpha) F_t$, with $0 \le \alpha \le 1$.

Each new forecast is the old one corrected by a fraction $\alpha$ of the last error. A large $\alpha$ reacts fast; a small one smooths more. To behave like an $n$-period moving average, take $\alpha \approx 2/(n + 1)$. It needs only the last forecast and the last actual, which is why it is so widely used. It needs a starting forecast: the first actual, or an average of the early data.

## Worked example 3: service calls
<!-- bite: 8638f446-9276-486d-b4ab-1d82fb4a57d8 -->

Monthly service calls, January to December: 37, 40, 41, 37, 45, 50, 43, 47, 56, 52, 55, 54. Use $\alpha = 0.3$ and start with $F_{\text{Feb}} = 37$ (January's actual).

- $F_{\text{Mar}} = 0.3(40) + 0.7(37) = 12 + 25.9 = 37.9$
- $F_{\text{Apr}} = 0.3(41) + 0.7(37.9) = 38.83$
- then 38.28, 40.30, 43.21, 43.15, 44.30, 47.81, 49.07, 50.85 for May to December (carry the unrounded values forward)
- next January: $0.3(54) + 0.7(50.848) = 51.79$ calls.

## Seeing the smoothing lag
<!-- bite: bdcd9980-47d5-4f39-bb11-8ed04b076a4d -->

![Service calls January to December (dots) with the exponential smoothing forecasts for alpha 0.3 (line) starting from 37 in February; the forecast lags the rising demand and reaches 51.79 for next January](images/ssg439-smoothing.svg)

Demand is rising, and the smoothed forecast always trails it. That lag is the price of smoothing: with a trend, a trend line (next lesson) or a trend-corrected smoothing does better.

## Worked example 4: the paint company (2023/24)
<!-- bite: 99e1379f-5882-420a-9441-6c43cae3a1e8 -->

Weekly paint demand for weeks 1 to 15: 30, 35, 20, 15, 10, 10, 15, 20, 30, 35, 30, 10, 12, 20, 30. Use $\alpha = 0.2$ for week 16, with a simple moving average for the week-15 forecast.

**Solution.** Take the week-15 forecast as the average of weeks 1 to 14: $292/14 = 20.86$. Then

$F_{16} = F_{15} + 0.2(A_{15} - F_{15}) = 20.86 + 0.2(30 - 20.86) = 20.86 + 1.83 = 22.69$.

State the assumption: with a 3-week average, $F_{15} = (10 + 12 + 20)/3 = 14$ and $F_{16} = 14 + 0.2(16) = 17.2$. Either is reasonable as long as you state which you used.

## Worked example 5: the nursing home (2025/26)
<!-- bite: e7180335-e4ae-454b-a491-e9d3ee749c7c -->

Monthly demand for a medicine, months 1 to 12: 90, 80, 65, 70, 100, 85, 60, 75, 90, 85, 60, 75. Use the 12-month moving average, then exponential smoothing for month 14.

**Solution.** The 12-month average is $935/12 = 77.92$. That is the forecast for month 13 and the starting value for smoothing: $F_{14} = F_{13} + \alpha(A_{13} - F_{13})$. No month-13 demand is given, so with no new data $F_{14} = 77.92$. If month 13 turns out at, say, 80 and $\alpha = 0.2$: $F_{14} = 77.92 + 0.2(2.08) = 78.34$.

## Measuring forecast error
<!-- bite: 4e0fbff3-406b-4b4f-9933-e781ded5d4c3 -->

For each period the error is $e_t = A_t - F_t$. Over $n$ periods:

- **MAD** (mean absolute deviation) $= \sum |e_t| / n$
- **MSE** (mean squared error) $= \sum e_t^2 / n$, which punishes big misses
- **MAPE** (mean absolute percentage error) $= \frac{100}{n} \sum |e_t| / A_t$
- **tracking signal** $= \sum e_t / \text{MAD}$; a value beyond about ±4 says the forecast is biased.

For the service calls, February to December: the errors are 3, 3.1, −1.83, 6.72, 9.7, −0.21, 3.85, 11.7, 4.19, 5.93, 3.15. Their sum is 49.31, MAD $= 4.85$, MSE $= 34.15$, MAPE $= 9.87$ %, and the tracking signal is $49.31/4.85 = 10.2$: far above 4, confirming the lag in the picture. This forecast is biased low and the model should be changed.

## Common pitfalls
<!-- bite: fd94edae-4664-427d-8be2-73c54bcec4e6 -->

- Placing a moving average against the wrong month. Say whether it forecasts the next month or sits beside the last.
- Weights that do not add to 1 in a weighted average.
- Starting exponential smoothing without stating $F$ for the first period.
- Reporting only MAD. A forecast can have a small MAD and still be biased; the tracking signal shows bias.

## Check your understanding
<!-- bite: 1e167579-3dd0-42fd-a7bf-d109e349bb8c -->

1. <!-- q: mcq id="e84b61ef-19b4-4a79-b0f2-386ae1698724" -->
   Last week's forecast was 200 and actual demand was 240. With $\alpha = 0.25$, what is this week's forecast?

   - [ ] 200
   - [x] 210
   - [ ] 230
   - [ ] 240

   <details><summary>Answer</summary>

   $200 + 0.25(240 - 200) = 210$.

   </details>

2. <!-- q: mcq id="ee57418e-1f75-42a3-a08d-a350588d491d" -->
   Which forecasting method uses a panel of experts answering anonymously in rounds?

   - [ ] Market survey
   - [x] Delphi method
   - [ ] Sales-force composite
   - [ ] Exponential smoothing

   <details><summary>Answer</summary>

   The Delphi method.

   </details>

3. <!-- q: exact id="62e4528c-2051-4cc4-9b35-fa65f82a4cbf" answer="110" -->
   Demand for the last three months was 100, 120 and 110. What is the 3-month moving average forecast for next month?

   <details><summary>Answer</summary>

   $(100 + 120 + 110)/3 = 110$.

   </details>

## Before moving on
<!-- bite: ad4b43d3-03d3-4026-8dff-632298e06637 -->

You can choose a method, run the process, and compute and judge time-series forecasts. **Next:** [[production-planning-and-inventory-control/07a-forecasting-by-regression-and-correlation|07a — Forecasting by Regression and Correlation]], the trend line and the economic-index questions that open most SSG 439 papers.

## Related
<!-- bite: 198f2d64-7485-4ddf-b82b-70604f8df312 -->

- [[production-planning-and-inventory-control/06-demand-types|Demand Types]]: what has to be forecast

## About this lesson
<!-- bite: a72cc02a-bebd-4724-8a70-25be5961ced1 -->

**Level:** Intermediate. **Covers:** categories of forecasting methods and their uses, economic indicators, the forecasting process and best practices, simple and weighted moving averages, exponential smoothing, MAD, MSE, MAPE and the tracking signal (SSG 439 2023/24 Q1d, Q2b; 2024/25 Q3b, Q3c; 2025/26 Q1b, Q2; class test). **Sources:** the SSG 439 forecasting slides, class notes and textbook chapter; every number checked, and both pictures drawn, by `scripts/diagrams/ppc_ssg439.py`.
