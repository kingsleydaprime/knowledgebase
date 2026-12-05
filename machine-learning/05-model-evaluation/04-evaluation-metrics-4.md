---
id: 6cf2a190-7741-447b-b769-6ea1a9f99fdd
---

# Evaluation Metrics 4: ROC Curves and AUC

Every threshold gives a different confusion matrix. But how do you judge a classifier without picking one? That's the ROC curve and AUC.

## Before you start
<!-- bite: 0f79b437-1c6c-4bd6-a489-107d060389ae -->

Read [[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]] first. You need the confusion matrix and recall from [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]].

After this lesson you will be able to:

- calculate TPR, TNR, FPR and FNR from a confusion matrix;
- draw an ROC curve from a list of scores;
- calculate AUC two ways and read what it means.

## What the ROC curve and AUC are
<!-- bite: 3c00127a-20f6-4c39-bc62-ffc39532f878 -->

Most classifiers first give a score, like 0.73. But how does a score become a yes or no? With a threshold: a cut-off, say 0.5, where anything above it counts as yes.

A classifier turns a score into yes or no with a threshold, and every threshold gives a different confusion matrix. The ROC curve draws all of them at once, and AUC sums the curve up in one number. Neither depends on picking one threshold.

Next: the four rates the curve is made from, then the curve and AUC.

## Area Under Curve (AUC) and ROC Curve
<!-- bite: 08e45968-1f6b-4ec7-a1e5-063339649fab -->

It is useful for binary classification tasks. The AUC value represents the probability that the model will rank a randomly chosen positive example higher than a randomly chosen negative example. AUC ranges from 0 to 1 with a higher value showing better model performance.

## The four rates behind the ROC curve
<!-- bite: 2b6e64a6-b1e0-4ea5-988a-076116c798d1 -->

Before the curve, you'll meet four more names. But what are they? Each is a rate: one count from the confusion matrix divided by a row total.

The ROC curve is built from four rates, all made from the four confusion-matrix counts:

| Rate | Formula | What it measures |
| --- | --- | --- |
| **True Positive Rate (TPR)**, also known as sensitivity or recall | TP / (TP + FN) | How many actual positive instances were correctly identified by the model |
| **True Negative Rate (TNR)**, also called specificity | TN / (TN + FP) | How many actual negative instances were correctly identified by the model |
| **False Positive Rate (FPR)** | FP / (FP + TN) | How many actual negative instances were incorrectly classified as positive |
| **False Negative Rate (FNR)** | FN / (FN + TP) | How many actual positive instances were incorrectly classified as negative. It answers: out of all the actual positive cases, how many were misclassified as negative? |

where TP = True Positive (correctly predicted positive cases), FN = False Negative (actual positive cases incorrectly predicted as negative), TN = True Negative (correctly predicted negative cases), and FP = False Positive (actual negative cases incorrectly predicted as positive).

## Worked example 1: the four rates
<!-- bite: 023a6eb2-5c5e-4e98-aa8d-167b9c8760dd -->

A model's confusion matrix: TP = 30, FN = 20, FP = 10, TN = 40. There are 50 actual positives and 50 actual negatives.

- TPR $= \frac{30}{30 + 20} = 0.6$ and FNR $= \frac{20}{20 + 30} = 0.4$. Both divide by the actual positives.
- TNR $= \frac{40}{40 + 10} = 0.8$ and FPR $= \frac{10}{10 + 40} = 0.2$. Both divide by the actual negatives.

So TPR + FNR = 1 and TNR + FPR = 1. Once you have one rate from a row, the other is free.

## Seeing example 1
<!-- bite: cf90eb55-c545-4ed2-81ff-ed3374fe9ecc -->

Each pair of rates comes from one row of the matrix.

![A confusion matrix with TN 40, FP 10, FN 20, TP 30. From the actual-positive row, TPR = 30/50 = 0.6 and FNR = 0.4; from the actual-negative row, TNR = 40/50 = 0.8 and FPR = 0.2.](../images/em-ex8-four-rates.svg)

## The ROC curve and AUC values
<!-- bite: 18c41aef-9871-42a6-8c7c-f96d4622aa08 -->

Now we have the rates. So what exactly is the ROC curve?

**ROC Curve:** It is a graphical representation of the True Positive Rate (TPR) vs the False Positive Rate (FPR) at different classification thresholds. The curve helps us visualize the trade-offs between sensitivity (TPR) and specificity (1 − FPR) across various thresholds.

- **AUC = 1:** Perfect model (always correctly classifies positive and negative cases)
- **AUC = 0.5:** Model performs no better than random guessing
- **AUC < 0.5:** Model performs worse than random guessing (showing that the model is inverted)

AUC quantifies the overall ability of the model to distinguish between positive and negative classes.

## Seeing an ROC curve
<!-- bite: 9f162ab5-e74a-498f-b270-d94368f2356d -->

Each point on the curve is one threshold. Lowering the threshold moves up and to the right: more true positives, but more false positives too. The shaded area is the AUC; the dashed diagonal is random guessing.

![An ROC curve bowing towards the top-left corner with the area under it shaded, AUC 0.79, above the dashed diagonal for random guessing at 0.5.](../images/roc-curve.svg)

## Worked example 2: an ROC curve and its AUC, by hand
<!-- bite: c44b49d7-b61b-4f8e-949e-7df456d1190e -->

Six test examples get these scores: positives 0.9, 0.7, 0.4 and negatives 0.8, 0.3, 0.2.

**Draw the curve.** Start at (0, 0) with the threshold above every score. Lower it past one score at a time, highest first. A positive moves the curve up by $\frac{1}{3}$ (TPR rises), a negative moves it right by $\frac{1}{3}$ (FPR rises):

| Passed score | Class | (FPR, TPR) |
|---|---|---|
| 0.9 | + | (0, 1/3) |
| 0.8 | − | (1/3, 1/3) |
| 0.7 | + | (1/3, 2/3) |
| 0.4 | + | (1/3, 1) |
| 0.3 | − | (2/3, 1) |
| 0.2 | − | (1, 1) |

Next: the area under that staircase, worked two ways.

## Example 2: the area under the curve
<!-- bite: de6ebfaf-ee60-4fbf-ba1d-982d41bc6fa1 -->

**Area under it:** a strip $\frac{1}{3}$ wide at height $\frac{1}{3}$, then a strip $\frac{2}{3}$ wide at height 1:

$$
\text{AUC} = \tfrac{1}{3} \times \tfrac{1}{3} + \tfrac{2}{3} \times 1 = \tfrac{1}{9} + \tfrac{6}{9} = \tfrac{7}{9} \approx 0.778
$$

**Check with pairs.** AUC is the chance a random positive scores above a random negative. There are $3 \times 3 = 9$ pairs: 0.9 beats all 3 negatives, 0.7 beats 0.3 and 0.2, and 0.4 beats 0.3 and 0.2. That is 7 of 9, the same 0.778.

## Seeing example 2
<!-- bite: a83ea026-4d69-41cd-9ad3-f156ecb901de -->

The staircase from the table, with its area shaded and the two calculations beside it.

![An ROC staircase from scores: positives 0.9, 0.7, 0.4 and negatives 0.8, 0.3, 0.2. It steps through (0, 1/3), (1/3, 1/3), (1/3, 2/3), (1/3, 1), (2/3, 1) to (1, 1). The shaded area is 7/9 ≈ 0.778, the same as the 7 of 9 pairs ranked correctly.](../images/em-ex9-roc-auc.svg)

## Why AUC and log loss don't depend on one threshold
<!-- bite: bd65ef23-5831-4fd0-8e09-1d86649e508e -->

Beyond the accuracy/precision/recall/F1 in [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|evaluation metrics]], two threshold-independent measures:

- **ROC-AUC** — a classifier outputs a *score*; where you set the threshold trades false positives against false negatives. The ROC curve plots that tradeoff across all thresholds, and **AUC** (area under it) summarizes it: 1.0 is perfect, 0.5 is random. Great for comparing models independent of a specific threshold, and robust to class imbalance.
- **Log-loss** — penalizes *confident wrong* predictions heavily, rewarding well-**calibrated** probabilities (a model that says "90%" should be right ~90% of the time). The metric to watch when you care about the probability, not just the label. It's also what [[machine-learning/06-classical-ml/24-linear-models-2|logistic regression]] optimizes.

## Check your understanding
<!-- bite: 1a113eb7-48d1-4e11-b2df-c3c7f26d9655 -->

Try each one before you open the answer.

1. <!-- q: gap id="259f0f90" answers="0.8|80%;0.1|10%" -->
   Fill in the gaps. TP = 40, FN = 10, FP = 5, TN = 45. The TPR is ___ and the FPR is ___.

   <details><summary>Answer</summary>

   TPR = 40 / (40 + 10) = 0.8. FPR = 5 / (5 + 45) = 0.1.

   </details>

2. <!-- q: mcq id="304b8994" -->
   A model has AUC = 0.5. What does that tell you?

   - [ ] It is a perfect model
   - [x] It performs no better than random guessing
   - [ ] It is inverted, worse than random

   <details><summary>Answer</summary>

   It performs no better than random guessing. AUC = 1 is perfect, and below 0.5 is worse than random.

   </details>

3. <!-- q: gap id="1effd64c" answers="sensitivity|recall;specificity" -->
   Fill in the gaps. The true positive rate is also called ___. The true negative rate is also called ___.

   <details><summary>Answer</summary>

   Sensitivity (or recall), then specificity.

   </details>

4. <!-- q: open id="912da621" -->
   Why is AUC useful for comparing two models, even before you choose a threshold?

   <details><summary>Answer</summary>

   The ROC curve plots TPR against FPR across every threshold, and AUC sums up the whole curve. So it measures how well the model separates the classes overall, not at one chosen threshold. It also holds up well when the classes are imbalanced.

   </details>

## Check your understanding: worked problems
<!-- bite: 3b8b74d6-8804-4052-b339-42e323ec8f40 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="5e95e81b" answers="0.9;0.2" -->
   Fill in the gaps. TP = 40, FN = 10, FP = 5, TN = 45. The TNR (specificity) is ___ and the FNR is ___.

   <details><summary>Answer</summary>

   TNR = 45 / (45 + 5) = 0.9. FNR = 10 / (10 + 40) = 0.2.

   </details>

2. <!-- q: exact id="85cc72df" answer="0.75" accept="3/4" -->
   Positives score 0.8 and 0.6. Negatives score 0.7 and 0.2. What is the AUC?

   <details><summary>Answer</summary>

   0.75. Of the $2 \times 2 = 4$ positive-negative pairs, 0.8 beats both negatives and 0.6 beats 0.2 but not 0.7: 3 of 4.

   </details>

## Flashcards
<!-- bite: 3bb5f16c-121c-4774-8682-20d8404b27a8 -->

1. <!-- card: id="59218f6b" --> State the false positive rate.

   <details><summary>Answer</summary>

   $FPR = \frac{FP}{FP + TN}$: the share of actual negatives wrongly called positive.

   </details>

2. <!-- card: id="6c9b7171" --> State the false negative rate, and how it relates to the true positive rate.

   <details><summary>Answer</summary>

   $FNR = \frac{FN}{FN + TP}$. Both divide by the actual positives, so $TPR + FNR = 1$.

   </details>

3. <!-- card: id="d0bfc3e9" --> What does an ROC curve plot?

   <details><summary>Answer</summary>

   The true positive rate against the false positive rate, at every classification threshold.

   </details>

4. <!-- card: id="8a15ab9e" --> What does AUC mean as a probability?

   <details><summary>Answer</summary>

   The chance that a randomly chosen positive gets a higher score than a randomly chosen negative.

   </details>

5. <!-- card: id="75e0470e" --> What does an AUC below 0.5 mean?

   <details><summary>Answer</summary>

   The model does worse than random guessing: its ranking is upside down.

   </details>

6. <!-- card: id="1e37e617" --> What happens on the ROC curve when you lower the threshold?

   <details><summary>Answer</summary>

   The point moves up and to the right: more true positives, but more false positives too.

   </details>

7. <!-- card: id="5986f366" --> How do you draw an ROC curve by hand from scores?

   <details><summary>Answer</summary>

   Sort the scores from highest to lowest and start at (0, 0). Pass one score at a time: a positive moves the curve up by $\frac{1}{P}$ and a negative moves it right by $\frac{1}{N}$, where $P$ and $N$ count the positives and negatives.

   </details>

## Practice — independent task
<!-- bite: 610429f5-f361-4352-8635-492aa457c17b -->

Practice question 2 in the [[machine-learning/question-bank|question bank]] sets a recall rate of at least 60% and an FPR of 20% or less on 10,000 instances. Work out the precision, recall and F1-score at those limits. **Done when** you have stated your assumption about how many positives there are.

## Before moving on
<!-- bite: 242dad15-5897-4099-b1f0-d12dcda7f378 -->

The ROC curve plots TPR against FPR at every threshold. AUC is the area under it, which is also the chance that a random positive scores above a random negative: 1 is perfect, 0.5 is random guessing.

**Next:** [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]. Those metrics were for classification. For regression we use different ones, because the output is a number and not a class.

## About this lesson
<!-- bite: 10cae02a-0279-4eb3-9d06-a67e1c91069d -->

**Level:** Intermediate. **Covers:** TPR, TNR, FPR and FNR, the ROC curve and AUC, with two worked examples (the four rates, and an ROC curve and its AUC from scores). Part 4 of 5 on evaluation metrics. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_eval_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
