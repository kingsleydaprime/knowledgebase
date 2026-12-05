---
id: a5b29cda-188d-442c-bc4a-db57a042839e
---

# Overfitting and Regularization 1: Over-fitting and Under-fitting

A model can do well on its training data and still fail on new data. But why? That's overfitting.

## Before you start
<!-- bite: 142122be-5703-4442-84df-22c95fedf900 -->

You should know why we keep a test set ([[machine-learning/03-working-with-data/03-train-val-test-splits|Train/Val/Test Splits]]) and how to calculate MSE ([[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]).

After this lesson you will be able to:

- say what it means for a model to generalize;
- spot over-fitting and under-fitting from training and test scores;
- work out the gap between training and test scores, and the training and test MSE, to diagnose a model.

## What overfitting is
<!-- bite: 4baeb17f-972f-4987-8043-636a9d673157 -->

Over-fitting occurs when you fit a model too closely to the particularities of the training set and obtain a model that works well on the training set but is not able to generalize to new data. Under-fitting is the opposite: the model is too simple to capture patterns.

Next: generalizing, overfitting and underfitting side by side.

## Generalizing, Overfitting and Underfitting
<!-- bite: 2715c3b9-6b06-443a-9307-904279c45f23 -->

After we train a supervised model, the real question is: does it work on data it has never seen? That is what these words are about.

If a model is able to make accurate predictions on unseen data, we say it is able to **generalize** from the training set to the test set.

- **Over-fitting** occurs when you fit a model too closely to the particularities of the training set and obtain a model that works well on the training set but is not able to generalize to new data.
- **Under-fitting** occurs when the model is too simple to capture patterns.

## Under-fitting vs over-fitting
<!-- bite: 22e02181-4cd7-453b-a91e-be4572b59739 -->

The two failures side by side, and how model complexity moves you between them.

You'll also see these two failures called high bias and high variance. But what do those mean? High bias: the model is stuck on an idea of the data that's too simple. High variance: the model changes a lot depending on which training examples it happened to see.

|  | Under-fitting | Over-fitting |
| --- | --- | --- |
| Also called | High Bias | High variance |
| The model's prediction line | Does not cover all data points | Fits the training data perfectly, including noise and outliers |

**Trade-off of model complexity against training and test accuracy:** as the model gets more complex (going from under-fitting to over-fitting), the training accuracy keeps going up. The test (generalization) accuracy goes up at first, then starts to drop. The best model is at the top of the test accuracy curve.

> **Note:** Any intuition derived from datasets with few features (also called low dimensional datasets) might not hold in datasets with many features (high dimensional datasets).

## Seeing under- and over-fitting
<!-- bite: 2cbf041c-6886-45fd-ae56-38dfa6760317 -->

The same ten noisy points fitted three ways. The straight line is too simple and misses the pattern. The middle curve follows it. The right-hand curve goes through every point, noise included, and swings wildly between them.

![Ten noisy points fitted three ways: a straight line that misses the curve (under-fitting), a smooth curve that follows it (good fit), and a wiggly curve through every point (over-fitting).](../images/under-good-over-fit.svg)

## Recognizing it
<!-- bite: 115c9d4e-83af-4416-b2b3-d857aa4cb798 -->

To spot it, we watch the loss. But what is loss? It's a number for how wrong the model is on a set of examples, and training keeps trying to make it smaller. Each pass over the whole training set is called an epoch.

The textbook signature: training loss keeps dropping while validation loss flattens out or starts rising.

![Training loss in blue keeps falling, while validation loss in orange falls to a minimum at about epoch 4 and then rises again; a dashed line at the minimum marks where overfitting starts.](../images/overfitting-loss-curves.svg)

That growing gap between training and validation performance (see [[03-train-val-test-splits|train-val-test-splits]] and [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|evaluation-metrics]]) is overfitting in numeric form — the model is still improving at fitting training data, but that improvement has stopped transferring to unseen data.

## The opposite failure — underfitting
<!-- bite: c0810a5c-18f1-438c-849f-e2a37d5bb434 -->

A model that performs poorly on *both* training and validation data isn't overfitting — it's **underfitting**: too simple, or not trained long enough, to capture the real pattern in the data at all. The fix for underfitting (bigger model, more training, better features) is often the opposite of the fix for overfitting, so correctly diagnosing which one is happening matters before reaching for a fix.

## Worked example 1: diagnosing three models
<!-- bite: 83715f6f-59cb-48ac-83f7-69a251cdf68f -->

Three models are trained on the same data. Their accuracies:

| Model | Training accuracy | Test accuracy |
| --- | --- | --- |
| A | 0.62 | 0.60 |
| B | 0.90 | 0.87 |
| C | 1.00 | 0.71 |

**Step 1: find each gap**, training accuracy minus test accuracy.

- A: $0.62 - 0.60 = 0.02$
- B: $0.90 - 0.87 = 0.03$
- C: $1.00 - 0.71 = 0.29$

Next: what those gaps mean.

## Worked example 1, continued: reading the gaps
<!-- bite: 80df03f8-4a3a-4b4e-b3bf-21590c14a9b0 -->

The gaps were A 0.02, B 0.03 and C 0.29. **Step 2: read each gap together with the scores.**

- A has a small gap, but both scores are low. It is too simple to learn the pattern: **under-fitting**.
- B has a small gap and both scores are high: a **good fit**.
- C is perfect on the training data and much worse on the test data. It has memorised the training set: **over-fitting**.

Choose B. A small gap alone isn't enough: the scores must be high too.

## Seeing example 1
<!-- bite: 3b411adb-b96f-4b73-9e1d-6e8a54dfda4a -->

Train and test bars side by side. Look at the height of both, then at the gap.

![Model A: training 0.62, test 0.60, under-fitting. Model B: 0.90 and 0.87, a good fit. Model C: 1.00 and 0.71, a gap of 0.29, over-fitting.](../images/of-ex1-diagnose.svg)

## Worked example 2: training and test error for three fits
<!-- bite: 6fa24e25-db03-4f74-a4b0-6776fa76f1b2 -->

Four training points: (1, 3), (2, 4), (3, 8), (4, 9). Two test points: (1.5, 4.5) and (3.5, 7.5). Three models, scored with MSE:

- **Always 6**, the mean of the training $y$ values. Training errors $-3, -2, 2, 3$, so training MSE $= \frac{9 + 4 + 4 + 9}{4} = 6.5$. Test errors $-1.5, 1.5$, so test MSE $= \frac{2.25 + 2.25}{2} = 2.25$.
- **The line $y = 2x + 1$.** It predicts 3, 5, 7, 9: errors $0, -1, 1, 0$, training MSE $= \frac{2}{4} = 0.5$. At the test points it predicts 4 and 8: errors $0.5, -0.5$, test MSE $= 0.25$.
- **A cubic curve through all four training points.** Training MSE $= 0$. But at the test points it predicts 2.75 and 9.25: errors $1.75, -1.75$, test MSE $= \frac{3.0625 + 3.0625}{2} \approx 3.06$.

The cubic is perfect on the training data and the worst of the three on the test data, even worse than always guessing 6. That is over-fitting. Always 6 is poor everywhere: under-fitting. The line is the good fit.

## Seeing example 2
<!-- bite: b9069880-c8a8-4445-887a-a12b25a651c3 -->

The same seven points, fitted three ways.

![Four training points and two test points. Always guessing 6: training MSE 6.5, test 2.25. The line 2x + 1: training 0.5, test 0.25. A cubic through every training point: training 0, test 3.06.](../images/of-ex2-train-test-mse.svg)

## Check your understanding
<!-- bite: 1938ed4b-2b21-4831-b756-3a2135c9491e -->

Try each one before you open the answer.

1. <!-- q: mcq id="5e8b9072" -->
   Model A: 98% training accuracy, 60% test accuracy. Model B: 85% and 82%. Which is better?

   - [ ] Model A
   - [x] Model B

   <details><summary>Answer</summary>

   Model B. What matters is the test accuracy, the score on unseen data. Model A's big gap means it has memorized the training data (over-fitting).

   </details>

2. <!-- q: gap id="8f442e83" answers="bias;variance" -->
   Fill in the gaps. Under-fitting is also called high ___, and over-fitting is also called high ___.

   <details><summary>Answer</summary>

   Under-fitting is high bias. Over-fitting is high variance.

   </details>

3. <!-- q: open id="f5c262e1" -->
   Describe what the training loss and validation loss curves look like once a model starts over-fitting.

   <details><summary>Answer</summary>

   Training loss keeps falling, but validation loss bottoms out and then starts rising. The growing gap between them means the model is still getting better at the training data, but that no longer carries over to unseen data.

   </details>

4. <!-- q: sketch id="8086ff85" -->
   Without looking back, sketch the training loss and validation loss of a model that starts to overfit. Label both curves and mark where overfitting starts.

   <details><summary>Answer</summary>

   ![Training loss keeps falling, while validation loss falls to a minimum and then rises again; a dashed line at the minimum marks where overfitting starts.](../images/overfitting-loss-curves.svg)

   What to check:
   - Both curves start high and fall at first.
   - Training loss keeps falling all the way.
   - Validation loss reaches a lowest point, then rises, and overfitting starts at that lowest point (where early stopping would stop).
   - The gap between the curves grows after that point.

   </details>

## Check your understanding: worked problems
<!-- bite: 1812380c-2756-43c3-8ff5-8adba423ca95 -->

Work each one out on paper first, then type your answer.

1. <!-- q: mcq id="f33f255f" -->
   A model scores 0.58 accuracy on its training data and 0.57 on its test data. What is wrong with it?

   - [ ] It is over-fitting
   - [x] It is under-fitting
   - [ ] Nothing, because the gap is small

   <details><summary>Answer</summary>

   It is under-fitting. The gap is only $0.58 - 0.57 = 0.01$, but both scores are low: the model is too simple to learn the pattern.

   </details>

2. <!-- q: gap id="bdfad3d0" answers="1.25|5/4;over-fitting|overfitting|over fitting" -->
   Fill in the gaps. A model has training MSE 0. On four test points the actual values are 6, 7, 7 and 11, and it predicts 5, 7, 9 and 11. Its test MSE is ___, so the model is ___.

   <details><summary>Answer</summary>

   The errors are 1, 0, 2 and 0, so test MSE $= \frac{1 + 0 + 4 + 0}{4} = 1.25$. Perfect on training and clearly worse on test: over-fitting.

   </details>

## Before moving on
<!-- bite: c889b581-47f5-4da1-ad26-399e043323ee -->

A model generalizes when it predicts unseen data accurately. Compare its training and test scores: low on both is under-fitting; high on training but much lower on test is over-fitting. As a model gets more complex, training accuracy keeps rising, but test accuracy rises and then falls. The best model sits at the top of the test curve.

**Next:** [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]]. You can now spot over-fitting. Next come the ways to stop it, called regularization.

## About this lesson
<!-- bite: d868e5f0-9088-4871-acff-ec9d51b05eaa -->

**Level:** Intermediate. **Covers:** generalizing, over-fitting and under-fitting and how to recognise them, with two worked examples (three models diagnosed from their accuracy gaps, and training and test MSE for three fits). Part 1 of 2 on overfitting and regularization. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_validation_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
