---
id: adc99fd9-ba20-4271-8c90-eafbd9215c31
---

# Evaluation Metrics 5: Regression Metrics

All the metrics so far score classes. But what if the model predicts a number, like tomorrow's sales? Then we need regression metrics.

## Before you start
<!-- bite: 6541a25f-9dc9-41ab-b639-4e04a767f787 -->

You should know what regression is ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]). You need averages, squares and square roots.

After this lesson you will be able to:

- calculate MAE, MSE, RMSE, R² and MAPE from a table of actual and predicted values;
- say what each one tells you and how they differ;
- interpret the results for someone who doesn't know the formulas.

Those metrics were for classification. For regression we use different ones, because the output is a number and not a class.

## What regression metrics are
<!-- bite: 50c46bab-b853-4c46-90ce-efe23eeee35d -->

Regression metrics measure how far a model's predicted numbers are from the actual numbers. In the regression task, we are supposed to predict the target variable which is in the form of continuous values.

So "regression" is back. We met it in [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]], but in case it has slipped: regression is when the answer is a number, like a price or tomorrow's sales, not a class like spam or not spam.

Next: five metrics, one per bite, starting with MAE.

## 1. Mean Absolute Error (MAE)
<!-- bite: d1e86f31-add5-4404-9e8c-89589cf1a89b -->

The simplest question first: on average, how far off is the model? That's MAE.

It calculates the average of the absolute difference between the predicted and actual values. It gives a clear view of the model's prediction accuracy but it does not show whether the errors are due to over- or under-prediction.

$$
MAE = \frac{1}{N} \sum_{j=1}^{N} |y_j - \hat{y}_j|
$$

where y\_j = Actual value and ŷ\_j = Predicted value.

## Seeing MAE and MSE
<!-- bite: aca15d84-39be-42f8-a780-e95257396233 -->

![Four flats with yearly rents 200, 250, 300 and 400 thousand naira, predicted as 210, 240, 330 and 380. The misses are 10, 10, 30 and 20. MAE averages them as they are: 70 / 4 = 17.5. MSE squares them first, 100, 100, 900 and 400, and averages those: 1500 / 4 = 375. Squaring makes the one 30 miss count for 60 percent of the MSE](../images/sweep-mae-mse.svg)

Four flats, rents 200, 250, 300 and 400 thousand naira, predicted 210, 240, 330 and 380. MAE averages the misses as they are: $70 / 4 = 17.5$. MSE squares them first: $1500 / 4 = 375$. Squaring makes the one big miss, 30, count for 900 of the 1500.

## 2. Mean Squared Error (MSE)
<!-- bite: a48d246a-5714-4561-ab84-53ef97080dd5 -->

But what if a big miss should count for more than a few small ones? That's MSE.

It calculates the average of the squared difference between the predicted and actual values. Squaring the differences ensures that larger errors are penalized more heavily, which helps in making it sensitive to outliers.

$$
MSE = \frac{1}{N} \sum_{j=1}^{N} (y_j - \hat{y}_j)^2
$$

## 3. Root Mean Squared Error (RMSE)
<!-- bite: ec98a294-7204-42f0-b37c-ec8bdba9b948 -->

MSE comes out in squared units (naira squared, say), which is hard to picture. So how do we get back to the data's own units? That's RMSE.

This is the square root of MSE, bringing the metric back to the original scale of the data. Like MSE, it heavily penalizes larger errors but is easier to interpret as it is in the same units as the target variable.

$$
RMSE = \sqrt{\frac{\sum_{j=1}^{N} (y_j - \hat{y}_j)^2}{N}}
$$

## Seeing RMSE and R²
<!-- bite: 566f6ef6-de42-4f62-91e9-c60f2500e70f -->

![RMSE and R squared for the same four flats. RMSE is the square root of the MSE, √375 = 19.4 thousand naira, back in the rent's own units. R squared compares the model with always guessing the average rent, 287.5: the model's squared misses add to 1500, the average-guess misses to 21875, so R squared = 1 - 1500 / 21875 = 0.931](../images/sweep-rmse-r2.svg)

RMSE brings the MSE back to naira: $\sqrt{375} = 19.4$ thousand. R² compares the model (left) with always guessing the average rent, 287.5 (right): squared misses of 1500 against 21875, so $R^2 = 1 - 1500/21875 = 0.931$.

## 4. R² (R-squared)
<!-- bite: d5fd5163-2eba-4158-ac33-5351289b7bd8 -->

The three so far are all in the data's units. But how much better is the model than just guessing the average every time? That's what R² tells you.

The R² score represents the proportion of the variance in the dependent variable that is predictable from the independent variable(s).

$$
R^2 = 1 - \frac{\sum_{j=1}^{N} (y_j - \hat{y}_j)^2}{\sum_{j=1}^{N} (y_j - \bar{y})^2}
$$

where ȳ = Mean of the actual values, y\_j = Actual value and ŷ\_j = Predicted value.

## 5. Mean Absolute Percentage Error (MAPE)
<!-- bite: 34a2be1c-bcd8-48af-a81c-39bd0ed81ee4 -->

And what if you want the error as a percentage instead? That's MAPE.

MAPE is a popular percentage-based metric used to measure forecasting accuracy by calculating the average absolute percentage difference between predicted and actual values.

The formula is below, where N = number of observations, A\_i is the actual value and P\_i is the predicted value.

$$
\text{MAPE} = \frac{1}{N} \sum_{i=1}^{N} \left| \frac{A_i - P_i}{A_i} \right| \times 100\%
$$

## Seeing MAPE
<!-- bite: 7641f67a-df5b-4b59-9b0f-3bcc2ecf33b6 -->

![MAPE for the same four flats: each miss as a percentage of the actual rent. 10 of 200 is 5 percent, 10 of 250 is 4 percent, 30 of 300 is 10 percent and 20 of 400 is 5 percent. Their average, the MAPE, is 6 percent. A 10 thousand miss counts for more on a cheap flat than on a dear one](../images/sweep-mape.svg)

The same four misses as percentages of the actual rent: 5%, 4%, 10% and 5%, which average to a MAPE of 6%. A miss of 10 thousand is 5% of a 200 thousand flat but only 2.5% of a 400 thousand one.

## Worked example 1: all five on one table
<!-- bite: e9bbc7b2-136f-48c2-8cf4-2005433ef958 -->

Actual values 3, 5, 8, 10. Predicted 4, 5, 6, 11. The errors $y - \hat{y}$ are −1, 0, 2, −1.

| Metric | Working | Value |
|---|---|---|
| MAE | $\frac{1 + 0 + 2 + 1}{4}$ | 1 |
| MSE | $\frac{1 + 0 + 4 + 1}{4}$ | 1.5 |
| RMSE | $\sqrt{1.5}$ | 1.225 |
| R² | $\bar{y} = 6.5$, $\sum (y - \bar{y})^2 = 12.25 + 2.25 + 2.25 + 12.25 = 29$, so $1 - \frac{6}{29}$ | 0.793 |
| MAPE | $\frac{1}{4}\left(\frac{1}{3} + 0 + \frac{2}{8} + \frac{1}{10}\right) \times 100\%$ | 17.1% |

Every metric starts from the same four errors. MAE and RMSE are in the data's own units; R² and MAPE have no units.

## Seeing regression example 1
<!-- bite: 128321c5-5a87-4866-9ddb-1d37a098e899 -->

The red lines are the four errors every metric is built from.

![Actual 3, 5, 8, 10 as dots and predicted 4, 5, 6, 11 as squares, with red error lines. MAE 1, MSE 1.5, RMSE 1.225, R² 0.793, MAPE 17.1%.](../images/em-ex10-all-five.svg)

## Worked example 2: same MAE, different RMSE
<!-- bite: da4696c5-1bf5-47c6-9f49-2adc1c5d7bc7 -->

Model A misses four values by 2, 2, 2 and 2. Model B misses them by 0, 0, 0 and 8.

- MAE: A $= \frac{8}{4} = 2$ and B $= \frac{8}{4} = 2$. The same.
- RMSE: A $= \sqrt{\frac{4 \times 4}{4}} = 2$ and B $= \sqrt{\frac{64}{4}} = 4$.

RMSE doubles for B because squaring makes its one big miss count extra. So when RMSE is much bigger than MAE, look for a few large errors; when they are close, the errors are about the same size.

## Seeing regression example 2
<!-- bite: 414d6496-1aa2-439b-8e45-36642172b60b -->

Same total miss, spread evenly or all in one place.

![Model A misses by 2, 2, 2, 2 and model B by 0, 0, 0, 8. Both have MAE 2; RMSE is 2 for A and 4 for B.](../images/em-ex11-same-mae.svg)

## Worked example 3: the model that always guesses the mean
<!-- bite: 731f9370-add2-4b5d-bbf5-55d214bb9131 -->

Actual values 2, 4, 6, 8, with mean 5. A lazy model predicts 5 every time.

- Its squared errors: $9 + 1 + 1 + 9 = 20$.
- The mean's squared errors, the bottom of R²: also $9 + 1 + 1 + 9 = 20$.

$$
R^2 = 1 - \frac{20}{20} = 0
$$

Its MAE is 2 and its RMSE is $\sqrt{5} \approx 2.236$, which sound like real numbers, but R² shows it learned nothing beyond the average. That is what R² = 0 means.

## Seeing regression example 3
<!-- bite: 2ba43065-121a-4639-a047-95880cdc3537 -->

A flat line at the mean, and the same gaps whichever way you measure them.

![Actual values 2, 4, 6, 8 and a flat prediction of 5. The model's squared misses, 20, equal the mean's, so R² = 0.](../images/em-ex12-mean-model.svg)

## Worked example 4: MAPE near zero
<!-- bite: 7532cef7-4d3a-4cfd-ad70-cf628ed19849 -->

Two items. The first is actually 100 and predicted 110. The second is actually 2 and predicted 4.

- Percentage errors: $\frac{|100 - 110|}{100} = 10\%$ and $\frac{|2 - 4|}{2} = 100\%$.
- MAPE $= \frac{10\% + 100\%}{2} = 55\%$, while MAE $= \frac{10 + 2}{2} = 6$.

A miss of just 2 on a tiny value counts as 100% and dominates MAPE. If actual values can be near zero (sales on a quiet day, say), use MAE or RMSE instead.

## Seeing regression example 4
<!-- bite: c58b0993-81f3-4695-8546-82c3c5bebcf1 -->

The small item's bar is ten times longer, though its miss is five times smaller.

![Actual 100 predicted 110 is a 10% error; actual 2 predicted 4 is a 100% error. MAPE 55%, MAE 6.](../images/em-ex13-mape.svg)

## Regression metrics in scikit-learn
<!-- bite: fe96f416-6232-489f-9662-67248c2ecbcc -->

For predicting a continuous number rather than a class:

- **Mean Absolute Error (MAE)** — average of `|prediction - actual|`, in the original units, easy to interpret directly ("predictions are off by $8,000 on average").
- **Mean Squared Error (MSE)** — average of `(prediction - actual)²` — penalizes large errors disproportionately more than small ones, since the error is squared before averaging (see [[02-expectation-and-variance|expectation-and-variance]] for the variance-flavored reasoning behind this).
- **R² (R-squared)** — the fraction of variance in the target that the model explains, from 0 (no better than predicting the mean every time) to 1 (perfect predictions).

```python
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
mean_absolute_error(y_true, y_pred)
mean_squared_error(y_true, y_pred)
r2_score(y_true, y_pred)
```

## Check your understanding
<!-- bite: 02100e52-73e4-4806-85e3-ccc1981e0e6a -->

Try each one before you open the answer.

1. <!-- q: gap id="bcf9c1f7" answers="1.33333333333|4/3;2.66666666667|8/3" sigfigs="2" -->
   Fill in the gaps. Actual = (10, 20, 30), predicted = (12, 18, 30). MAE is ___ and MSE is ___.

   <details><summary>Answer</summary>

   Errors are 2, 2 and 0. MAE = (2 + 2 + 0) / 3 = 1.333. MSE = (4 + 4 + 0) / 3 = 2.667.

   </details>

2. <!-- q: mcq id="05cbd500" -->
   Why is RMSE often easier to explain than MSE?

   - [ ] It is always smaller
   - [x] It is in the same units as the target, because the square root undoes the squaring
   - [ ] It ignores outliers

   <details><summary>Answer</summary>

   It is in the same units as the target variable, because the square root undoes the squaring.

   </details>

3. <!-- q: exact id="e7d57f70" answer="10" accept="10%" tolerance="0.01" -->
   The actual value is 200 and the prediction is 180. With only this one value, what is the MAPE, as a percentage?

   <details><summary>Answer</summary>

   10%. |200 − 180| / 200 × 100% = 20 / 200 × 100% = 10%.

   </details>

4. <!-- q: mcq id="bc0da31c" -->
   A model has R² = 1. What does that mean?

   - [x] Perfect predictions
   - [ ] No better than predicting the mean every time
   - [ ] Every prediction is off by 1

   <details><summary>Answer</summary>

   Perfect predictions. R² = 0 means no better than always predicting the mean.

   </details>

5. <!-- q: open id="fd115cc9" -->
   MAE = 4.1 and RMSE = 4.32 for a forecast. What does it mean that they are so close?

   <details><summary>Answer</summary>

   There are no big, sudden misses. RMSE punishes large errors more, so if it is close to MAE the errors are all about the same size.

   </details>

## Check your understanding: worked problems
<!-- bite: 3dc91ae6-cd88-4cf0-ad43-8be89649475b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="93d301cd" answer="1" accept="one" -->
   Actual = (3, 5, 8), predicted = (2, 5, 10). What is the MAE?

   <details><summary>Answer</summary>

   1. The errors are 1, 0 and 2, so MAE = 3/3 = 1.

   </details>

2. <!-- q: gap id="caf644e3" answers="1.66666666667|5/3;1.29099444874" sigfigs="2" -->
   Fill in the gaps. Actual = (3, 5, 8), predicted = (2, 5, 10). MSE is ___ and RMSE is ___.

   <details><summary>Answer</summary>

   MSE = (1 + 0 + 4)/3 ≈ 1.67. RMSE = √(5/3) ≈ 1.29, in the same units as the target.

   </details>

3. <!-- q: exact id="2b8c2b46" answer="0.605263157895" sigfigs="2" -->
   Actual = (3, 5, 8), predicted = (2, 5, 10). What is R²? (ȳ = 16/3, and Σ(y − ȳ)² = 38/3.)

   <details><summary>Answer</summary>

   About 0.61. R² = 1 − 5 ÷ (38/3) = 1 − 15/38 ≈ 0.605.

   </details>

4. <!-- q: exact id="7780afe9" answer="2" accept="two" -->
   Four predictions miss by 0, 0, 0 and 4. What is the RMSE?

   <details><summary>Answer</summary>

   2. $\sqrt{\frac{0 + 0 + 0 + 16}{4}} = \sqrt{4} = 2$. The MAE is only 1: the single big miss doubles the RMSE.

   </details>

5. <!-- q: exact id="60992bfb" answer="30" accept="30%" -->
   Actual values 200 and 4, predicted 180 and 6. What is the MAPE, as a percentage?

   <details><summary>Answer</summary>

   30. The percentage errors are $\frac{20}{200} = 10\%$ and $\frac{2}{4} = 50\%$, and their average is 30%.

   </details>

## Flashcards
<!-- bite: 5e38e1c8-16b0-476b-bd14-ae94c3a8270e -->

1. <!-- card: id="a3b6e98c" --> State the formula for MAE.

   <details><summary>Answer</summary>

   $MAE = \frac{1}{N} \sum_{j=1}^{N} |y_j - \hat{y}_j|$: the average size of the error.

   </details>

2. <!-- card: id="26f85868" --> State the formula for MSE, and say why it squares the errors.

   <details><summary>Answer</summary>

   $MSE = \frac{1}{N} \sum_{j=1}^{N} (y_j - \hat{y}_j)^2$. Squaring makes big errors count much more than small ones.

   </details>

3. <!-- card: id="48493a88" --> State the formula for RMSE.

   <details><summary>Answer</summary>

   $RMSE = \sqrt{\frac{\sum_{j=1}^{N} (y_j - \hat{y}_j)^2}{N}}$, the square root of MSE.

   </details>

4. <!-- card: id="1bdec80f" --> State the formula for $R^2$.

   <details><summary>Answer</summary>

   $R^2 = 1 - \frac{\sum_{j} (y_j - \hat{y}_j)^2}{\sum_{j} (y_j - \bar{y})^2}$, where $\bar{y}$ is the mean of the actual values.

   </details>

5. <!-- card: id="093b00ff" --> What does $R^2 = 0$ mean?

   <details><summary>Answer</summary>

   The model is no better than always predicting the mean of the actual values.

   </details>

6. <!-- card: id="b23a7424" --> State the formula for MAPE.

   <details><summary>Answer</summary>

   $\text{MAPE} = \frac{1}{N} \sum_{i=1}^{N} \left| \frac{A_i - P_i}{A_i} \right| \times 100\%$, where $A_i$ is the actual value and $P_i$ the prediction.

   </details>

7. <!-- card: id="bae05df6" --> Why avoid MAPE when actual values can be near zero?

   <details><summary>Answer</summary>

   Dividing by a tiny actual value turns a small miss into a huge percentage, which takes over the average.

   </details>

8. <!-- card: id="bb2c19c1" --> Which regression metrics are in the data's own units?

   <details><summary>Answer</summary>

   MAE and RMSE. MSE is in squared units, and $R^2$ and MAPE have no units.

   </details>

## Practice — independent task
<!-- bite: bd7d2d80-eb4d-46e5-8019-80cbeed06f20 -->

Practice question 1 and past question 2 in the [[machine-learning/question-bank|question bank]] each give a table of actual and predicted values. Calculate every metric the question asks for, then write two sentences on what they mean. **Done when** your table has the total of the squared errors and the total of (y − ȳ)², because R² needs both.

## Before moving on
<!-- bite: 37ef4aac-65fe-4600-85e5-0242d61e4f75 -->

MAE is the average size of the error, MSE squares the errors so big ones count more, RMSE brings MSE back to the original units, R² compares the model with always guessing the mean, and MAPE gives the error as a percentage.

**Next:** [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]]. A metric is only honest if it is measured on unseen data. That brings us back to generalizing, overfitting and underfitting.

## About this lesson
<!-- bite: 071c4099-1b38-4e00-a1fc-03ad4dc0e6da -->

**Level:** Intermediate. **Covers:** MAE, MSE, RMSE, R² and MAPE, with four worked examples (all five on one table, the same MAE with different RMSE, the model that always guesses the mean, MAPE near zero). Part 5 of 5 on evaluation metrics. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_eval_examples.py`.
