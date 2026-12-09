---
id: 1493d13e-b8fe-45a0-a29d-85294493b9f7
---

# Evaluation Metrics 1: The Confusion Matrix and Four Metrics

We can build a model now. But how do we know if it is any good? That is what evaluation is about.

## Before you start
<!-- bite: be6fb5b3-d8dd-41b8-a615-8cb5f57cd8ba -->

You should know what classification is and why we keep a test set ([[machine-learning/03-working-with-data/03-train-val-test-splits|Train/Val/Test Splits]]).

After this lesson you will be able to:

- fill in a confusion matrix and name TP, TN, FP and FN;
- calculate accuracy, precision, recall and F1-score from it;
- spot when accuracy misleads, on imbalanced data.

## What evaluation is
<!-- bite: a22c4640-e431-4dac-9e5c-77afcf0c8f4d -->

Evaluation is the crucial process of assessing a model's performance, accuracy, and generalization capabilities on unseen data using metrics like precision, recall and F1-score. It involves techniques such as cross-validation and holdout methods to prevent overfitting and ensure reliability, ultimately enabling the selection of the best-performing model for deployment.

We have now seen many kinds of models. The next question is: how do we know if a model is any good? That is what evaluation is about. It connects back to generalization, because we want to know how the model does on data it has not seen.

Remember generalisation from [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]? Just to bring it back: a model generalises when it does well on new data it has never seen, not only on the examples it learned from. That is the real goal, and evaluation is how we check it.

Next: the metrics and methods we use, starting with the confusion matrix.

## Evaluation Metrics and Methods
<!-- bite: 727603fb-126f-4d92-8d96-ca532e59a941 -->

So what do we actually measure a model with? Here are the names you'll keep hearing in this section.

- **Classification metrics:** Accuracy, Precision, Recall, F1-score, and Confusion Matrix.
- **Regression metrics:** Mean Absolute Error (MAE), Mean Squared Error (MSE), Root Mean Squared Error (RMSE), and R².
- **Evaluation techniques:** Holdout method (e.g. 70/30 or 80/20 train-test split) and K-fold Cross Validation.

## Why Evaluation is Essential
<!-- bite: 6d538aef-3908-4e51-9ff4-a242faccd64a -->

- **Performance measurement:** It determines how well the model predicts outcomes.
- **Prevents overfitting:** It ensures the model generalizes to new data rather than just memorizing training data.
- **Bias & fairness detection:** Identifies if the model behaves unfairly across different demographic groups.
- **Model comparison:** It enables comparison between different models to select the best one.

## Evaluation Phases
<!-- bite: 20dab3bc-fcaa-423a-8690-bb75ea01400b -->

But when does evaluation happen? Not just once. There are two phases.

- **Offline evaluation:** It is performed during training/experimentation.
- **Online evaluation / monitoring:** It is conducted after deployment to detect issues like data drift.

## Classification Metrics
<!-- bite: 29c6edc4-76bc-4056-bf28-6254288301be -->

Classification problems aim to predict discrete categories. To evaluate the performance of classification models, we use the metrics below. Most of them are built from the confusion matrix, so we start there.

## Confusion Matrix
<!-- bite: 017584a3-5ff2-49e1-8a34-811b208c4cf2 -->

Most of these metrics come from one small table. But what is that table? It's called the confusion matrix.

A confusion matrix creates an N×N matrix, where N is the number of classes or categories that can be predicted.

**Example:**

| N = 165 | Predicted No | Predicted Yes |
| --- | --- | --- |
| **Actual No** | 50 | 10 |
| **Actual Yes** | 5 | 100 |

## The four cells of the matrix
<!-- bite: 92822e42-2806-4787-a622-c9d394b91d5a -->

Each cell of the confusion matrix has a name. But what do they mean? Here are the four.

- **True Positive (TP):** It is the case where we predicted Yes and the real output was also Yes.
- **True Negative (TN):** It is the case where we predicted No and the real output was also No.
- **False Positive (FP):** It is the case where we predicted Yes but it is actually No.
- **False Negative (FN):** It is the case where we predicted No but it is actually Yes.

> **Note:** Type I error is a False Positive. Type II error is a False Negative.

## Seeing the confusion matrix
<!-- bite: cc58dc44-345f-4aae-8574-1fc7e2140603 -->

The N = 165 example as a picture. The green diagonal holds the right answers; the red cells are the two kinds of mistake.

![A two by two confusion matrix: 50 true negatives and 100 true positives on the green diagonal, 10 false positives and 5 false negatives in red.](../images/confusion-matrix.svg)

## 1. Accuracy
<!-- bite: c706eb8d-4ae4-42b1-97cf-0f398b4e73d1 -->

The first metric is the one everybody already knows. But what does accuracy measure, exactly?

This is a fundamental metric used for evaluating the performance of classification models. It tells us the proportion of correct predictions made by the model out of all predictions.

$$
Accuracy = \frac{\text{Number of Correct Predictions}}{\text{Total Number of Predictions}}
$$

While accuracy provides a quick snapshot, it can be misleading in cases of imbalanced datasets. For example, in a dataset with 90% of class A and 10% of class B, a model predicting only Class A will still achieve 90% accuracy but it will fail to identify any class B instances.

> **Note:** Accuracy is good but it gives a false sense of achieving high accuracy. The problem arises due to the possibility of misclassification of minor class samples being very high.

## 2. Precision
<!-- bite: 89c43161-5490-4ff8-84db-5534e2e05be4 -->

Now, what if a wrong "Yes" is the costly mistake? That's what precision looks at.

It measures how many of the positive predictions made by the model are actually correct. It is useful when the cost of false positive is high such as in medical diagnoses where predicting a disease when it is not present can have serious consequences.

$$
Precision = \frac{TP}{TP + FP}
$$

where TP = True Positives and FP = False Positives.

Precision helps ensure that when the model predicts a positive outcome, it is likely to be correct.

## Seeing precision and recall
<!-- bite: 50d739be-3b95-48da-b847-487973e01581 -->

![Precision and recall read different parts of the same confusion matrix of 165 predictions (TN 50, FP 10, FN 5, TP 100). Precision looks down the predicted-Yes column: of the 110 predicted Yes, 100 were right, 0.909. Recall looks along the actual-Yes row: of the 105 real Yes cases, 100 were found, 0.952](../images/sweep-precision-recall.svg)

The same confusion matrix, read two ways. Precision reads down the predicted-Yes column: 100 right out of 110 predicted Yes, 0.909. Recall reads along the actual-Yes row: 100 found out of 105 real Yes cases, 0.952.

## 3. Recall
<!-- bite: 2a59c97b-97b4-4018-9f73-bd67bebe987c -->

And what if a missed "Yes" is the costly one? That's recall.

Recall or sensitivity measures how many of the actual positive cases were correctly identified by the model. It is important when missing a positive case (false negative) is more costly than false positives.

$$
Recall = \frac{TP}{TP + FN}
$$

where FN = False Negatives.

In scenarios where catching all positive cases is important (like disease detection), recall is a key metric.

## 4. F1-Score
<!-- bite: 0b599b4e-9aaa-4bae-a3d2-40cdc35c5623 -->

Precision and recall pull in different directions. But what if we want one number that cares about both? That's the F1 score.

The F1 score is the harmonic mean of precision and recall. It is useful when we need a balance between precision and recall as it combines both into a single number. A high F1 score means the model performs well on both metrics. It ranges in \[0, 1\]. Lower recall and higher precision gives us great accuracy but then it misses a large number of instances. The more the F1 score, the better the performance will be.

$$
F1\ Score = 2 \times \frac{Precision \times Recall}{Precision + Recall}
$$

## Seeing why F1 is a harmonic mean
<!-- bite: 2a73cfc7-0051-4eaf-b735-ae1f54e4fa0f -->

![F1 is the harmonic mean of precision and recall, so it stays near the smaller of the two. With precision 0.909 and recall 0.952, F1 is 0.930, close to their plain average. A lopsided model with precision 1.0 and recall 0.1 has a plain average of 0.55, but an F1 of only 0.18: one bad number drags F1 down](../images/sweep-f1-harmonic.svg)

When precision and recall are close, F1 is close to their plain average: 0.930. When one is poor, F1 stays near the poor one: precision 1.0 and recall 0.1 average 0.55, but give an F1 of only 0.18.

## Worked example 1: all four metrics from one matrix
<!-- bite: a854baee-0236-4885-a36e-2cd39617ccbe -->

Take the N = 165 matrix: TN = 50, FP = 10, FN = 5, TP = 100.

$$
\text{Accuracy} = \frac{TP + TN}{N} = \frac{100 + 50}{165} = \frac{150}{165} \approx 0.909
$$

$$
\text{Precision} = \frac{TP}{TP + FP} = \frac{100}{110} \approx 0.909 \qquad \text{Recall} = \frac{TP}{TP + FN} = \frac{100}{105} \approx 0.952
$$

$$
F1 = 2 \times \frac{0.909 \times 0.952}{0.909 + 0.952} \approx 0.930
$$

Read the bottom of each fraction to know what you're dividing by. Precision divides by everything the model *called* Yes (the Pred Yes column). Recall divides by everything that *really was* Yes (the Actual Yes row).

## Seeing example 1
<!-- bite: 0a24d400-168b-42b5-97b8-32d1d82062c4 -->

The matrix and its four metrics side by side.

![The N = 165 confusion matrix (TN 50, FP 10, FN 5, TP 100) beside four bars: accuracy 0.909, precision 0.909, recall 0.952 and F1 0.930.](../images/em-ex1-four-metrics.svg)

## Worked example 2: when accuracy lies
<!-- bite: 267dff0c-9ab0-406f-a029-2ada7657aa9d -->

100 patients, 5 of them sick. A lazy model says "healthy" for everyone: TN = 95, FN = 5, and TP = FP = 0.

- Accuracy $= \frac{0 + 95}{100} = 0.95$. It looks excellent.
- Recall $= \frac{0}{0 + 5} = 0$. It found none of the sick patients.
- Precision $= \frac{0}{0 + 0}$, which is undefined: the model never said "sick", so there is nothing to divide by. (scikit-learn reports 0 and warns you.)

This is the imbalanced-data trap from the accuracy section, in numbers. On a test where missing a sick patient matters, recall is the number to look at.

## Seeing example 2
<!-- bite: c034dacc-d45d-4e9c-86cf-7f4a3a7bd649 -->

A tall accuracy bar next to an empty recall bar.

![A confusion matrix of 100 patients where the model always says healthy: 95 healthy correctly, 5 sick missed. Accuracy 0.95, recall 0, precision undefined.](../images/em-ex2-imbalanced.svg)

## Check your understanding
<!-- bite: 2f81571d-f28f-4fd7-8fc9-47bc2cff8b52 -->

Try each one before you open the answer.

1. <!-- q: gap id="b681e0db" answers="0.85|85%;0.818182|81.8%;0.9|90%" sigfigs="2" -->
   Fill in the gaps. A confusion matrix has TN = 80, FP = 20, FN = 10 and TP = 90. Accuracy is ___, precision is ___ and recall is ___.

   <details><summary>Answer</summary>

   Accuracy = (90 + 80) / 200 = 0.85. Precision = 90 / (90 + 20) ≈ 0.818. Recall = 90 / (90 + 10) = 0.9.

   </details>

2. <!-- q: mcq id="c1cb1ce9" -->
   The model predicted Yes, but the real answer was No. What is that, and which error type?

   - [x] A false positive, a Type I error
   - [ ] A false negative, a Type II error
   - [ ] A true negative

   <details><summary>Answer</summary>

   A false positive (Type I error). A false negative, predicting No when it is actually Yes, is a Type II error.

   </details>

3. <!-- q: exact id="33dafbb9" answer="0.666666666667" accept="2/3|66.7%" sigfigs="2" -->
   Precision = 0.5 and recall = 1.0. What is the F1-score?

   <details><summary>Answer</summary>

   F1 = 2 × (0.5 × 1.0) / (0.5 + 1.0) = 1.0 / 1.5 = 0.667.

   </details>

4. <!-- q: open id="a3288b10" -->
   A fraud dataset is 99% "not fraud". A model that always predicts "not fraud" gets 99% accuracy. Why is it useless, and what should you look at instead?

   <details><summary>Answer</summary>

   It never catches a single fraud case, so its recall for fraud is 0. On imbalanced data, accuracy hides the minority class. Look at precision, recall and F1, or the confusion matrix.

   </details>

## Check your understanding: worked problems
<!-- bite: ea09e26a-c2b1-4524-86b3-d33fa090a693 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="090c36d8" answers="0.7;0.75;0.6" -->
   Fill in the gaps. TP = 30, FP = 10, FN = 20, TN = 40. Accuracy is ___, precision is ___ and recall is ___.

   <details><summary>Answer</summary>

   Accuracy = (30 + 40) / 100 = 0.7. Precision = 30 / (30 + 10) = 0.75. Recall = 30 / (30 + 20) = 0.6.

   </details>

2. <!-- q: exact id="18d54cf3" answer="0.666666666667" accept="2/3" sigfigs="2" -->
   With precision 0.75 and recall 0.6, what is the F1-score?

   <details><summary>Answer</summary>

   About 0.67. 2 × (0.75 × 0.6) / (0.75 + 0.6) = 0.9 / 1.35 = 2/3.

   </details>

3. <!-- q: exact id="97a97ccf" answer="10" -->
   A confusion matrix has TP = 30, FP = 10, FN = 20 and TN = 40. How many Type I errors are there?

   <details><summary>Answer</summary>

   10. A Type I error is a false positive, and FP = 10. The 20 false negatives are Type II errors.

   </details>

4. <!-- q: gap id="291c6a6a" answers="0.98|98%;0|0%" -->
   Fill in the gaps. 200 card payments, 4 of them fraud. A model says "not fraud" for every one. Its accuracy is ___ and its recall for fraud is ___.

   <details><summary>Answer</summary>

   Accuracy = 196 / 200 = 0.98. Recall = 0 / 4 = 0: it caught no fraud at all.

   </details>

## Flashcards
<!-- bite: d25df801-d359-4dac-978f-3ece6dae8daa -->

1. <!-- card: id="38bf78ec" --> What is a confusion matrix?

   <details><summary>Answer</summary>

   An $N \times N$ grid of actual class against predicted class, where $N$ is the number of classes. Its diagonal holds the right answers.

   </details>

2. <!-- card: id="66df0249" --> Define TP, TN, FP and FN.

   <details><summary>Answer</summary>

   TP: predicted Yes, actually Yes. TN: predicted No, actually No.
   FP: predicted Yes, actually No. FN: predicted No, actually Yes.

   </details>

3. <!-- card: id="961ffa6d" --> What is a Type II error?

   <details><summary>Answer</summary>

   A false negative: the model said No, but the answer was Yes.

   </details>

4. <!-- card: id="a8d4f682" --> State the formula for precision, and say what it measures.

   <details><summary>Answer</summary>

   $Precision = \frac{TP}{TP + FP}$: of everything the model called positive, the share that really was.

   </details>

5. <!-- card: id="bdad3eea" --> State the formula for recall, and say what it measures.

   <details><summary>Answer</summary>

   $Recall = \frac{TP}{TP + FN}$: of everything that really was positive, the share the model caught. Also called sensitivity.

   </details>

6. <!-- card: id="eece2b9c" --> State the formula for the F1-score.

   <details><summary>Answer</summary>

   $F1 = 2 \times \frac{Precision \times Recall}{Precision + Recall}$, the harmonic mean of precision and recall.

   </details>

7. <!-- card: id="72a1f96f" --> Name two ways of splitting data to evaluate a model.

   <details><summary>Answer</summary>

   The holdout method (a train-test split such as 70/30 or 80/20) and k-fold cross-validation.

   </details>

8. <!-- card: id="d846ab91" --> What is the difference between offline and online evaluation?

   <details><summary>Answer</summary>

   Offline evaluation happens during training and experiments. Online evaluation (monitoring) happens after deployment, to catch problems like data drift.

   </details>

## Practice — independent task
<!-- bite: 066d48f1-d938-466f-b868-b30d5473de6f -->

Past question 3 in the [[machine-learning/question-bank|question bank]] gives 100 patients and asks for the confusion matrix and all the metrics. **Done when** your rows and columns add up to the totals in the question and you have said which error is most dangerous. Then check the solution.

## Before moving on
<!-- bite: 97002fd2-8f98-4fda-9623-5dfe4759cdec -->

Every classification metric here comes from the confusion matrix. Accuracy is the share of right answers and can mislead on imbalanced data; precision counts false alarms, recall counts misses, and F1 balances the two.

**Next:** [[machine-learning/05-model-evaluation/02-evaluation-metrics-2|Evaluation Metrics 2]]. Which metric matters depends on which mistake costs more. Next: that trade-off, the same metrics in scikit-learn, and matrices with more than two classes.

## About this lesson
<!-- bite: a9463041-cafb-45a1-b2b2-db5f67637e5a -->

**Level:** Intermediate. **Covers:** what evaluation is and why it matters, the confusion matrix, accuracy, precision, recall and F1-score, with two worked examples (all four metrics from one matrix, and accuracy on imbalanced data). Part 1 of 5 on evaluation metrics. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_eval_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
