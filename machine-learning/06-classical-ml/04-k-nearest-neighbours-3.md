---
id: 0bf37d32-1718-4457-aa0d-39e5b9101ce9
---

# K-Nearest Neighbours 3: Predicting Numbers

So far KNN has voted on a class. But what if the answer is a number, like a price? That's KNN regression.

## Before you start
<!-- bite: ef2bace4-b5b4-4e8a-a25e-aaa34e1b652d -->

Read [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]] first ([[machine-learning/06-classical-ml/03-k-nearest-neighbours-2|K-Nearest Neighbours 2]] too, if you want to run the code), and know the R² formula from [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]].

After this lesson you will be able to:

- predict a number with KNN regression by hand, with one feature or two;
- say how K changes the prediction;
- calculate the R² score of a set of KNN predictions and say what it means.

## What KNN regression is
<!-- bite: 7bed4915-59a4-494b-8d53-a11b96865ca3 -->

K-neighbours regression predicts a number by averaging the outcomes of the K closest training examples. It is the same KNN from part 1, except the neighbours are averaged instead of voting.

Next: KNN regression in more detail, four worked examples, and how to score it with R².

## K-Neighbors Regression
<!-- bite: 69426826-9fd5-4d40-956a-886a03756ed4 -->

So far we used KNN for classification. There is also a regression variant of the k-nearest neighbors algorithm. This is a non-parametric, instance-based machine learning algorithm that predicts continuous target values by averaging the outcomes of the K closest training examples in the feature space.

But what does non-parametric mean? It means the model doesn't fix its shape before it sees the data. A straight-line model always has the same shape and only learns a couple of numbers. KNN has no fixed shape at all: its predictions follow wherever the training points happen to be. [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]] goes deeper.

> **Note:** When using multiple nearest neighbors, the prediction is the average, or mean, of the relevant neighbors.

It uses distance metrics, commonly Euclidean distance, to determine proximity. It is effective for complex, non-linear data without making underlying distribution assumptions.

## Worked example 1: house prices from size
<!-- bite: 91c6a5ca-7f2c-4126-92a8-9052162d163c -->

Eight houses, one feature (size in m²), and a new house of 70.5 m². K = 3. With one feature the Euclidean distance is just the gap between the sizes, because $\sqrt{(a-b)^2} = |a - b|$.

| Size (m²) | 40 | 55 | 62 | 70 | 78 | 90 | 105 | 120 |
|---|---|---|---|---|---|---|---|---|
| Price (thousands) | 70 | 90 | 100 | 120 | 140 | 150 | 175 | 190 |
| Distance $\lvert size - 70.5 \rvert$ | 30.5 | 15.5 | 8.5 | **0.5** | **7.5** | 19.5 | 34.5 | 49.5 |

The three smallest distances are 0.5 (70 m²), 7.5 (78 m²) and 8.5 (62 m²). Their prices are 120, 140 and 100, so the prediction is their average:

$$
\hat{y} = \frac{120 + 140 + 100}{3} = \frac{360}{3} = 120 \text{ thousand}
$$

## Seeing example 1
<!-- bite: 029ffd7e-94b7-44dd-a20d-91cbb7749637 -->

The new house is the dashed line. Its three nearest neighbours by size are circled, and their prices average to 120.

![House price against size: the three houses nearest in size to the new one, priced 100, 120 and 140 thousand, are circled, and the prediction is their average, 120.](../images/knn-regression.svg)

## Worked example 2: K changes the prediction
<!-- bite: e03aafbb-3fc8-4de6-b2f3-1a00cc72d7dc -->

A food seller wants to predict how many minutes a delivery takes from how far away it is. A new order is 4.2 km away.

| Distance (km) | 1 | 2 | 3 | 5 | 6 | 8 |
|---|---|---|---|---|---|---|
| Time (min) | 10 | 14 | 15 | 25 | 30 | 41 |
| Gap from 4.2 km | 3.2 | 2.2 | 1.2 | 0.8 | 1.8 | 3.8 |

Sorted by gap, the nearest are 5 km (0.8), 3 km (1.2), 6 km (1.8), 2 km (2.2), 1 km (3.2) and 8 km (3.8).

- **K = 1:** only 5 km counts. Prediction: **25 min**.
- **K = 3:** $\frac{25 + 15 + 30}{3} = \frac{70}{3} \approx$ **23.33 min**.
- **K = 6:** every point counts: $\frac{10 + 14 + 15 + 25 + 30 + 41}{6} = \frac{135}{6} =$ **22.5 min**.

When K is the whole training set, every new order gets the same answer, the average of everything, however near or far it is. That is what "large K oversmooths" means, in numbers.

## Seeing example 2
<!-- bite: 0848660c-4b50-4778-bafa-6941b0cce475 -->

The three horizontal lines are the predictions for K = 1, 3 and 6. As K grows, the prediction slides towards the average of everything.

![Example 2: delivery time against distance. The new order at 4.2 km is a dashed vertical line, and its three nearest past orders, 5, 3 and 6 km, are circled. Three horizontal lines show the predictions: K = 1 gives 25, K = 3 gives 23.33 and K = 6 gives 22.5, the average of all six.](../images/knn-reg-ex2-k.svg)

## Worked example 3: two features
<!-- bite: 8e6afb70-bd66-4623-b5ee-0538967b4a01 -->

Each past order now has two features, distance (km) and plates. The new order is $q = (3, 2)$ and K = 3. We rank by squared distance, as in KNN 1.

| Past order (km, plates) | Time (min) | Squared distance to (3, 2) |
|---|---|---|
| (1, 1) | 12 | $2^2 + 1^2 = 5$ |
| (2, 3) | 18 | $1^2 + 1^2 = 2$ |
| (4, 2) | 22 | $1^2 + 0^2 = 1$ |
| (3, 4) | 20 | $0^2 + 2^2 = 4$ |
| (5, 5) | 30 | $2^2 + 3^2 = 13$ |
| (6, 1) | 26 | $3^2 + 1^2 = 10$ |

The three smallest are (4, 2) with 1, (2, 3) with 2 and (3, 4) with 4. Their times are 22, 18 and 20, so:

$$
\hat{y} = \frac{22 + 18 + 20}{3} = \frac{60}{3} = 20 \text{ min}
$$

## Seeing example 3
<!-- bite: 10b1bece-2228-4601-b22b-c402ebafdffe -->

Each past order is labelled with its time. The three green lines go to the nearest orders, and their times average to 20. Classification would vote on labels here; regression averages them. The distances and the ranking are the same.

![Example 3: past orders plotted by distance and plates, each labelled with its time. Lines join the new order (3, 2) to its three nearest, (4, 2) taking 22 min, (2, 3) taking 18 and (3, 4) taking 20, which are circled. The prediction is 20 minutes.](../images/knn-reg-ex3-2d.svg)

## The R² score
<!-- bite: 8abd8935-2259-4bfd-89bd-fe11e0e072bb -->

We can also evaluate the model using the score method, which for regressors returns the **R² score**. The R² score, also known as the **coefficient of determination**, is a measure of goodness of a prediction for a regression model, and yields a score between 0 and 1. A value of 1 corresponds to a perfect prediction and a value of 0 corresponds to a constant model that just predicts the mean of the training set responses. (It can even go below 0 when the model does worse than that constant guess.)

Next: R² worked out by hand for some KNN predictions.

## Worked example 4: R² by hand
<!-- bite: 143b7935-42dd-48e1-8f16-9834e3e67088 -->

A KNN model predicted three test deliveries. Recall the formula from [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]:

$$
R^2 = 1 - \frac{\sum (y_j - \hat{y}_j)^2}{\sum (y_j - \bar{y})^2}
$$

| Test order | Actual $y$ | Predicted $\hat{y}$ | $(y - \hat{y})^2$ | $(y - \bar{y})^2$ |
|---|---|---|---|---|
| 1 | 20 | 22 | 4 | 100 |
| 2 | 30 | 27 | 9 | 0 |
| 3 | 40 | 41 | 1 | 100 |
| **Sum** | | | **14** | **200** |

The mean of the actual values is $\bar{y} = \frac{20 + 30 + 40}{3} = 30$. So:

$$
R^2 = 1 - \frac{14}{200} = 1 - 0.07 = 0.93
$$

The top of the fraction is how badly the model misses. The bottom is how badly "always guess 30" misses. The model's misses are only 7% of the mean's, so R² is close to 1.

## Seeing example 4
<!-- bite: fa195de4-f92b-48da-9200-44de97d977c7 -->

Orange bars are the model's misses; grey bars are the misses of always guessing the mean. The orange ones are much shorter, so R² is close to 1.

![Example 4: three test orders. Dots are actual times 20, 30 and 40, squares are KNN predictions 22, 27 and 41, and a dashed line marks the mean, 30. Short orange bars show the model's misses (2, 3, 1); long grey bars show the mean's misses (10, 0, 10). R² = 1 − 14/200 = 0.93.](../images/knn-reg-ex4-r2.svg)

## Check your understanding
<!-- bite: 31048c75-e589-497f-bbb3-00b08d30851e -->

Try each one before you open the answer.

1. <!-- q: exact id="8e2636d9" answer="120" accept="120 thousand|120000|120,000" -->
   K = 3 regression. The three nearest houses sold for 100, 120 and 140 (thousand). What is the prediction, in thousands?

   <details><summary>Answer</summary>

   The average: (100 + 120 + 140) / 3 = 120 thousand.

   </details>

2. <!-- q: mcq id="ce5a7c9d" -->
   An R² of 0 on the test set means what?

   - [ ] A perfect prediction
   - [x] The model is no better than always predicting the mean of the training responses
   - [ ] The model got every prediction wrong

   <details><summary>Answer</summary>

   The model is no better than a constant model that always predicts the mean of the training set responses. An R² of 1 is a perfect prediction.

   </details>

3. <!-- q: mcq id="e6a0721f" -->
   In KNN regression, what takes the place of the majority vote?

   - [ ] The most common target value among the K neighbours
   - [x] The average of the K neighbours' target values
   - [ ] The target value of the single farthest neighbour

   <details><summary>Answer</summary>

   The average. Classification votes on the labels; regression averages the neighbours' numbers.

   </details>

## Check your understanding: worked problems
<!-- bite: 0e7287ee-2d94-49de-bad9-41578d63a303 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="ece41cda" answer="155" -->
   KNN regression, K = 2, one feature. A new flat is 48 m². What rent does KNN predict, in thousands?

   | Size (m²) | 30 | 45 | 50 | 70 |
   |---|---|---|---|---|
   | Rent (thousands) | 100 | 150 | 160 | 220 |

   <details><summary>Answer</summary>

   155. The gaps from 48 are 18, 3, 2 and 22. The two nearest are 50 m² (160) and 45 m² (150), so $\frac{160 + 150}{2} = 155$.

   </details>

2. <!-- q: exact id="95bbe5bb" answer="13.3333" sigfigs="3" -->
   KNN regression, K = 3, two features. What does KNN predict for the new point (2, 2)?

   | Training point | Target |
   |---|---|
   | (1, 2) | 10 |
   | (2, 4) | 16 |
   | (3, 3) | 14 |
   | (5, 1) | 20 |
   | (0, 0) | 6 |

   <details><summary>Answer</summary>

   About 13.3. The squared distances are 1, 4, 2, 10 and 8. The three smallest are (1, 2), (3, 3) and (2, 4), with targets 10, 14 and 16, so $\frac{10 + 14 + 16}{3} = \frac{40}{3} \approx 13.3$.

   </details>

3. <!-- q: exact id="cb10dc82" answer="13.2" -->
   A KNN regressor is trained on five points whose targets are 10, 16, 14, 20 and 6, and K = 5. What does it predict for any new point?

   <details><summary>Answer</summary>

   13.2. With K equal to the whole training set, every point is a neighbour, so the prediction is always the mean: $\frac{10 + 16 + 14 + 20 + 6}{5} = \frac{66}{5} = 13.2$.

   </details>

4. <!-- q: exact id="4980f228" answer="0.96" -->
   A KNN model's test results are below. What is its R² score?

   | Actual | 10 | 20 | 30 |
   |---|---|---|---|
   | Predicted | 12 | 18 | 30 |

   <details><summary>Answer</summary>

   0.96. The mean is 20. The model's squared misses are $4 + 4 + 0 = 8$. The mean's squared misses are $100 + 0 + 100 = 200$. $R^2 = 1 - \frac{8}{200} = 0.96$.

   </details>

5. <!-- q: exact id="37de6622" answer="-3" accept="−3" -->
   A badly tuned KNN model's test results are below. What is its R² score?

   | Actual | 4 | 6 | 8 |
   |---|---|---|---|
   | Predicted | 8 | 6 | 4 |

   <details><summary>Answer</summary>

   −3. The mean is 6. The model's squared misses are $16 + 0 + 16 = 32$. The mean's squared misses are $4 + 0 + 4 = 8$. $R^2 = 1 - \frac{32}{8} = -3$. Below 0 means the model does worse than always guessing the mean.

   </details>

## Before moving on
<!-- bite: 23628932-cdda-4a16-9f03-a23f2f1c81ae -->

KNN regression averages the K nearest outputs. A small K follows the nearest point closely; a K as big as the training set always predicts the overall mean. R² compares the model's squared misses with those of always guessing the mean.

**Next:** [[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|K-Nearest Neighbours 4]]. You can now classify and predict with KNN. Next: what it is good and bad at, what it costs on big data, and how to choose K.

## About this lesson
<!-- bite: 67e826f3-6b3e-4e75-af93-de3d68056478 -->

**Level:** Beginner. **Covers:** K-neighbours regression with four worked examples (one feature, K changing the prediction, two features, R² by hand) and the R² score. Part 3 of 4 on KNN. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The example numbers and pictures are asserted by `scripts/diagrams/ml_knn_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
