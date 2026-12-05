---
id: a28b8f04-728d-4643-8a56-93be044ce507
---

# Evaluation Metrics 2: Trade-offs, More Classes and scikit-learn

Evaluation Metrics 1 gave us precision and recall. But what happens when pushing one up drags the other down?

## Before you start
<!-- bite: 7e786249-9ee3-408f-9340-eefa2161564e -->

Read [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]] first: you need the confusion matrix and the four metrics.

After this lesson you will be able to:

- choose between precision and recall from the cost of each mistake;
- compute the four metrics in scikit-learn;
- read a confusion matrix with more than two classes and get each class's precision and recall.

## What the trade-off is
<!-- bite: 9c4dd56e-ba8b-49e0-86e4-252fcdea0746 -->

Evaluation Metrics 1 gave four numbers for one model. In practice you usually can't push precision and recall up together: catching more positives means more false alarms. Which side to favour depends on what each mistake costs. This lesson works that trade-off, runs the metrics in scikit-learn, and extends them to more than two classes.

Next: why the trade-off matters more than accuracy.

## Why precision/recall tradeoffs matter more than accuracy
<!-- bite: 0663d107-3229-4fd5-9e76-c1e75f5de849 -->

Quick reminder from [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]], because this bite leans on both words: a false positive is when the model says Yes but the real answer is No, and a false negative is when it says No but the real answer is Yes.

A spam filter and a cancer-screening test have opposite priorities even though both are binary classifiers. A spam filter that occasionally lets spam through (false negative) is a minor annoyance; one that occasionally blocks a legitimate email (false positive) can be a real problem — so precision matters more there. A cancer screen that misses an actual case (false negative) is far worse than one that flags a healthy patient for further (more expensive, more precise) testing (false positive) — so recall matters more there. Picking the right metric means understanding which error type is actually more costly for the specific problem, not defaulting to whichever number looks best.

## Worked example 1: two spam filters
<!-- bite: 76d1ff05-f5e0-4b69-bba2-01b9bf3d4bfc -->

100 emails, 60 of them spam. Two filters:

| | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| A (careful) | 40 | 2 | 20 | 38 | $\frac{40}{42} = 0.952$ | $\frac{40}{60} = 0.667$ | 0.784 |
| B (eager) | 55 | 15 | 5 | 25 | $\frac{55}{70} = 0.786$ | $\frac{55}{60} = 0.917$ | 0.846 |

A almost never blocks a real email (2 false alarms) but lets a third of the spam through. B catches nearly all spam but blocks 15 real emails. F1 prefers B, but if a blocked job offer costs you more than a spam email, A is the better filter.

Notice F1 for A is 0.784, below the plain average of its precision and recall, $\frac{0.952 + 0.667}{2} \approx 0.810$. F1 is a harmonic mean, which pulls towards the smaller number, so a model can't hide a poor recall behind a great precision.

## Seeing example 1
<!-- bite: 5079ca51-1674-4e68-be56-a9d4275bd05c -->

Same emails, two filters, opposite strengths.

![Two spam filters on 100 emails. Filter A: precision 0.952, recall 0.667, F1 0.784. Filter B: precision 0.786, recall 0.917, F1 0.846.](../images/em-ex3-tradeoff.svg)

## The same metrics in scikit-learn
<!-- bite: 266b52b9-2641-4312-ac79-67dfd88ec2ed -->

For a binary classifier, every prediction falls into one of four buckets:

```text
                  Actual: Positive    Actual: Negative
Predicted: Positive    True Positive (TP)    False Positive (FP)
Predicted: Negative    False Negative (FN)    True Negative (TN)
```

- **Accuracy** = (TP + TN) / total — the fraction of predictions that were correct. Misleading on imbalanced data: a model that always predicts "no fraud" on a dataset that's 99% non-fraud gets 99% accuracy while being completely useless.
- **Precision** = TP / (TP + FP) — of everything predicted positive, how much actually was? High precision means few false alarms.
- **Recall** = TP / (TP + FN) — of everything that actually was positive, how much did the model catch? High recall means few missed cases.
- **F1 score** — the harmonic mean of precision and recall, a single number balancing both when neither can be prioritized in isolation.

## The four metrics in code
<!-- bite: e34095f7-525d-4796-8dd3-49dd046eb50b -->

scikit-learn has a function for each of the four metrics.

```python
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
accuracy_score(y_true, y_pred)
precision_score(y_true, y_pred)
recall_score(y_true, y_pred)
f1_score(y_true, y_pred)
```

## Confusion matrices with more than two classes
<!-- bite: c56f3e65-a6e2-4008-ba2f-c5e0fd0feba8 -->

So far every confusion matrix has been two by two. But what if there are three classes, or more?

A confusion matrix lays out every combination of predicted vs. actual class as a grid, for problems with more than two classes as well as binary ones — it shows *which* classes get confused with which, information a single accuracy number discards entirely. Worth generating routinely, not just when something looks wrong.

```python
from sklearn.metrics import confusion_matrix
confusion_matrix(y_true, y_pred)
```

## Worked example 2: three classes
<!-- bite: aece1517-bec5-4ecd-86a3-5403ab0a1bdf -->

A model sorts 30 pet photos into cat, dog and rabbit. Rows are the actual class, columns the predicted class:

| | pred cat | pred dog | pred rabbit |
|---|---|---|---|
| **actual cat** | 8 | 2 | 0 |
| **actual dog** | 1 | 6 | 3 |
| **actual rabbit** | 0 | 1 | 9 |

- **Accuracy:** the diagonal over the total, $\frac{8 + 6 + 9}{30} = \frac{23}{30} \approx 0.767$.
- **Precision for each class:** its diagonal cell over its *column*. Cat $\frac{8}{9} \approx 0.889$, dog $\frac{6}{9} \approx 0.667$, rabbit $\frac{9}{12} = 0.75$.
- **Recall for each class:** its diagonal cell over its *row*. Cat $\frac{8}{10} = 0.8$, dog $\frac{6}{10} = 0.6$, rabbit $\frac{9}{10} = 0.9$.

Each class is treated as "positive" in turn, with the other two as "negative". Dog is the weak class: 3 dogs were called rabbits, which also drags rabbit's precision down.

## Seeing example 2
<!-- bite: 373ff996-a120-4102-9c6e-47598241be57 -->

The diagonal holds the right answers. Each off-diagonal cell says which class was mistaken for which.

![A 3 by 3 confusion matrix for cat, dog and rabbit with 8, 6 and 9 on the diagonal. Accuracy 0.767. Precision: cat 0.889, dog 0.667, rabbit 0.75. Recall: cat 0.8, dog 0.6, rabbit 0.9.](../images/em-ex4-three-classes.svg)

## Gotchas
<!-- bite: 59f22aa6-6cee-4d04-9518-8ca2f208b45d -->

- Always compute metrics on the **validation/test set** (see [[03-train-val-test-splits|train-val-test-splits]]), never on training data — training-set metrics measure memorization, not generalization.
- On imbalanced classification data, accuracy alone can be actively misleading (the "always predict the majority class" trap above) — precision, recall, and F1 (or their per-class breakdowns) tell a much more honest story.
- A single aggregate metric can hide poor performance on an important minority subgroup of the data — worth checking metrics broken out by subgroup when different segments matter differently, not just the overall number.

## Check your understanding
<!-- bite: 2c6a2bac-4a4f-410c-adb7-05140e46e888 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4196b6c5" -->
   A disease test must not miss sick people. Which metric matters most?

   - [ ] Accuracy
   - [ ] Precision
   - [x] Recall

   <details><summary>Answer</summary>

   Recall, because a false negative (a sick person told they are fine) is the costly mistake.

   </details>

2. <!-- q: mcq id="b9fe3416" -->
   Which scikit-learn function gives the whole grid of predicted against actual classes?

   - [ ] `accuracy_score`
   - [x] `confusion_matrix`
   - [ ] `f1_score`

   <details><summary>Answer</summary>

   `confusion_matrix(y_true, y_pred)`. The other functions each return one number.

   </details>

3. <!-- q: open id="f7bf6a1c" -->
   A spam filter and a cancer-screening test are both binary classifiers. Which one should favour precision and which recall, and why?

   <details><summary>Answer</summary>

   The spam filter should favour precision: a false positive blocks a real email, which costs more than letting some spam through. The cancer test should favour recall: a false negative sends a sick patient home, which costs far more than a false alarm and a second test.

   </details>

## Check your understanding: worked problems
<!-- bite: c5392f36-6f3a-476e-8b74-07836f03b2c6 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="57d50915" answer="0.636364" accept="7/11" sigfigs="2" -->
   A three-class confusion matrix, rows actual and columns predicted:

   | | pred A | pred B | pred C |
   |---|---|---|---|
   | **actual A** | 5 | 1 | 0 |
   | **actual B** | 2 | 7 | 1 |
   | **actual C** | 0 | 3 | 5 |

   What is the precision for class B?

   <details><summary>Answer</summary>

   About 0.64. Precision divides by the column: $\frac{7}{1 + 7 + 3} = \frac{7}{11} \approx 0.636$.

   </details>

2. <!-- q: gap id="e6a07220" answers="0.9|90%;0.75|75%" -->
   Fill in the gaps. A filter has TP = 45, FP = 5 and FN = 15. Its precision is ___ and its recall is ___.

   <details><summary>Answer</summary>

   Precision = 45 / (45 + 5) = 0.9. Recall = 45 / (45 + 15) = 0.75. A careful filter: few false alarms, but a quarter of the positives missed.

   </details>

## Flashcards
<!-- bite: ebaf69ad-7848-44bb-a7ff-4615522a4f0c -->

1. <!-- card: id="17e9dc8f" --> Why can't you usually raise precision and recall together?

   <details><summary>Answer</summary>

   Catching more positives means saying Yes more often, which brings more false alarms. So one usually goes down as the other goes up.

   </details>

2. <!-- card: id="c011aaa3" --> Why is the F1-score lower than the plain average when precision or recall is weak?

   <details><summary>Answer</summary>

   F1 is a harmonic mean, which pulls towards the smaller number. A model can't hide a poor recall behind a great precision.

   </details>

3. <!-- card: id="02eef9fb" --> In a confusion matrix with rows as actual and columns as predicted, how do you find one class's precision and recall?

   <details><summary>Answer</summary>

   Precision: its diagonal cell divided by its column total. Recall: its diagonal cell divided by its row total.

   </details>

4. <!-- card: id="effb4b11" --> How do you find accuracy from a confusion matrix with more than two classes?

   <details><summary>Answer</summary>

   Add the diagonal cells and divide by the total number of predictions.

   </details>

5. <!-- card: id="a5475d4b" --> Why must metrics be measured on the test set, not the training set?

   <details><summary>Answer</summary>

   Training-set metrics measure how well the model memorised, not how well it generalises to new data.

   </details>

6. <!-- card: id="81769370" --> Why check metrics for each subgroup, not just overall?

   <details><summary>Answer</summary>

   One overall number can hide poor performance on a small but important group.

   </details>

7. <!-- card: id="1c1a0e6b" --> Name the four scikit-learn functions for accuracy, precision, recall and F1.

   <details><summary>Answer</summary>

   `accuracy_score`, `precision_score`, `recall_score` and `f1_score`, each called with `(y_true, y_pred)`.

   </details>

## Before moving on
<!-- bite: bba119d7-8b7c-4e15-be5b-dc7171578000 -->

Precision and recall pull against each other, and F1, a harmonic mean, can't hide a weak one behind a strong one. With more than two classes, each class's precision divides its diagonal cell by its column, and its recall by its row.

**Next:** [[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]]. These metrics judge the final yes/no answer. Next is a metric that judges the model's probabilities: log loss.

## About this lesson
<!-- bite: a54b8ea3-f002-4a87-8939-2dc97c3852e6 -->

**Level:** Intermediate. **Covers:** the precision/recall trade-off with two spam filters, the metrics in scikit-learn, confusion matrices with more than two classes with a worked example, and gotchas. Part 2 of 5 on evaluation metrics. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_eval_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
