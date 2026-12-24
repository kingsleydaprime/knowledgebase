---
id: 7ae44777-bf11-4d9a-a3b9-5e0e0e07a896
kind: reference
---

# Machine Learning Question Bank

**The question bank is extra practice questions for the Machine Learning subject, grouped by section, each with a worked solution.**

Use it alongside the quizzes at the end of each lesson and the four mock exams. Each question points to the lesson that teaches the method, and the solution is hidden under **Solution**, so you attempt it first.

**How to use this:** when you finish a section, try its questions closed-book, on paper, with a calculator. Open the solution only after you have an answer, then compare step by step. For timed practice in the SSG 535 format, sit the mock exams: [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-1|Mock Exam 1]] is the real 2025/26 paper and [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-2|Mock Exam 2]] is the real 2024/25 paper.

**Where the questions come from:** the SSG 535 (Introduction to Machine Learning) 2025/26 exam and its two practice questions, labelled with their source; plus new questions written from the lessons, with no label. The six exam questions are here in the section they belong to, and together they make up Mock Exam 1. The 2024/25 paper has its own section near the end, [[machine-learning/question-bank#SSG 535 past paper, 2024/25|SSG 535 past paper, 2024/25]], with its 30 multiple-choice questions and its Section B. It is also Mock Exam 2, and the two practice questions are parts of it.

## 01. Foundations of Machine Learning

The kinds of learning, and the fit, predict and fair-test recipe.

### Fit a line, and beat the baseline

→ [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1]], [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]]

**Four days of data: $x$ = 1, 2, 3, 4 and $y$ = 3, 5, 7, 10. Fit the least-squares line $y = a + bx$, using $b = \frac{\sum(x - \bar x)(y - \bar y)}{\sum(x - \bar x)^2}$ and $a = \bar y - b\bar x$. Predict $y$ at $x = 5$. Then compare the line's mean absolute error on the four days with that of a baseline that always predicts the mean of $y$.**

<details><summary>Solution</summary>

$\bar x = 2.5$, $\bar y = 6.25$.

| $x - \bar x$ | $y - \bar y$ | product | $(x - \bar x)^2$ |
| --- | --- | --- | --- |
| −1.5 | −3.25 | 4.875 | 2.25 |
| −0.5 | −1.25 | 0.625 | 0.25 |
| 0.5 | 0.75 | 0.375 | 0.25 |
| 1.5 | 3.75 | 5.625 | 2.25 |
| | | **11.5** | **5** |

$b = \frac{11.5}{5} = 2.3$ and $a = 6.25 - 2.3 \times 2.5 = 0.5$, so $y = 0.5 + 2.3x$. At $x = 5$: $y = 12$.

**Errors.** The line predicts 2.8, 5.1, 7.4, 9.7: misses of 0.2, 0.1, 0.4, 0.3, so MAE $= 0.25$. The baseline predicts 6.25 every day: misses of 3.25, 1.25, 0.75, 3.75, so MAE $= 2.25$. The line is 9 times better than the baseline. Always compare with a baseline: a model that can't beat "predict the average" has learned nothing.

</details>

### A fair test

→ [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]]

**Why must a model be tested on data it didn't train on? A student standardises the whole dataset, then splits it into training and test sets. What is wrong, and how do pipelines prevent it?**

<details><summary>Solution</summary>

A model tested on its own training data is marked on questions it has seen the answers to. It can score well by memorising, so the test says nothing about new data. The test set stands in for the future.

Standardising first lets the test set leak into training: the mean and standard deviation used to scale the training rows were partly computed from the test rows. The test score comes out a little too good. The fix is to split first, fit the scaler on the training set only, and apply that same scaler to the test set. A pipeline (`make_pipeline(StandardScaler(), model)`) does this automatically, because calling `fit` on it fits every step on the training data only, including inside cross-validation.

</details>

## 02. Python and Data Tools

NumPy arrays and pandas tables.

### NumPy shapes and a pandas group-by

→ [[machine-learning/02-python-and-data-tools/02-numpy-1/index|NumPy]], [[machine-learning/02-python-and-data-tools/04-pandas-1/index|pandas]]

**(a) An array `a` has shape (3, 1) and an array `b` has shape (4,). What is the shape of `a + b`, and why? (b) A table of daily plate sales has the rows (Weekday, 62), (Weekend, 90), (Weekday, 58), (Weekend, 84), (Weekday, 65) in the columns `day_type` and `plates`. What does `df.groupby("day_type")["plates"].mean()` return?**

<details><summary>Solution</summary>

**(a)** Shape **(3, 4)**. Broadcasting lines the shapes up from the right: (3, 1) and (4,) become (3, 1) and (1, 4), and every size-1 dimension is stretched to match the other, giving (3, 4). Each of the 3 values in `a` is added to each of the 4 in `b`.

**(b)** One mean per group: Weekday $\frac{62 + 58 + 65}{3} \approx 61.67$, Weekend $\frac{90 + 84}{2} = 87$. Group-by splits the rows by the column's value, applies the function to each group, and combines the answers into one result.

</details>

## 03. Working with Data

Cleaning, missing values, scaling and splitting the data.

### Filling in a missing age

→ [[machine-learning/03-working-with-data/01-missing-data-and-cleaning|Missing Data and Cleaning]]

**A column of customer ages is 22, 25, 27, (missing), 30, 90. Fill the missing value with the mean of the known values, and then with the median. Which is better here, and why?**

<details><summary>Solution</summary>

Known values: 22, 25, 27, 30, 90. Mean $= \frac{194}{5} = 38.8$. Median (the middle of the sorted five) $= 27$.

The **median** is better. The single 90 pulls the mean up to 38.8, older than four of the five known customers. The median ignores how extreme the outlier is, so 27 is a much more typical age. Use the mean for numeric data without outliers, the median when there are outliers or skew. Also check whether 90 is a real age or a typo, and consider adding an "age was missing" column, because missingness itself can carry information.

</details>

### Standardisation and min–max scaling

→ [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|Feature Engineering and Scaling]]

**A feature has the values 10, 20, 30, 40, 50. Standardise 50, using $z = \frac{x - \mu}{\sigma}$ with $\sigma$ dividing by $n$. Then min–max scale 20 into $[0, 1]$. Which models need scaling, and which don't?**

<details><summary>Solution</summary>

$\mu = 30$. Squared distances: 400, 100, 0, 100, 400, adding to 1000, so $\sigma^2 = 200$ and $\sigma \approx 14.14$. $z = \frac{50 - 30}{14.14} \approx 1.41$: 50 is about 1.4 standard deviations above the mean.

Min–max: $\frac{x - \min}{\max - \min} = \frac{20 - 10}{50 - 10} = 0.25$.

**Need scaling:** anything that uses distances or gradients: KNN, K-means, SVMs, linear and logistic regression with regularisation, neural networks. **Don't:** decision trees and the forests and boosting built from them, because a split like "age < 30" works the same whatever the units.

</details>

### Splitting 2,000 rows

→ [[machine-learning/03-working-with-data/03-train-val-test-splits|Train, Validation and Test Splits]]

**A dataset has 2,000 rows. How many rows go to training, validation and test with a 70/15/15 split, and what is each set for? If the rows are daily sales in date order, how should the split be made?**

<details><summary>Solution</summary>

1,400 for training, 300 for validation, 300 for test.

- **Training:** the model learns from these.
- **Validation:** used to compare models and tune settings (like $k$ in KNN or a tree's depth).
- **Test:** used once, at the very end, for an honest estimate of performance on new data. If you tune on it, it stops being honest.

For time-ordered data, split **by time**: train on the earliest 70% of days, validate on the next 15%, test on the latest 15%. A random split would let the model learn from future days to predict past ones, which can never happen in real use.

</details>

## 04. Probability and Statistics

Averages, spread and Bayes' theorem.

### Mean, variance and Bayes' theorem

→ [[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation and Variance]], [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]]

**(a) Find the mean, variance and standard deviation (dividing by $n$) of 4, 8, 6, 2, 10. (b) A disease affects 2% of people. A test detects it in 90% of people who have it, and wrongly flags 5% of people who don't. A person tests positive. What is the probability they have the disease?**

<details><summary>Solution</summary>

**(a)** Mean $= \frac{30}{5} = 6$. Squared distances from 6: 4, 4, 0, 16, 16, adding to 40. Variance $= \frac{40}{5} = 8$; standard deviation $= \sqrt8 \approx 2.83$.

**(b)** Bayes' theorem:

$$P(D \mid +) = \frac{P(+ \mid D)\,P(D)}{P(+ \mid D)\,P(D) + P(+ \mid \neg D)\,P(\neg D)} = \frac{0.9 \times 0.02}{0.9 \times 0.02 + 0.05 \times 0.98} = \frac{0.018}{0.067} \approx 0.269$$

Only about 27%. The disease is rare, so the 5% false alarms among the 98% healthy people outnumber the true positives. This "base rate" effect is the reason precision matters for rare classes.

</details>

## 05. Model Evaluation

Classification and regression metrics, overfitting and cross-validation.

### Regression metrics: MAPE, R² and RMSE (SSG 535 practice question 1)

→ [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]

**Given the table below, calculate the Mean Absolute Percentage Error (MAPE), R-squared (R²) score and RMSE.**

> **Note:** MAPE is a popular percentage-based metric used to measure forecasting accuracy by calculating the average absolute percentage difference between predicted and actual values.
>
> The formula is below, where N = number of observations, A\_i is the actual value and P\_i is the predicted value.

$$
\text{MAPE} = \frac{1}{N} \sum_{i=1}^{N} \left| \frac{A_i - P_i}{A_i} \right| \times 100\%
$$

| Index | Actual Value (y) | Predicted Value (ŷ) |
| --- | --- | --- |
| 0 | 88 | 77.95 |
| 1 | 78 | 75.54 |
| 2 | 64 | 65.96 |
| 3 | 92 | 87.35 |
| 4 | 57 | 57.40 |
| 5 | 70 | 69.20 |
| 6 | 88 | 88.11 |
| 7 | 68 | 65.86 |
| 8 | 72 | 69.34 |
| 9 | 60 | 59.41 |

<details><summary>Solution</summary>

$$
MAPE = \frac{1}{N} \sum_{i=1}^{N} \left| \frac{y_i - \hat{y}_i}{y_i} \right| \times 100\%
$$

$$
RMSE = \sqrt{\frac{\sum_{i=1}^{N} (y_i - \hat{y}_i)^2}{N}}
$$

$$
R^2 = 1 - \frac{\sum_{i=1}^{N} (y_i - \hat{y}_i)^2}{\sum_{i=1}^{N} (y_i - \bar{y})^2}
$$

First, the mean of the actual values:

$$
\bar{y} = \frac{\sum y}{N} = \frac{737}{10} = 73.7
$$

Now N = 10. We work out each row:

| Index | y | ŷ | \|y − ŷ\| | (y − ŷ)² | \|y − ŷ\| / y | y − ȳ | (y − ȳ)² |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 88 | 77.95 | 10.05 | 101.0025 | 0.11420 | 14.3 | 204.49 |
| 1 | 78 | 75.54 | 2.46 | 6.0516 | 0.03154 | 4.3 | 18.49 |
| 2 | 64 | 65.96 | 1.96 | 3.8416 | 0.03063 | −9.7 | 94.09 |
| 3 | 92 | 87.35 | 4.65 | 21.6225 | 0.05054 | 18.3 | 334.89 |
| 4 | 57 | 57.40 | 0.40 | 0.1600 | 0.00702 | −16.7 | 278.89 |
| 5 | 70 | 69.20 | 0.80 | 0.6400 | 0.01143 | −3.7 | 13.69 |
| 6 | 88 | 88.11 | 0.11 | 0.0121 | 0.00125 | 14.3 | 204.49 |
| 7 | 68 | 65.86 | 2.14 | 4.5796 | 0.03147 | −5.7 | 32.49 |
| 8 | 72 | 69.34 | 2.66 | 7.0756 | 0.03694 | −1.7 | 2.89 |
| 9 | 60 | 59.41 | 0.59 | 0.3481 | 0.00983 | −13.7 | 187.69 |
| **Total** | **737** |  |  | **145.3336** | **0.32485** |  | **1372.1** |

Then:

$$
\text{MAPE} = \frac{0.32485}{10} \times 100\% \approx 3.25\%
$$

$$
R^2 = 1 - \frac{145.3336}{1372.1} = 0.8941
$$

$$
\text{RMSE} = \sqrt{\frac{145.3336}{10}} = 3.8123
$$

</details>

### Choosing a model by its metrics (SSG 535 practice question 2)

→ [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]] and [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|Evaluation Metrics 4]]

**A data scientist is evaluating different binary classification models. A false positive result is 10 times more expensive (from a business perspective) than a false negative result. The models should be evaluated based on the following criteria:**

1. Must have a recall rate of at least 60%
2. Must have a false positive rate (FPR) of 20% or less
3. Must minimize business costs

After creating each binary classification model, the data scientist generates the corresponding confusion matrix. Assuming we have 10,000 total instances in our dataset, calculate the precision, recall, and F1-score.

<details><summary>Solution</summary>

Since the specific counts are not given, let us assume a balanced dataset (5,000 positives, 5,000 negatives) and use the minimum requirements to see what the scores would look like.

**Recall rate (True Positive Rate) ≥ 60%**

Total Positives (P) = 5,000 and Recall must be at least 60%:

$$
\text{TP} = 5{,}000 \times 0.60 = 3{,}000
$$

$$
\text{FN} = 5{,}000 - 3{,}000 = 2{,}000
$$

**Calculate FP and TN (using FPR ≤ 20%)**

Total Negatives (N) = 5,000 and FPR must be 20% or less:

$$
\text{FP} = 5{,}000 \times 0.20 = 1{,}000
$$

$$
\text{TN} = 5{,}000 - 1{,}000 = 4{,}000
$$

**Then the scores:**

$$
\text{Precision} = \frac{TP}{TP + FP} = \frac{3{,}000}{3{,}000 + 1{,}000} = 0.75
$$

$$
\text{Recall} = 0.60
$$

$$
\text{F1-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} = 2 \times \frac{0.75 \times 0.60}{0.75 + 0.60} = 0.667
$$

</details>

### Question 2: Sales forecast error metrics (SSG 535, 2025/26)

→ [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]

A company recorded its actual monthly sales, and a model forecast them:

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Actual | 120 | 135 | 150 | 160 | 170 | 165 | 180 | 175 | 190 | 200 |
| Forecast | 115 | 140 | 148 | 155 | 172 | 160 | 178 | 180 | 185 | 205 |

Calculate **a)** the Mean Squared Error (MSE), **b)** the Root Mean Squared Error (RMSE), **c)** the Mean Absolute Error (MAE) and **d)** the R² score. Then interpret the results and give recommendations.

<details><summary>Solution</summary>

**Step 1: Work out the error for each month.** Error = Actual − Forecast.

| Month | Actual | Forecast | Error | Absolute Error | Squared Error |
| --- | --- | --- | --- | --- | --- |
| Jan | 120 | 115 | 5 | 5 | 25 |
| Feb | 135 | 140 | −5 | 5 | 25 |
| Mar | 150 | 148 | 2 | 2 | 4 |
| Apr | 160 | 155 | 5 | 5 | 25 |
| May | 170 | 172 | −2 | 2 | 4 |
| Jun | 165 | 160 | 5 | 5 | 25 |
| Jul | 180 | 178 | 2 | 2 | 4 |
| Aug | 175 | 180 | −5 | 5 | 25 |
| Sep | 190 | 185 | 5 | 5 | 25 |
| Oct | 200 | 205 | −5 | 5 | 25 |
| **Total** |  |  | **7** | **41** | **187** |

There are n = 10 months.

**a) Mean Squared Error (MSE)**

$$
\text{MSE} = \frac{\text{sum of squared errors}}{n} = \frac{187}{10} = 18.7
$$

**b) Root Mean Squared Error (RMSE)**

$$
\text{RMSE} = \sqrt{18.7} = 4.32
$$

**c) Mean Absolute Error (MAE)**

$$
\text{MAE} = \frac{\text{sum of absolute errors}}{n} = \frac{41}{10} = 4.1
$$

**d) R-Square (R²) Score**

R² compares our model's errors with the errors we would make if we just guessed the average every time.

Mean of actual sales:

$$
\bar{y} = \frac{1645}{10} = 164.5
$$

Total variation:

$$
SS_{tot} = \sum (\text{Actual} - 164.5)^2
$$

$$
SS_{tot} = 1980.25 + 870.25 + 210.25 + 20.25 + 30.25 + 0.25 + 240.25 + 110.25 + 650.25 + 1260.25 = 5372.5
$$

Unexplained variation (the sum of squared errors):

$$
SS_{res} = \sum (\text{Actual} - \text{Forecast})^2 = 187
$$

$$
R^2 = 1 - \frac{SS_{res}}{SS_{tot}} = 1 - \frac{187}{5372.5} = 1 - 0.0348 = 0.965
$$

**Interpretation**

- On average the forecast is off by about 4.1 units (MAE). Monthly sales are between 120 and 200 units, so that is only about 2.5% of the average sales of 164.5. This is a small error.
- RMSE (4.32) is only a little higher than MAE (4.1). RMSE punishes big errors more than MAE does, so the two being close tells us there are no big, sudden misses. The errors are all small and about the same size (never more than 5).
- R² of 0.965 means the model explains about 96.5% of how sales go up and down from month to month. That is very good.
- The errors do not lean strongly one way. Six months were under-forecast (actual higher than forecast) and four were over-forecast, with the total error only 7 (an average of 0.7 per month).

**Recommendations**

- The model is reliable enough to use for planning. Keep using it.
- Keep checking the errors every month. If MAE starts growing or one error suddenly becomes large, retrain the model with newer data.
- Add a small safety stock, around 5 units, since the forecast can miss by about that much in either direction.
- To improve it further, look at the months with the biggest misses (Jan, Feb, Apr, Jun, Aug, Sep and Oct, all off by 5) and check whether something like promotions or holidays explains them.

</details>

### Question 3: Confusion matrix for 100 patients (SSG 535, 2025/26)

→ [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]]

The test set has 100 patients. In reality, 30 have the condition and 70 are healthy. The model predicts that 40 have the condition and 60 are healthy. Build the confusion matrix, calculate accuracy, precision, recall, F1-score and specificity, interpret them and make recommendations.

<details><summary>Solution</summary>

**A note before we start.** The question gives only the totals (how many are actually sick and how many were predicted sick). It does not say how many of the 40 predicted-sick patients were really sick. That number is the True Positives (TP), and we need it to fill the matrix. So I have **assumed TP = 25**. The method is exactly the same, only the numbers change. The general rules below show how everything follows from TP.

Predicted sick but actually healthy:

$$
\text{FP} = 40 - \text{TP}
$$

Actually sick but predicted healthy:

$$
\text{FN} = 30 - \text{TP}
$$

Actually healthy and predicted healthy:

$$
\text{TN} = 70 - \text{FP}
$$

With TP = 25:

$$
\text{FP} = 40 - 25 = 15 \qquad \text{FN} = 30 - 25 = 5 \qquad \text{TN} = 70 - 15 = 55
$$

**Confusion matrix**

|  | Predicted: Has condition | Predicted: Healthy | Total |
| --- | --- | --- | --- |
| **Actual: Has condition** | TP = 25 | FN = 5 | 30 |
| **Actual: Healthy** | FP = 15 | TN = 55 | 70 |
| **Total** | 40 | 60 | 100 |

Check: the rows add to 30 and 70, and the columns add to 40 and 60, which matches the question.

**Metrics**

$$
\text{Accuracy} = \frac{\text{TP} + \text{TN}}{\text{total}} = \frac{25 + 55}{100} = 0.80 = 80\%
$$

$$
\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}} = \frac{25}{40} = 0.625 = 62.5\%
$$

$$
\text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}} = \frac{25}{30} = 0.833 = 83.3\%
$$

$$
\text{F1-score} = 2 \times \frac{0.625 \times 0.833}{0.625 + 0.833} = 0.714
$$

$$
\text{Specificity} = \frac{\text{TN}}{\text{TN} + \text{FP}} = \frac{55}{70} = 0.786 = 78.6\%
$$

**Interpretation**

- The model is right 80% of the time overall, but accuracy alone can hide problems because 70% of the patients are healthy anyway.
- Recall is 83.3%. The model finds 25 of the 30 sick patients, so it misses 5 sick people. In medicine this is the most dangerous error, because a sick person is told they are fine.
- Precision is 62.5%. Out of every 8 patients the model flags, about 3 are actually healthy. These are false alarms.
- Specificity is 78.6%. The model correctly clears about 79% of the healthy patients, and wrongly flags the other 21%.

**Recommendations**

- For a medical test, missing a sick patient costs more than a false alarm, so the priority is to push recall higher (fewer false negatives), even if precision drops a little.
- Treat a positive result as a reason for a second, more accurate test, not as a final diagnosis. This handles the false alarms.
- Improve the model with more data or better features, and check the metrics again on new patients.

</details>

### Question 6: Overfitting and a decision tree workflow (SSG 535, 2025/26)

→ [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting]] and [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]]

**a)** Model A has 98% training accuracy and 60% test accuracy. Model B has 85% training accuracy and 82% test accuracy. Compare them and say which is better.

**b)** Describe a workflow for predicting student academic performance with a decision tree: i) data preprocessing, ii) model selection, iii) evaluation method.

<details><summary>Solution</summary>

**a) Comparing Model A and Model B.** (See [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting]].)

| Model | Training Accuracy | Test Accuracy | Gap |
| --- | --- | --- | --- |
| Model A | 98% | 60% | 38% |
| Model B | 85% | 82% | 3% |

- **Model A** is almost perfect on the data it learned from (98%) but poor on new data (60%). This big gap means it has memorized the training data, including its noise, instead of learning the real pattern. This is **overfitting**. It is too complex, and it will not do well on new students.
- **Model B** scores a little lower on training data (85%) but almost the same on test data (82%). The small gap means it learned the real pattern and carries it over to data it has never seen. It **generalizes** well.

**Which is better:** **Model B**. What we care about is how the model performs on new students, which is what the test accuracy measures. Model B's 82% beats Model A's 60%, even though Model A looks better on the training data.

To fix Model A we could use a simpler model, get more training data, remove unneeded features, use cross-validation, or add regularization (or pruning, if it is a decision tree).

**b) Workflow for predicting student academic performance with a decision tree.** (See [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]] and [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]].)

**i) Data preprocessing**

- Collect the data: each student is a row, with features like study hours, attendance rate and previous GPA, and the label (pass or fail).
- Clean it: remove duplicates, fix wrong values (for example attendance above 100%), and handle missing values by filling them in (for example with the average) or removing the rows.
- Encode any text categories as numbers if needed. Decision trees do not need feature scaling, so no scaling is required.
- Split the data into a training set and a test set (for example 80% and 20%), so we can check the model on students it has not seen.

**ii) Model selection**

- Use a decision tree classifier, since the output is a class (pass or fail). It is easy to explain: each path from the root to a leaf is a clear rule, such as "if attendance is high and study hours are above a value, then pass".
- It chooses the best attribute at each step using information gain (entropy) or Gini impurity, as in our earlier examples.
- To stop overfitting, limit the tree with pre-pruning (a maximum depth or a minimum number of samples in a node) or prune it after it is built (post-pruning). Choose these settings using cross-validation.

**iii) Evaluation method**

- Train on the training set and test on the test set. Use k-fold cross-validation to get a more reliable score.
- Build a confusion matrix and calculate accuracy, precision, recall and F1-score. Recall for the "fail" class is especially useful, because we want to catch students who are at risk.
- Compare training and test accuracy. If training is much higher than test, the tree is overfitting (as with Model A) and needs more pruning.

</details>

### Metrics from counts

→ [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]]

**A loan-default model is tested on 200 customers: 40 true positives, 10 false positives, 20 false negatives and 130 true negatives. Find the accuracy, precision, recall and F1-score. Which number should the bank worry about, and why?**

<details><summary>Solution</summary>

- Accuracy $= \frac{40 + 130}{200} = 0.85$.
- Precision $= \frac{40}{40 + 10} = 0.80$: of customers flagged as defaulters, 80% really were.
- Recall $= \frac{40}{40 + 20} \approx 0.667$: the model caught two thirds of the real defaulters.
- F1 $= \frac{2 \times 0.8 \times 0.667}{0.8 + 0.667} \approx 0.727$.

**Recall** is the worry: 20 of 60 defaulters (a third) got loans the model said were safe, and each one costs the bank the loan. Lowering the decision threshold would catch more of them, at the cost of more false alarms (lower precision).

</details>

### When accuracy lies

→ [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]]

**In a test set of 1,000 patients, 10 are sick. A model predicts "healthy" for everyone. What are its accuracy and its recall for the sick class? What should be reported instead of accuracy?**

<details><summary>Solution</summary>

Accuracy $= \frac{990}{1000} = 99\%$, yet the model is useless: recall for the sick class is $\frac{0}{10} = 0$. It never finds a single sick patient.

On imbalanced data, report precision, recall and F1 for the rare class (or the confusion matrix itself), and perhaps the ROC AUC or Cohen's kappa. Always compare with the "predict the majority class" baseline, which here already scores 99%.

</details>

### Five folds of 1,000 rows

→ [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]]

**A dataset of 1,000 rows is used for 5-fold cross-validation. How many rows are in each test fold and each training set, how many models are trained, and what is reported at the end?**

<details><summary>Solution</summary>

Each fold has $1000 \div 5 = 200$ rows. Each round trains on the other 4 folds (800 rows) and tests on the one left out (200). That's 5 rounds, so **5 models** are trained, and every row is tested exactly once. Report the mean of the 5 test scores, with their standard deviation to show how stable the model is. Then retrain one final model on all 1,000 rows.

</details>

## 06. Classical Machine Learning

KNN, decision trees, naive Bayes, linear models, kernel machines, clustering and ILP.

### Question 1: Decision tree (SSG 535, 2025/26)

→ [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]] and [[machine-learning/06-classical-ml/10-decision-trees-2|Decision Trees 2]], [[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]], [[machine-learning/06-classical-ml/12-decision-trees-4|Decision Trees 4]], [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]]

**a)** Evaluate decision trees. *(2 marks)*

**b)** Using the table below, find the best attribute for the root node and build the decision tree. *(13 marks)*

| Day | Age | Income | Student | Credit Rating | Buy Laptop |
| --- | --- | --- | --- | --- | --- |
| 1 | Youth | High | No | Fair | No |
| 2 | Youth | High | No | Excellent | No |
| 3 | Middle | High | No | Fair | Yes |
| 4 | Senior | Medium | No | Fair | Yes |
| 5 | Senior | Low | Yes | Fair | Yes |
| 6 | Senior | Low | Yes | Excellent | No |
| 7 | Middle | Low | Yes | Excellent | Yes |
| 8 | Youth | Medium | No | Fair | No |
| 9 | Youth | Low | Yes | Fair | Yes |
| 10 | Senior | Medium | Yes | Fair | Yes |

*The table was rebuilt from the day lists in the worked solution, because the original table was not kept. Check it against the original paper if you have it.*

<details><summary>Solution</summary>

**a) Evaluate decision trees (2 marks).**

A decision tree is a supervised learning method that makes a decision by asking a chain of if/else questions about the data. It has a root node, branches, internal nodes and leaf nodes. Each internal node tests one attribute, each branch is one answer to that test, and each leaf gives the final result. It can be used for classification and regression. Its strengths are that it is easy to understand and to draw, and it needs little data preparation. Its weaknesses are that it overfits easily if it grows too deep (pruning helps) and a small change in the data can change the whole tree. (See [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]] and [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]].)

**b) Find the best attribute for the root node and build the tree (13 marks).**

The table has 10 days. The target is Buy Laptop. Yes appears 6 times (days 3, 4, 5, 7, 9, 10) and No appears 4 times (days 1, 2, 6, 8). We use entropy and information gain, the same way we did in the Play Tennis example.

**Step 1: Entropy of the whole data.**

Entropy of the whole data:

$$
\text{Entropy}(S) = -\frac{6}{10}\log_2\frac{6}{10} - \frac{4}{10}\log_2\frac{4}{10} = 0.44218 + 0.52877 = 0.97095
$$

**Step 2: Information gain for each attribute.**

**Age**

- Youth (days 1, 2, 8, 9): 1 Yes, 3 No. Entropy = 0.81128
- Middle (days 3, 7): 2 Yes, 0 No. Entropy = 0 (pure)
- Senior (days 4, 5, 6, 10): 3 Yes, 1 No. Entropy = 0.81128

$$
\text{Weighted entropy} = \frac{4}{10}(0.81128) + \frac{2}{10}(0) + \frac{4}{10}(0.81128) = 0.64902
$$

$$
\text{Gain}(\text{Age}) = 0.97095 - 0.64902 = 0.32193
$$

**Income**

- High (days 1, 2, 3): 1 Yes, 2 No. Entropy = 0.91830
- Medium (days 4, 8, 10): 2 Yes, 1 No. Entropy = 0.91830
- Low (days 5, 6, 7, 9): 3 Yes, 1 No. Entropy = 0.81128

$$
\text{Weighted entropy} = \frac{3}{10}(0.91830) + \frac{3}{10}(0.91830) + \frac{4}{10}(0.81128) = 0.87549
$$

$$
\text{Gain}(\text{Income}) = 0.97095 - 0.87549 = 0.09546
$$

**Student**

- No (days 1, 2, 3, 4, 8): 2 Yes, 3 No. Entropy = 0.97095
- Yes (days 5, 6, 7, 9, 10): 4 Yes, 1 No. Entropy = 0.72193

$$
\text{Weighted entropy} = \frac{5}{10}(0.97095) + \frac{5}{10}(0.72193) = 0.84644
$$

$$
\text{Gain}(\text{Student}) = 0.97095 - 0.84644 = 0.12451
$$

**Credit Rating**

- Fair (days 1, 3, 4, 5, 8, 9, 10): 5 Yes, 2 No. Entropy = 0.86312
- Excellent (days 2, 6, 7): 1 Yes, 2 No. Entropy = 0.91830

$$
\text{Weighted entropy} = \frac{7}{10}(0.86312) + \frac{3}{10}(0.91830) = 0.87967
$$

$$
\text{Gain}(\text{Credit Rating}) = 0.97095 - 0.87967 = 0.09128
$$

**Step 3: Pick the root.**

| Attribute | Information Gain |
| --- | --- |
| Age | 0.32193 |
| Student | 0.12451 |
| Income | 0.09546 |
| Credit Rating | 0.09128 |

Age has the highest gain, so **Age is the best attribute for the root node.**

**Step 4: Grow each branch.**

- **Middle:** both days (3 and 7) are Yes. This branch is pure, so it becomes a leaf: **Yes**.
- **Youth** (days 1, 2, 8, 9: No, No, No, Yes): we test the remaining attributes on these 4 days. Student splits them perfectly: Student = No gives days 1, 2, 8, which are all No, and Student = Yes gives day 9, which is Yes. So the Youth branch uses **Student**. (Income would also split them perfectly, so it ties with Student. We choose Student because it has only two branches, which gives a simpler tree.)
- **Senior** (days 4, 5, 6, 10: Yes, Yes, No, Yes): Credit Rating splits them perfectly: Fair gives days 4, 5, 10, which are all Yes, and Excellent gives day 6, which is No. Student and Income do not split them cleanly, so the Senior branch uses **Credit Rating**.

**Final decision tree:**

- **Age = Youth** → test Student
  - Student = No → **No**
  - Student = Yes → **Yes**
- **Age = Middle** → **Yes**
- **Age = Senior** → test Credit Rating
  - Credit Rating = Fair → **Yes**
  - Credit Rating = Excellent → **No**

All 10 days are classified correctly by this tree, because every leaf is pure.

![The Buy Laptop decision tree: Age at the root; Youth goes to Student (No gives No, Yes gives Yes); Middle gives Yes; Senior goes to Credit Rating (Excellent gives No, Fair gives Yes).](images/paper-ml-laptop-tree.svg)

**What to check in your drawing:**

1. **Age** is the root, with three branches: Youth, Middle, Senior.
2. **Middle** goes straight to a **Yes** leaf.
3. **Youth** tests **Student**: No → No, Yes → Yes. (Income instead of Student also earns the marks: it splits these four days perfectly too.)
4. **Senior** tests **Credit Rating**: Fair → Yes, Excellent → No.
5. Every branch is labelled with its value, and every leaf says Yes or No.

</details>

### Question 4: Instance-based learning and kernel machines (SSG 535, 2025/26)

→ [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]] and [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]]

**a)** A company wants to use instance-based learning to predict customer purchase behaviour. Explain how it differs from model-based learning, give its advantages, and discuss its limitations on a large customer dataset in terms of memory usage, computation time and prediction accuracy.

**b)** For complex non-linear data, compare a linear classifier with a kernel-based model (SVM). Discuss the advantages and the limitations of kernel machines in terms of computational complexity, overfitting, interpretability and scalability.

<details><summary>Solution</summary>

**a) Instance-based learning for predicting customer purchase behaviour.** (See [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]] and [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].)

**How it differs from model-based learning.**

- A model-based method (like a decision tree or linear model) uses the training data to build a model, a small set of rules or numbers. After training, it can throw the data away and predict using only the model.
- An instance-based method (like k-NN) does not build a model. It simply stores the training data. When a new customer comes, it looks for the k most similar customers in the stored data (using a distance like Euclidean distance) and predicts from them: the majority class for classification, or the average for regression. This is why it is called a lazy learner: it does no work at training time and does all the work at prediction time.

**Advantages**

- Very simple to understand and to set up. There is almost no training.
- It makes no assumption about the shape of the data, so it can handle complex, non-linear patterns.
- New customer data can be added easily, with no need to retrain.

**Limitations on a large customer dataset**

- **Memory usage:** it must keep the whole dataset. With millions of customers this takes a lot of storage.
- **Computation time:** every prediction needs a distance calculation to every stored customer, so predictions become slow as the data grows. This is the opposite of model-based methods, which are slow to train but fast to predict.
- **Prediction accuracy:** it depends heavily on the scaling of features (a feature like income in thousands can drown out a feature like age) and on the choice of k. Irrelevant features and noisy data hurt it. It also struggles when there are many features, because distances become less meaningful.

**Ways to reduce the problems:** scale the features, remove useless features, choose k with cross-validation, and use faster search structures or a smaller sample of representative customers.

**b) Linear classifier or kernel-based model (SVM) for complex non-linear data.** (See [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].)

A linear classifier separates the classes with a straight line (or flat plane). A kernel machine such as an SVM uses a kernel function to work as if the data were moved into a higher-dimensional space where a clean separation exists, without actually calculating the new coordinates (the kernel trick). Common kernels are linear, polynomial and RBF.

**Advantages of kernel machines**

- They can capture complex, non-linear relationships that a linear classifier cannot, such as the handwritten digits example.
- They work well in high-dimensional data, and the kernel trick keeps the calculation efficient.
- The SVM looks for the best separating boundary (the optimal hyperplane with the widest margin), which helps it generalize well.

**Limitations**

- **Computational complexity:** training gets slow as the data grows, because the method compares data points with each other. It is heavy on very large datasets.
- **Overfitting:** a very flexible kernel (for example an RBF kernel with the wrong settings) can fit the noise in the training data. The kernel type and its settings must be chosen carefully, usually with cross-validation.
- **Interpretability:** a linear classifier is easy to explain, since each feature has a clear weight. A kernel model is much harder to explain, since the decision boundary lives in a space we cannot see.
- **Scalability:** memory and training time grow quickly with the number of samples, so it does not scale well to very large datasets.

**Conclusion:** if the data is truly complex and non-linear and the dataset is small to medium, use the kernel-based SVM. If the dataset is very large, or we need an easy explanation, start with the linear classifier and move to a kernel model only if the linear one performs badly.

</details>

### Question 5: Clustering and ILP (SSG 535, 2025/26)

→ [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]], [[machine-learning/06-classical-ml/29-clustering-3|Clustering 3]] and [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]]

**a)** A telecommunications company wants to segment its customers. The features are monthly call duration, data usage, number of SMS messages and monthly billing amount.

- i) Explain how clustering helps the company.
- ii) Discuss the suitability of K-Means and hierarchical clustering for this problem.
- iii) Design a clustering approach: data preprocessing, algorithm selection, and evaluation of cluster quality.

**b)** Background knowledge: `mother(mary, john)`, `mother(mary, anna)`, `father(paul, john)`, `father(paul, anna)`, with the rules `parent(X, Y) :- mother(X, Y).` and `parent(X, Y) :- father(X, Y).` Positive examples: `sibling(john, anna)`, `sibling(anna, john)`. Negative example: `sibling(john, john)`. Induce a rule for `sibling(X, Y)`.

<details><summary>Solution</summary>

**a) Customer segmentation for a telecommunications company.** The features are monthly call duration, data usage, number of SMS messages and monthly billing amount. (See [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]] and [[machine-learning/06-classical-ml/29-clustering-3|Clustering 3]].)

**i) How clustering helps the company.**

Clustering is unsupervised learning, so we do not need any labels. We give the algorithm the usage data and it groups customers who behave alike. The company can then study each group and learn who its customers really are. For example, it might find:

- heavy data users who barely call (young people who stream a lot),
- heavy callers with high bills (business users),
- low-usage customers with small bills (likely to leave, or on cheap plans).

With these groups the company can design different marketing for each: a big data bundle for the first group, a loyalty or call package for the second, and a discount to keep the third. It also helps to spot customers who might leave and to price plans better. The result is better targeted offers and less wasted advertising.

**ii) Suitability of K-Means and Hierarchical Clustering.**

- **K-Means:** it assigns each customer to the nearest centroid and recalculates the centroids until they stop changing. It is fast and scales well to many customers. It suits this problem because the features are numbers. Its weaknesses are that we must choose the number of clusters (k) before we start, it can be thrown off by outliers (a few customers with extremely high usage), and it works best when groups are roughly round and similar in size.
- **Hierarchical clustering (agglomerative):** it starts with each customer as its own cluster and keeps merging the closest clusters, and the result is shown in a dendrogram. We do not have to decide the number of clusters first, because we can look at the dendrogram and cut where it makes sense. It is good for seeing how groups are related. Its weakness is that it is slow and uses a lot of memory on a very large customer base, and it has no predict method for new customers.
- **Verdict:** a telecom company usually has a very large number of customers, so K-Means is the more practical choice. Hierarchical clustering is better used on a small sample to get a feel for how many groups there are, and that number can then be used as k in K-Means.

**iii) Design of a clustering approach.**

1. **Data preprocessing:** remove duplicates and fill or remove missing values. Check for outliers and decide whether to cap or remove them. Scale all four features to the same range (for example standardization), because billing amount and data usage are on very different scales, and distance-based clustering would otherwise be dominated by the biggest numbers. Remove features that carry the same information twice if they are strongly related.
2. **Algorithm selection:** use K-Means as the main method. Choose k using the elbow method (plot the total within-cluster distance for different k and pick the point where it stops dropping quickly), and optionally confirm with a dendrogram from hierarchical clustering on a sample.
3. **Evaluation of cluster quality:** use the silhouette score, which measures how close each customer is to its own cluster compared with the nearest other cluster (closer to 1 is better). Also check that clusters are stable when run again with different starting centroids or a different sample. Finally, check that the groups make business sense: look at the average values of each group and see if each one can be described and used by the marketing team.

**b) ILP: finding a rule for sibling(X, Y).** (See [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].)

**What we know.** The background knowledge says that mary is the mother of john and anna, and paul is the father of john and anna. The two rules say that a mother or a father is a parent. So from the background, parent(mary, john), parent(mary, anna), parent(paul, john) and parent(paul, anna) are all true.

**What we want.** A rule for sibling that is true for the positive examples sibling(john, anna) and sibling(anna, john), and false for the negative example sibling(john, john).

**Reasoning.** John and anna are siblings because they share a parent. Take Z = mary: parent(mary, john) and parent(mary, anna) are both true. This covers both positive examples (in the second one, X = anna and Y = john). But if we only write "X and Y share a parent", then sibling(john, john) would also be true, since mary is a parent of john on both sides. That breaks the negative example. So we must add the condition that X and Y are different people.

**Induced rule:**

`sibling(X, Y) :- parent(Z, X), parent(Z, Y), X \= Y.`

In words: X is a sibling of Y if some person Z is a parent of both of them, and X and Y are not the same person.

**Check.** sibling(john, anna) is true (Z = mary, john is not anna). sibling(anna, john) is true. sibling(john, john) is false because of X = Y, so the negative example is not covered. The rule covers all positives and no negatives.

</details>

### KNN regression and Bayes on one word

→ [[machine-learning/06-classical-ml/04-k-nearest-neighbours-3|K-Nearest Neighbours 3]], [[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes 1]]

**(a) A KNN regressor with $k = 3$ finds a new house's three nearest neighbours, which sold for ₦120m, ₦150m and ₦135m. What does it predict? (b) 40% of emails are spam. The word "free" appears in 50% of spam emails and 5% of other emails. An email contains "free". What is the probability it is spam?**

<details><summary>Solution</summary>

**(a)** The average of the neighbours: $\frac{120 + 150 + 135}{3} = $ ₦135m. KNN regression predicts a number by averaging; KNN classification takes a vote.

**(b)** Bayes' theorem:

$$P(\text{spam} \mid \text{free}) = \frac{0.5 \times 0.4}{0.5 \times 0.4 + 0.05 \times 0.6} = \frac{0.20}{0.23} \approx 0.87$$

Seeing "free" raises the chance of spam from 40% to about 87%. Naive Bayes does this for every word at once, multiplying their likelihoods.

</details>

### Information gain of one split

→ [[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]]

**A node has 8 Yes and 4 No examples. A split sends 6 Yes and 0 No to the left and 2 Yes and 4 No to the right. Find the entropy of the node, of each child, and the information gain of the split.**

<details><summary>Solution</summary>

- Node: $-\tfrac{8}{12}\log_2\tfrac{8}{12} - \tfrac{4}{12}\log_2\tfrac{4}{12} \approx 0.9183$.
- Left (6 Yes, 0 No): pure, entropy 0.
- Right (2 Yes, 4 No): the same proportions as the node, one third and two thirds, so entropy $\approx 0.9183$.
- Weighted child entropy: $\tfrac{6}{12} \times 0 + \tfrac{6}{12} \times 0.9183 \approx 0.4591$.
- Gain: $0.9183 - 0.4591 \approx 0.4591$.

The split halves the uncertainty: half the examples end up in a pure leaf.

</details>

### A linear model's prediction

→ [[machine-learning/06-classical-ml/23-linear-models-1|Linear Models 1]]

**A linear regression model learned $\hat y = 10 + 3x_1 - 2x_2$. Predict $\hat y$ for $x_1 = 4$, $x_2 = 5$, and say what the weight $-2$ means.**

<details><summary>Solution</summary>

$\hat y = 10 + 3 \times 4 - 2 \times 5 = 12$.

The weight $-2$ means that each extra unit of $x_2$ lowers the prediction by 2, with $x_1$ held the same. The 10 is the starting value (the intercept), the prediction when both features are 0. This is why linear models are easy to explain: each weight is one feature's effect.

</details>

## 07. Linear Algebra, Calculus and Optimisation

Dot products, matrices and gradient descent.

### A dot product and a matrix times a vector

→ [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/03-dot-product|The Dot Product]], [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/04-matrix-multiplication|Matrix Multiplication]]

**A model's weights are $w = (2, -1, 3)$ and an input is $x = (1, 4, 2)$. Find $w \cdot x$. Then multiply the matrix $\begin{pmatrix}1&2\\3&4\end{pmatrix}$ by the vector $(5, 6)$. Why is the dot product everywhere in machine learning?**

<details><summary>Solution</summary>

$w \cdot x = 2 \times 1 + (-1) \times 4 + 3 \times 2 = 2 - 4 + 6 = 4$.

Each row of the matrix is dotted with the vector: $(1 \times 5 + 2 \times 6,\ 3 \times 5 + 4 \times 6) = (17, 39)$.

It's everywhere because a weighted sum is a dot product: a linear model's prediction, one neuron's input, attention scores between words, and the similarity of two embeddings are all dot products. A layer of neurons is a matrix times a vector: one dot product per row.

</details>

### Gradient descent by hand

→ [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimization]], [[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/01-derivatives|Derivatives]]

**Run gradient descent on the loss $L(w) = (w - 3)^2$, starting at $w = 0$, with the update $w \leftarrow w - \eta \, \frac{dL}{dw}$. Do three steps with learning rate $\eta = 0.25$, then four steps with $\eta = 1.0$. What does each run show?**

<details><summary>Solution</summary>

The derivative is $\frac{dL}{dw} = 2(w - 3)$.

**$\eta = 0.25$:**

1. $w = 0$: gradient $-6$, so $w = 0 - 0.25 \times (-6) = 1.5$.
2. $w = 1.5$: gradient $-3$, so $w = 2.25$.
3. $w = 2.25$: gradient $-1.5$, so $w = 2.625$.

Each step goes halfway to the minimum at $w = 3$: steady progress, with the steps shrinking as the slope flattens.

**$\eta = 1.0$:** $w = 0 \to 6 \to 0 \to 6 \to 0$. Each step jumps right over the minimum to the same height on the other side, so it bounces for ever and never arrives. A learning rate that is too big overshoots; a bit bigger still and it would diverge.

</details>

## 08. Deep Learning

Neurons, layers and the training loop.

### One neuron and a small network

→ [[machine-learning/08-deep-learning/04-neural-network-fundamentals-1|Neural Network Fundamentals 1]] and [[machine-learning/08-deep-learning/05-neural-network-fundamentals-2|Neural Network Fundamentals 2]]

**(a) A neuron has weights $(0.5, 1, -0.5)$ and bias 1. Its input is $(2, -1, 3)$. Find its weighted sum $z$, and its output with a ReLU activation and with a sigmoid, $\sigma(z) = \frac{1}{1 + e^{-z}}$. (b) A fully connected network has 4 inputs, one hidden layer of 8 neurons and 3 outputs. How many weights and biases does it have?**

<details><summary>Solution</summary>

**(a)** $z = 0.5 \times 2 + 1 \times (-1) + (-0.5) \times 3 + 1 = 1 - 1 - 1.5 + 1 = -0.5$. ReLU: $\max(0, -0.5) = 0$, so the neuron is silent. Sigmoid: $\frac{1}{1 + e^{0.5}} \approx 0.378$.

**(b)** Each layer has (inputs × neurons) weights plus one bias per neuron. Input to hidden: $4 \times 8 + 8 = 40$. Hidden to output: $8 \times 3 + 3 = 27$. Total **67** parameters, all learned by gradient descent with backpropagation.

</details>

### Training a network

→ [[machine-learning/08-deep-learning/07-training-loop-in-pytorch|The Training Loop in PyTorch]]

**List the steps of one training iteration of a neural network, and say what an epoch is.**

<details><summary>Solution</summary>

1. **Forward pass:** feed a batch of inputs through the network to get predictions.
2. **Loss:** compare the predictions with the true answers (for example MSE for numbers, cross-entropy for classes).
3. **Backward pass:** backpropagation computes the gradient of the loss with respect to every weight, using the chain rule.
4. **Update:** the optimiser moves every weight a small step against its gradient (gradient descent, or a variant such as Adam).
5. **Reset** the gradients before the next batch (`optimizer.zero_grad()` in PyTorch).

An **epoch** is one full pass through the whole training set. Training runs for many epochs, while the validation loss is watched to catch overfitting.

</details>

## 09. Computer Vision

Convolutional networks and transfer learning.

### The size of a convolutional layer

→ [[machine-learning/09-computer-vision/01-cnns|CNNs]], [[machine-learning/09-computer-vision/03-transfer-learning|Transfer Learning]]

**A convolutional layer applies 16 filters of size $3 \times 3$ to a colour image (3 channels). Each filter has one weight per position per channel, plus one bias. How many parameters does the layer have? Why does a convolutional layer need so many fewer weights than a fully connected one, and why does transfer learning help when you have only a few hundred photos?**

<details><summary>Solution</summary>

Each filter: $3 \times 3 \times 3 = 27$ weights plus 1 bias, so 28. Sixteen filters: $16 \times 28 = 448$ parameters (the same as $3 \times 3 \times 3 \times 16 + 16$).

A fully connected layer would connect every pixel to every neuron: for a $224 \times 224 \times 3$ image that is over 150,000 weights per neuron. A convolution slides the same small filter over the whole image (weight sharing), so it needs only the filter's weights, and it finds a pattern wherever it appears.

**Transfer learning:** start from a network already trained on millions of images, whose early layers already detect edges, textures and shapes. Freeze most of it and train only a new final layer on your few hundred photos. The model reuses general vision knowledge instead of learning it from too little data.

</details>

## 10. Sequence Models and NLP

Embeddings and attention.

### Cosine similarity and attention weights

→ [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|NLP and Embeddings]], [[machine-learning/10-sequence-models-and-nlp/03-transformers-and-attention|Transformers and Attention]]

**(a) Two word embeddings are $(1, 2, 2)$ and $(2, 1, 2)$. Find their cosine similarity, $\frac{a \cdot b}{|a||b|}$. (b) A word's attention scores against three words are 2, 1 and 0. Turn them into attention weights with softmax, $\frac{e^{s_i}}{\sum_j e^{s_j}}$.**

<details><summary>Solution</summary>

**(a)** $a \cdot b = 2 + 2 + 4 = 8$. $|a| = \sqrt{1 + 4 + 4} = 3$ and $|b| = 3$. Cosine similarity $= \frac{8}{9} \approx 0.889$: the two words point in nearly the same direction, so they're close in meaning.

**(b)** $e^2 \approx 7.389$, $e^1 \approx 2.718$, $e^0 = 1$, adding to about 11.107. Weights: $\frac{7.389}{11.107} \approx 0.665$, $\frac{2.718}{11.107} \approx 0.245$, $\frac{1}{11.107} \approx 0.090$. They add to 1, and the best-matching word gets most of the attention. The word's new representation is the weighted blend of the three words' value vectors.

</details>

## 11. Other Architectures

Reinforcement learning, self-organising systems and decision making.

### One Q-learning update

→ [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]]

**An agent's current estimate is $Q(s, a) = 0.5$. It takes action $a$, gets reward $r = 1$, and lands in a state whose best Q-value is 0.8. With learning rate $\alpha = 0.1$ and discount $\gamma = 0.9$, apply the update $Q(s, a) \leftarrow Q(s, a) + \alpha\left[r + \gamma \max Q(s', \cdot) - Q(s, a)\right]$. What does $\gamma$ control?**

<details><summary>Solution</summary>

The target is $r + \gamma \max Q(s', \cdot) = 1 + 0.9 \times 0.8 = 1.72$. The error is $1.72 - 0.5 = 1.22$. The update moves 10% of the way: $Q(s, a) = 0.5 + 0.1 \times 1.22 = 0.622$.

$\gamma$ (between 0 and 1) says how much future reward counts compared with reward now. Near 0, the agent is short-sighted and only cares about the next reward; near 1, it plans far ahead. It also handles delayed reward: value flows backwards from a win, step by step, to the moves that led to it.

</details>

## 12. Building and Fine-Tuning

Fine-tuning pretrained models and explaining predictions.

### Freezing a pretrained model

→ [[machine-learning/12-building-and-fine-tuning/02-training-from-scratch-vs-fine-tuning|Training from Scratch vs Fine-Tuning]], [[machine-learning/12-building-and-fine-tuning/03-fine-tuning|Fine-Tuning]]

**A pretrained image model has 11 million parameters and ends in 512 features. You freeze all of it and add a new output layer for 5 classes. How many parameters will training change? When would you train from scratch instead, and when would you unfreeze more layers?**

<details><summary>Solution</summary>

The new layer has $512 \times 5 = 2560$ weights plus 5 biases: **2,565** trainable parameters. The other 11 million stay frozen, so training is fast and needs little data.

- **Train from scratch** when your data is very different from what the model was pretrained on (say, medical scans or radar signals against everyday photos) and you have a lot of it, or when the model must be tiny.
- **Unfreeze more layers** (fine-tune) when you have more data and the frozen model's features aren't quite right: unfreeze the last few layers first, with a small learning rate so the pretrained knowledge isn't wiped out.

</details>

### Explaining a prediction

→ [[machine-learning/12-building-and-fine-tuning/04-explainable-ai|Explainable AI]]

**A bank's model refuses a loan, and the customer asks why. Explain the difference between a global and a local explanation, and how a method like SHAP answers the customer.**

<details><summary>Solution</summary>

- A **global** explanation describes the model as a whole: which features matter most across all customers (for example, income and missed payments).
- A **local** explanation describes one prediction: why *this* customer was refused.
- **SHAP** gives each feature a contribution for one prediction, so that the contributions add up from the average prediction to this customer's prediction: for example, "two missed payments: −0.30; short job history: −0.10; good income: +0.15". The customer can be told the main reasons and what would change the decision. Explanations also help find bias and bugs, such as a model leaning on a feature it shouldn't use.

</details>

## 13. MLOps

Running a model in production and watching it.

### What to watch after deployment

→ [[machine-learning/13-mlops/01-mlops-fundamentals|MLOps Fundamentals]], [[machine-learning/13-mlops/03-serving-and-monitoring|Serving and Monitoring]]

**A sales-forecast model was accurate when it was deployed, but six months later its errors have doubled. Distinguish data drift from concept drift, say what you would monitor to catch each, and what you would do about it.**

<details><summary>Solution</summary>

- **Data drift:** the inputs change. New customers, a new menu or a new city mean the features no longer look like the training data. Catch it by comparing the live feature distributions with the training ones (their means and ranges, or a statistical test), feature by feature.
- **Concept drift:** the relationship changes. The same inputs now lead to different outcomes, for example after a price rise or a competitor opening next door. Catch it by tracking the model's actual error once the true sales come in, against the error it had at launch.
- **What to do:** alert when either crosses a threshold; retrain on recent data (on a schedule, or when triggered), test the new model against the old one on the same recent data, and keep versions so you can roll back. Also log the predictions and inputs, so you can investigate.

</details>

## SSG 535 past paper, 2024/25

The real 2024/2025 first-semester SSG 535 exam. To sit it against the clock, take [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-2|Mock Exam 2]]. Section A is 30 multiple-choice questions: answer all of them. Section B has three questions of 20 marks: answer any two. Two parts of Section B are already earlier in this bank, so they are linked here rather than copied: Question Two (a) is [[machine-learning/question-bank#Regression metrics: MAPE, R² and RMSE (SSG 535 practice question 1)|practice question 1]] and Question Three (d) is [[machine-learning/question-bank#Choosing a model by its metrics (SSG 535 practice question 2)|practice question 2]].

### Section A: multiple choice, questions 1 to 10

Decision trees, Bayesian networks, and the start of instance-based learning. Pick one answer each.

1. <!-- q: mcq id="b23ab275" -->
   What is the primary function of a decision tree in machine learning?

   - [ ] Clustering data
   - [x] Predicting categorical and numerical outcomes
   - [ ] Reducing dimensionality
   - [ ] Performing feature scaling

   <details><summary>Answer</summary>

   Predicting categorical and numerical outcomes. A decision tree is supervised: a classification tree predicts a class, and a regression tree predicts a number. **Revise:** [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]].

   </details>

2. <!-- q: mcq id="4578697f" -->
   Which of the following is NOT a splitting criterion in decision trees?

   - [ ] Gini Index
   - [ ] Information Gain
   - [ ] Entropy
   - [x] Mean Squared Error

   <details><summary>Answer</summary>

   Mean Squared Error is the expected answer, because the course's splitting criteria for classification trees are entropy (with information gain) and the Gini Index. Be aware that regression trees do split by reducing squared error, so in a wider sense it is a criterion too; in this exam, pick Mean Squared Error. **Revise:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]].

   </details>

3. <!-- q: mcq id="1a21bb8a" -->
   What does the "leaf node" in a decision tree represent?

   - [ ] A node that contains a decision rule
   - [ ] A node with child nodes
   - [x] A node that represents the final prediction/class
   - [ ] A node that has a single feature

   <details><summary>Answer</summary>

   The final prediction or class. Internal nodes hold the tests; a leaf has no children and gives the answer. **Revise:** [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]].

   </details>

4. <!-- q: mcq id="aeeeb079" -->
   In decision trees, which term describes the purity of a node?

   - [ ] Precision
   - [x] Gini Index
   - [ ] Recall
   - [ ] R-squared

   <details><summary>Answer</summary>

   Gini Index. Gini impurity is 0 for a pure node and largest when the classes are evenly mixed. Precision, recall and $R^2$ measure a model's predictions, not a node. **Revise:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]].

   </details>

5. <!-- q: mcq id="99c590ef" -->
   What is a Bayesian Network?

   - [ ] A type of supervised learning algorithm
   - [x] A probabilistic graphical model that represents variables and their dependencies
   - [ ] A deterministic model for rule-based systems
   - [ ] A clustering algorithm used for unsupervised learning

   <details><summary>Answer</summary>

   A probabilistic graphical model: the nodes are variables and the arrows show which variables depend on which. **Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

   </details>

6. <!-- q: mcq id="ddec634a" -->
   Which of the following best represents the structure of a Bayesian Network?

   - [ ] Undirected Graph
   - [x] Directed Acyclic Graph (DAG)
   - [ ] Fully Connected Graph
   - [ ] Bipartite Graph

   <details><summary>Answer</summary>

   A directed acyclic graph: every edge has a direction (cause to effect), and following the arrows never brings you back to where you started. **Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

   </details>

7. <!-- q: mcq id="c9d74d02" -->
   What does each node in a Bayesian Network represent?

   - [ ] A single feature value
   - [x] A probability distribution over a random variable
   - [ ] A deterministic outcome
   - [ ] A clustering center

   <details><summary>Answer</summary>

   A random variable with its probability distribution, given by the node's probability table (conditional on its parents). **Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

   </details>

8. <!-- q: mcq id="948257d1" -->
   What assumption is made in Bayesian Networks to simplify computations?

   - [ ] All variables are independent
   - [x] Conditional independence between some variables
   - [ ] All edges form cycles
   - [ ] No prior knowledge is required

   <details><summary>Answer</summary>

   Conditional independence: each variable depends only on its parents, so the joint probability becomes a product of small tables. "All variables are independent" goes too far; that would need no arrows at all. **Revise:** [[machine-learning/06-classical-ml/22-bayesian-networks-2|Bayesian Networks 2]].

   </details>

9. <!-- q: mcq id="439754ea" -->
   Which of the following is an advantage of Bayesian Networks?

   - [ ] They cannot handle missing data
   - [ ] They only work with categorical data
   - [x] They explicitly model uncertainty using probability
   - [ ] They require all variables to be independent

   <details><summary>Answer</summary>

   They model uncertainty explicitly with probability. The other three are either disadvantages or false. **Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

   </details>

10. <!-- q: mcq id="0ed9ebaf" -->
    What is Instance-Based Learning (IBL) in Machine Learning?

    - [x] A type of supervised learning that memorizes training data and makes predictions based on it
    - [ ] A method that creates a mathematical model from the dataset
    - [ ] A technique used only for clustering
    - [ ] A method that eliminates training data after learning

    <details><summary>Answer</summary>

    It stores the training data and predicts from the stored examples most like the new one. Building a model and throwing the data away is model-based learning, the opposite. **Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

    </details>

### Section A: questions 11 to 20

Instance-based learning, k-NN and kernels.

11. <!-- q: mcq id="0ae96205" -->
    Which of the following is an example of an Instance-Based Learning algorithm?

    - [ ] Decision Trees
    - [ ] Naïve Bayes
    - [x] k-Nearest Neighbors (k-NN)
    - [ ] Logistic Regression

    <details><summary>Answer</summary>

    k-NN. It keeps every training example and looks for the nearest ones at prediction time. The other three build a model. **Revise:** [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

    </details>

12. <!-- q: mcq id="3121bb1e" -->
    What is the main characteristic of Instance-Based Learning?

    - [ ] It builds a general model before making predictions
    - [ ] It does not require labeled data
    - [x] It delays computation until a query instance is encountered
    - [ ] It is used for dimensionality reduction

    <details><summary>Answer</summary>

    It delays the work until a query arrives. That is why it is called lazy learning. **Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

    </details>

13. <!-- q: mcq id="899b406d" -->
    What is the primary disadvantage of Instance-Based Learning algorithms?

    - [ ] They are computationally expensive during training
    - [x] They require a lot of computation at prediction time
    - [ ] They do not work with non-numeric data
    - [ ] They require feature scaling

    <details><summary>Answer</summary>

    Prediction is slow: each new query needs a distance to every stored example. Training is almost free, so "expensive during training" is backwards. Scaling matters, but it is a step you take, not the main drawback. **Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

    </details>

14. <!-- q: mcq id="2ce10485" -->
    In k-Nearest Neighbors (k-NN), how is the label of a new data point determined?

    - [x] By finding the most common label among the k-nearest training examples
    - [ ] By computing the average of all data labels
    - [ ] By constructing a decision tree
    - [ ] By applying gradient descent

    <details><summary>Answer</summary>

    A majority vote among the k nearest training examples. (For regression, k-NN averages the k nearest values, not all of them.) **Revise:** [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

    </details>

15. <!-- q: mcq id="da71bf25" -->
    Which distance metric is most commonly used in k-Nearest Neighbors (k-NN)?

    - [ ] Manhattan Distance
    - [x] Euclidean Distance
    - [ ] Hamming Distance
    - [ ] Cosine Similarity

    <details><summary>Answer</summary>

    Euclidean distance, the straight-line distance. It is scikit-learn's default too. **Revise:** [[machine-learning/06-classical-ml/06-distance-measures|Distance Measures]].

    </details>

16. <!-- q: mcq id="d50d84cd" -->
    What is the primary purpose of using a kernel in machine learning?

    - [ ] To increase the number of training examples
    - [x] To transform data into a higher-dimensional space for better classification
    - [ ] To reduce the number of features in the dataset
    - [ ] To eliminate the need for labeled data

    <details><summary>Answer</summary>

    To work as if the data were in a higher-dimensional space, where classes that are tangled in the original space can be separated by a flat boundary. **Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

    </details>

17. <!-- q: mcq id="fafb874d" -->
    Kernel methods are most commonly associated with which machine learning algorithm?

    - [ ] Decision Trees
    - [ ] k-Nearest Neighbors
    - [x] Support Vector Machines (SVM)
    - [ ] Naïve Bayes

    <details><summary>Answer</summary>

    Support vector machines. The kernel trick is what lets an SVM draw curved boundaries. **Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

    </details>

18. <!-- q: mcq id="d47260b5" -->
    What is the "Kernel Trick" in machine learning?

    - [x] A technique that allows the transformation of non-linearly separable data into a higher-dimensional space
    - [ ] A method to reduce the number of training examples
    - [ ] A way to replace missing data in a dataset
    - [ ] A technique for speeding up neural network training

    <details><summary>Answer</summary>

    It gets the effect of moving the data into a higher-dimensional space without ever calculating the new coordinates: the kernel function gives the dot product there directly. **Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

    </details>

19. <!-- q: mcq id="ef3b6b34" -->
    Which of the following is NOT a commonly used kernel function?

    - [ ] Polynomial Kernel
    - [ ] Radial Basis Function (RBF) Kernel
    - [ ] Gaussian Kernel
    - [x] Activation Kernel

    <details><summary>Answer</summary>

    "Activation kernel" is not a kernel; activation functions belong to neural networks. The common kernels are linear, polynomial, RBF (Gaussian) and sigmoid. **Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

    </details>

20. <!-- q: mcq id="d46f64f5" -->
    The Radial Basis Function (RBF) kernel is also known as:

    - [ ] Polynomial Kernel
    - [ ] Sigmoid Kernel
    - [x] Gaussian Kernel
    - [ ] Linear Kernel

    <details><summary>Answer</summary>

    The Gaussian kernel, because its formula has the same bell shape as the Gaussian (normal) curve. **Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

    </details>

### Section A: questions 21 to 30

Kernels, clustering and inductive logic programming.

21. <!-- q: mcq id="eee2d6ab" -->
    Which of the following machine learning tasks is best suited for kernel-based methods?

    - [ ] Clustering
    - [ ] Dimensionality Reduction
    - [x] Non-linear Classification
    - [ ] Reinforcement Learning

    <details><summary>Answer</summary>

    Non-linear classification: classes that no straight line can separate. **Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

    </details>

22. <!-- q: mcq id="496f4f46" -->
    What is Clustering in machine learning?

    - [ ] A type of supervised learning used for classification
    - [x] A technique for grouping similar data points together
    - [ ] A method used only for image recognition
    - [ ] A type of reinforcement learning

    <details><summary>Answer</summary>

    Grouping similar data points together, with no labels given: it is unsupervised. **Revise:** [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]].

    </details>

23. <!-- q: mcq id="d499830b" -->
    Which of the following is NOT a clustering algorithm?

    - [ ] K-Means
    - [ ] Hierarchical Clustering
    - [x] Support Vector Machine (SVM)
    - [ ] DBSCAN

    <details><summary>Answer</summary>

    The SVM is a supervised classifier. K-Means, hierarchical clustering and DBSCAN all group unlabelled data. **Revise:** [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]].

    </details>

24. <!-- q: mcq id="402c4ef2" -->
    In K-Means clustering, what does the parameter 'K' represent?

    - [ ] The number of iterations
    - [x] The number of clusters
    - [ ] The number of nearest neighbors
    - [ ] The number of features in the dataset

    <details><summary>Answer</summary>

    The number of clusters. Don't mix it up with the k in k-NN, which is the number of neighbours. **Revise:** [[machine-learning/06-classical-ml/28-clustering-2|Clustering 2]].

    </details>

25. <!-- q: mcq id="eaba55bf" -->
    What metric does K-Means clustering use to evaluate cluster assignments?

    - [ ] Cosine Similarity
    - [ ] Manhattan Distance
    - [x] Euclidean Distance
    - [ ] Jaccard Similarity

    <details><summary>Answer</summary>

    Euclidean distance: each point joins the centroid it is nearest to, and K-Means makes the total squared distance as small as it can. **Revise:** [[machine-learning/06-classical-ml/28-clustering-2|Clustering 2]].

    </details>

26. <!-- q: mcq id="b55b85f7" -->
    What is Inductive Logic Programming (ILP)?

    - [x] A type of supervised learning that learns from structured logical representations
    - [ ] A method used for clustering large datasets
    - [ ] A probabilistic learning algorithm
    - [ ] A technique used exclusively in reinforcement learning

    <details><summary>Answer</summary>

    Learning from examples written as logic: from positive and negative examples plus background knowledge, it induces rules. **Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

    </details>

27. <!-- q: mcq id="d0e9eb15" -->
    Inductive Logic Programming (ILP) is mainly based on which of the following?

    - [ ] Decision Trees
    - [x] First-Order Logic (FOL)
    - [ ] Neural Networks
    - [ ] k-Nearest Neighbors (k-NN)

    <details><summary>Answer</summary>

    First-order logic, which can talk about relations between things, like parent(X, Y). **Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

    </details>

28. <!-- q: mcq id="331bfde7" -->
    Which of the following is the primary goal of ILP?

    - [x] To discover new logical rules from given examples and background knowledge
    - [ ] To classify unstructured data
    - [ ] To optimize gradient descent algorithms
    - [ ] To perform dimensionality reduction

    <details><summary>Answer</summary>

    To find rules (a hypothesis) that, with the background knowledge, cover every positive example and no negative one. **Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

    </details>

29. <!-- q: mcq id="6d4fb4e9" -->
    Which of the following fields commonly use ILP?

    - [x] Bioinformatics and Drug Discovery
    - [ ] Image Recognition
    - [ ] Time-Series Forecasting
    - [ ] Unsupervised Anomaly Detection

    <details><summary>Answer</summary>

    Bioinformatics and drug discovery, where the data is relational (atoms bonded to atoms) and readable rules are valuable. **Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

    </details>

30. <!-- q: mcq id="4722af89" -->
    Which logic programming language is most commonly used in ILP?

    - [ ] Python
    - [x] Prolog
    - [ ] C++
    - [ ] R

    <details><summary>Answer</summary>

    Prolog. ILP systems such as Progol and Aleph read and write Prolog rules. **Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

    </details>

### Section B Question One: a decision tree with entropy and Gini (20 marks)

→ [[machine-learning/06-classical-ml/10-decision-trees-2|Decision Trees 2]], [[machine-learning/06-classical-ml/12-decision-trees-4|Decision Trees 4]], [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]] and [[machine-learning/06-classical-ml/14-decision-trees-6|Decision Trees 6]]

**You are given the following dataset. Implement a Decision Tree using manual calculations for Entropy and Gini Impurity, then construct the resulting tree.**

| Day | Weather | Temperature | Humidity | Wind | Play? |
| --- | --- | --- | --- | --- | --- |
| 1 | Sunny | Hot | High | Weak | No |
| 2 | Cloudy | Hot | High | Weak | Yes |
| 3 | Sunny | Mild | Normal | Strong | Yes |
| 4 | Cloudy | Mild | High | Strong | Yes |
| 5 | Rainy | Mild | High | Strong | No |
| 6 | Rainy | Cool | Normal | Strong | No |
| 7 | Rainy | Mild | High | Weak | Yes |
| 8 | Sunny | Hot | High | Strong | No |
| 9 | Cloudy | Hot | Normal | Weak | Yes |
| 10 | Rainy | Mild | High | Strong | No |

<details><summary>Solution</summary>

**The plan.** For every attribute we work out two things: the information gain (from entropy) and the Gini Index (the weighted Gini impurity). The best root has the **largest** gain and the **smallest** Gini Index. Then we repeat on each branch that is still mixed.

**The formulas.** For a set $S$ where $p_i$ is the share of class $i$:

$$
\text{Entropy}(S) = -\sum_i p_i \log_2 p_i \qquad \text{Gini}(S) = 1 - \sum_i p_i^2
$$

For an attribute $A$ that splits $S$ into groups $S_v$:

$$
\text{Gain}(S, A) = \text{Entropy}(S) - \sum_v \frac{|S_v|}{|S|}\,\text{Entropy}(S_v) \qquad \text{Gini Index}(A) = \sum_v \frac{|S_v|}{|S|}\,\text{Gini}(S_v)
$$

**Step 1: the whole table (2 marks).** Knowns: 10 days, Yes on days 2, 3, 4, 7, 9 (5) and No on days 1, 5, 6, 8, 10 (5). Unknowns: Entropy(S) = ? and Gini(S) = ?

$$
\text{Entropy}(S) = -\tfrac{5}{10}\log_2\tfrac{5}{10} - \tfrac{5}{10}\log_2\tfrac{5}{10} = 0.5 + 0.5 = 1
$$

$$
\text{Gini}(S) = 1 - \left[\left(\tfrac{5}{10}\right)^2 + \left(\tfrac{5}{10}\right)^2\right] = 1 - 0.5 = 0.5
$$

Half and half is as mixed as two classes can be, so both are at their highest.

**Step 2: Weather (3 marks).**

| Weather | Days | Yes / No | Entropy | Gini |
| --- | --- | --- | --- | --- |
| Sunny | 1, 3, 8 | 1 / 2 | 0.91830 | $1 - \left[\left(\tfrac{1}{3}\right)^2 + \left(\tfrac{2}{3}\right)^2\right] = 0.44444$ |
| Cloudy | 2, 4, 9 | 3 / 0 | 0 | 0 |
| Rainy | 5, 6, 7, 10 | 1 / 3 | 0.81128 | $1 - \left[\left(\tfrac{1}{4}\right)^2 + \left(\tfrac{3}{4}\right)^2\right] = 0.375$ |

$$
\text{Weighted entropy} = \tfrac{3}{10}(0.91830) + \tfrac{3}{10}(0) + \tfrac{4}{10}(0.81128) = 0.6 \qquad \text{Gain} = 1 - 0.6 = 0.4
$$

$$
\text{Gini Index} = \tfrac{3}{10}(0.44444) + \tfrac{3}{10}(0) + \tfrac{4}{10}(0.375) = 0.28333
$$

**Step 3: Temperature (3 marks).**

| Temperature | Days | Yes / No | Entropy | Gini |
| --- | --- | --- | --- | --- |
| Hot | 1, 2, 8, 9 | 2 / 2 | 1 | 0.5 |
| Mild | 3, 4, 5, 7, 10 | 3 / 2 | 0.97095 | $1 - \left[\left(\tfrac{3}{5}\right)^2 + \left(\tfrac{2}{5}\right)^2\right] = 0.48$ |
| Cool | 6 | 0 / 1 | 0 | 0 |

$$
\text{Weighted entropy} = \tfrac{4}{10}(1) + \tfrac{5}{10}(0.97095) + \tfrac{1}{10}(0) = 0.88548 \qquad \text{Gain} = 1 - 0.88548 = 0.11452
$$

$$
\text{Gini Index} = \tfrac{4}{10}(0.5) + \tfrac{5}{10}(0.48) + \tfrac{1}{10}(0) = 0.44
$$

**Step 4: Humidity (2 marks).**

| Humidity | Days | Yes / No | Entropy | Gini |
| --- | --- | --- | --- | --- |
| High | 1, 2, 4, 5, 7, 8, 10 | 3 / 4 | 0.98523 | $1 - \left[\left(\tfrac{3}{7}\right)^2 + \left(\tfrac{4}{7}\right)^2\right] = 0.48980$ |
| Normal | 3, 6, 9 | 2 / 1 | 0.91830 | 0.44444 |

$$
\text{Weighted entropy} = \tfrac{7}{10}(0.98523) + \tfrac{3}{10}(0.91830) = 0.96515 \qquad \text{Gain} = 1 - 0.96515 = 0.03485
$$

$$
\text{Gini Index} = \tfrac{7}{10}(0.48980) + \tfrac{3}{10}(0.44444) = 0.47619
$$

**Step 5: Wind (2 marks).**

| Wind | Days | Yes / No | Entropy | Gini |
| --- | --- | --- | --- | --- |
| Weak | 1, 2, 7, 9 | 3 / 1 | 0.81128 | 0.375 |
| Strong | 3, 4, 5, 6, 8, 10 | 2 / 4 | 0.91830 | 0.44444 |

$$
\text{Weighted entropy} = \tfrac{4}{10}(0.81128) + \tfrac{6}{10}(0.91830) = 0.87549 \qquad \text{Gain} = 1 - 0.87549 = 0.12451
$$

$$
\text{Gini Index} = \tfrac{4}{10}(0.375) + \tfrac{6}{10}(0.44444) = 0.41667
$$

**Step 6: pick the root (1 mark).**

| Attribute | Information gain (largest wins) | Gini Index (smallest wins) |
| --- | --- | --- |
| Weather | **0.4** | **0.28333** |
| Wind | 0.12451 | 0.41667 |
| Temperature | 0.11452 | 0.44 |
| Humidity | 0.03485 | 0.47619 |

Both methods agree: **Weather is the root.** Cloudy (days 2, 4, 9) is all Yes, so it becomes a **Yes** leaf. Sunny and Rainy are still mixed.

**Step 7: the Sunny branch, days 1, 3, 8 (3 marks).** Here Entropy = 0.91830 and Gini = 0.44444 (1 Yes, 2 No). We test the three attributes left, using only these days:

- **Temperature:** Hot (days 1, 8) is No, No; Mild (day 3) is Yes. Both groups are pure: weighted entropy 0, gain 0.91830, Gini Index 0.
- **Humidity:** High (days 1, 8) is No, No; Normal (day 3) is Yes. Also pure: gain 0.91830, Gini Index 0.
- **Wind:** Strong (days 3, 8) is Yes, No (entropy 1, Gini 0.5); Weak (day 1) is No. Weighted entropy $\tfrac{2}{3}(1) = 0.66667$, gain 0.25163, Gini Index $\tfrac{2}{3}(0.5) = 0.33333$.

Temperature and Humidity tie. We choose **Humidity**: it has only two values (High and Normal), so every sunny day has a branch to follow. A Temperature split here has no Cool branch, because no sunny day in the table is Cool. (Temperature also earns the marks if you explain the tie.) High → **No**, Normal → **Yes**.

**Step 8: the Rainy branch, days 5, 6, 7, 10 (3 marks).** Here Entropy = 0.81128 and Gini = 0.375 (1 Yes, 3 No).

- **Temperature:** Mild (days 5, 7, 10) is 1 Yes, 2 No (entropy 0.91830, Gini 0.44444); Cool (day 6) is No. Weighted entropy $\tfrac{3}{4}(0.91830) = 0.68872$, gain 0.12256, Gini Index 0.33333.
- **Humidity:** High (days 5, 7, 10) and Normal (day 6) give exactly the same groups: gain 0.12256, Gini Index 0.33333.
- **Wind:** Strong (days 5, 6, 10) is No, No, No; Weak (day 7) is Yes. Both pure: gain 0.81128, Gini Index 0.

**Wind** wins on both measures. Strong → **No**, Weak → **Yes**.

**Step 9: the finished tree (1 mark).**

- **Weather = Cloudy** → **Yes**
- **Weather = Sunny** → test Humidity
  - Humidity = High → **No**
  - Humidity = Normal → **Yes**
- **Weather = Rainy** → test Wind
  - Wind = Strong → **No**
  - Wind = Weak → **Yes**

Every leaf is pure, so the tree classifies all 10 days correctly.

![The Play decision tree: Weather at the root; Cloudy gives Yes; Sunny goes to Humidity (High gives No, Normal gives Yes); Rainy goes to Wind (Strong gives No, Weak gives Yes).](images/paper-ml-play-tree.svg)

**What to check in your drawing:**

1. **Weather** is the root, with three branches: Sunny, Cloudy, Rainy.
2. **Cloudy** goes straight to a **Yes** leaf.
3. **Sunny** tests **Humidity**: High → No, Normal → Yes. (Temperature, with Hot → No and Mild → Yes, also earns the marks.)
4. **Rainy** tests **Wind**: Strong → No, Weak → Yes.
5. Every branch is labelled with its value, and every leaf says Yes or No.

</details>

### Section B Question Two (b): regression and classification use cases (10 marks)

→ [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]

**Give 2 use cases each in which you could apply a Regression Model and a Classification Model.**

(Part (a) is [[machine-learning/question-bank#Regression metrics: MAPE, R² and RMSE (SSG 535 practice question 1)|practice question 1]].)

<details><summary>Solution</summary>

The test is what the model outputs. A **regression** model predicts a number on a continuous scale. A **classification** model predicts a category from a fixed list. For each use case, say what goes in and what comes out; that is where the marks are (about 2.5 marks each).

**Regression**

1. **House prices.** Inputs: size, number of bedrooms, location, age of the building. Output: the price in naira, for example ₦85m. The answer is a number, so it is regression.
2. **Daily sales at a food stall.** Inputs: day of the week, weather, whether it is payday week. Output: the number of plates sold tomorrow, for example 74. A shop uses it to decide how much food to cook.

**Classification**

1. **Spam filtering.** Inputs: the words in an email, the sender, the links. Output: spam or not spam. Two classes, so it is (binary) classification.
2. **Disease diagnosis.** Inputs: a patient's symptoms and test results. Output: has the disease or not, or which of several diseases. A fixed list of answers, so it is classification.

Other good answers: predicting a student's exam score, rainfall in millimetres or electricity demand (regression); fraud or not fraud on a card payment, will a customer leave, or which digit is in a handwritten image (classification).

</details>

### Section B Question Three (a)–(c): instance-based learning and ILP (10 marks)

→ [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]] and [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]]

**a)** Define instance-based learning. *(2 marks)*

**b)** Discuss the advantages and disadvantages of instance-based learning. *(6 marks)*

**c)** Define Inductive Logic Programming. *(2 marks)*

(Part (d) is [[machine-learning/question-bank#Choosing a model by its metrics (SSG 535 practice question 2)|practice question 2]].)

<details><summary>Solution</summary>

**a) Define instance-based learning (2 marks).**

Instance-based learning, also called memory-based or lazy learning, is a type of machine learning where the algorithm stores the training instances and uses them directly to make predictions on new data. It builds no explicit model during training: it waits until a query arrives, finds the stored instances most similar to it (for example with Euclidean distance), and predicts from them, by a vote for classification or an average for regression. k-nearest neighbours is the best-known example.

**b) Advantages and disadvantages (6 marks: about 1 mark per point, 3 each).**

Advantages:

1. It is easy to implement and understand, with almost no training phase.
2. It adapts to new data straight away: add the new examples to the store, with no retraining.
3. It makes no assumption about the shape of the data, so it handles irregular decision boundaries that one global model can't capture, and data that changes over time.

Disadvantages:

1. High storage: every training instance must be kept.
2. Slow prediction on large datasets, because each query needs a distance to every stored instance.
3. It is sensitive to noise and outliers, and to feature scaling: a feature measured in thousands drowns one measured in ones unless the features are scaled. Irrelevant features and many dimensions also make the distances less meaningful.

**c) Define Inductive Logic Programming (2 marks).**

Inductive Logic Programming (ILP) is a branch of machine learning that uses logic programming (usually Prolog) and first-order logic to induce general rules from examples. Given background knowledge, positive examples and negative examples, it finds a hypothesis (a set of if-then rules) that, together with the background knowledge, covers all the positive examples and none of the negative ones. Its rules are easy for people to read, and it is used where data is relational, such as drug design and protein structure.

</details>

## About this question bank

The SSG 535 questions are from the 2025/26 and 2024/25 first-semester exams and the course's practice questions. Where only a worked solution survived, the question wording was rebuilt from it (the Question 1 table among them), so check them against the original paper if you have it. This page replaced the older `ssg-535-question-bank.md` on 2026-11-29, keeping every question it had. Every number in the solutions is computed and asserted by `scripts/diagrams/ml_papers.py`: `q1()`, `q2()` and `q3()` for the 2025/26 SSG 535 questions, `past_paper_q1()` for the decision tree in the 2024/25 paper (it also draws the answer tree) and `bank()` for the new ones. The same script builds Mock Exam 1 from the six exam questions here, so edit this page, then rerun it. More questions get added to each section over time, including any written for a mock that didn't make the final paper.
