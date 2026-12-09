---
id: 8cb2d74f-51b9-4f8d-8fa5-a9b4b5e1553d
---

# Parametric and Non-Parametric Classifiers 3: Training, Testing and Kappa

Comparing classifiers fairly means testing them on data they haven't seen and scoring them with the same measures.

## Before you start
<!-- bite: 577507c5-e3a9-483d-910e-b36d0825b9e5 -->

Read [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2|Parametric and Non-Parametric Classifiers 2]] first. It helps to have met the confusion matrix in [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]].

After this lesson you will be able to:

1. draw the process of supervised classification, including its four test options;
2. compute Cohen's kappa from a confusion matrix, and say why it is more honest than accuracy.

## What this lesson covers
<!-- bite: 7267e530-823c-4a0c-8da5-325a489c5901 -->

[[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2|Parametric and Non-Parametric Classifiers 2]] compared a parametric and a non-parametric classifier on one point. Real comparisons use whole datasets, and the course paper (Kumar and Sahoo, 2012) does exactly that: it trains two parametric and two non-parametric classifiers on a real dataset, using the WEKA data-mining tool, and compares them.

To read that paper properly, you need its process and its four measures. This lesson covers the process, the test options and the first measure, kappa; Parametric and Non-Parametric Classifiers 4 covers the rest and the paper's results.

## Think of it like this
<!-- bite: e67846c3-bd1a-4a26-adde-d6f8b585f5db -->

Two students are preparing for an exam. One memorises the answers to last year's paper word for word. The other actually learns the topics. If you test them on last year's paper, the memoriser scores 100% and looks like a genius. Test them on a *new* paper, and the memoriser falls apart while the other student does fine. To know who really learned, you must test on questions they haven't seen.

**Where the analogy stops working.** A student who memorised knows they're bluffing. A classifier has no idea; it reports its training score as confidently as its real one, so it's entirely up to you to test it properly.

## The process of supervised classification
<!-- bite: f1a1a4e5-f040-4e7e-8d85-5d7a98e88738 -->

The course paper gives this process for building a supervised classifier:

![The process of supervised classification: problem, data identification, data preprocessing, training set, classifier selection, training, evaluation on test data using one of four test options, then if good enough the classifier, otherwise parameter tuning and back to training.](../images/pr-supervised-process.svg)

## The process, step by step
<!-- bite: c98a48c0-e52f-4c8f-9f89-6985fe20e3e1 -->

Here's what each box in that picture means:

1. **Problem**: decide what you're classifying.
2. **Data identification**: find the data that bears on it.
3. **Data preprocessing**: clean and transform it.
4. **Training set**: set aside the data to learn from.
5. **Classifier selection**: choose a classifier.
6. **Training**: fit it to the training set.
7. **Evaluation of the test set**: measure how well it does.
8. **Result**: if it's good enough, you have your classifier. If not, **parameter tuning** and back to training.

The paper also lists the general stages of a classification task: data acquisition, data preprocessing, data presentation, decision making and performance evaluation.

## The four test options
<!-- bite: 6a117f73-1c9e-4b75-81b0-e74f3ab00223 -->

Step 7 can be done four ways in WEKA, and the paper's whole argument turns on which one you choose:

1. **Use training set**: test on the same data the classifier was trained on.
2. **Supplied test set**: test on a separate set of data you provide.
3. **Cross-validation**: split the data into, say, 10 parts (**folds**). Train on 9 and test on the 10th, ten times over, so every part is tested once by a model that didn't see it. Average the ten scores. This is **10-fold cross-validation**.
4. **Percentage split**: train on one percentage of the data (say 66%) and test on the rest.

Options 2, 3 and 4 all test on data the model hasn't seen. Option 1 doesn't. Remember the everyday picture.

## Measure 1: Cohen's kappa
<!-- bite: 2ef4efdf-83a5-4c57-ad22-5ca2d65a5956 -->

**Kappa** measures how well the predictions agree with the true classes, *after removing the agreement you'd get by luck*. The paper says it runs from 0 to 1: 1 is perfect agreement, 0 is no better than chance, 0.40–0.59 is moderate, 0.60–0.79 substantial, and above 0.80 outstanding.

In words: kappa is how much better than chance the classifier did, divided by how much better than chance it *could* have done.

$$\kappa = \frac{p_o - p_e}{1 - p_e}$$

where $p_o$ is the fraction of predictions that are correct and $p_e$ is the fraction you'd expect to be correct by chance.

## Seeing kappa as two gaps
<!-- bite: dd8598f8-25f2-43aa-b246-64b18e934ec8 -->

![Kappa as two gaps on the accuracy scale from 0 to 1, for a classifier with observed agreement 0.70 and chance agreement 0.50. The gain over chance is 0.70 − 0.50 = 0.20. The most it could have gained is 1 − 0.50 = 0.50. Kappa is the first gap over the second: 0.20 / 0.50 = 0.40](../images/sweep-pnp-kappa-line.svg)

For the classifier in the next section: chance alone gets 0.50 right and it gets 0.70 right. It gained 0.20 out of the 0.50 it could have gained, so $\kappa = 0.40$.

## Computing kappa
<!-- bite: 2cba1b37-0f87-43d5-a71c-1f529e5e2bd1 -->

A classifier is tested on 100 cases. Its confusion matrix: 40 true positives, 10 false negatives, 20 false positives, 30 true negatives.

1. **Observed agreement:** $p_o = (40 + 30) / 100 = 0.70$.
2. **Chance agreement.** 50 cases are really positive (40 + 10) and the classifier said "positive" 60 times (40 + 20). 50 are really negative and it said "negative" 40 times. So $p_e = (50 \times 60 + 50 \times 40) / 100^2 = (3{,}000 + 2{,}000) / 10{,}000 = 0.50$.
3. **Kappa:** $\kappa = (0.70 - 0.50) / (1 - 0.50) = 0.20 / 0.50 = \mathbf{0.40}$.

The classifier is 70% accurate, but half of that could happen by luck, so its kappa is a merely moderate 0.40. That's why kappa is more honest than plain accuracy.

## Kappa worked example 2: the lazy classifier
<!-- bite: 167af852-5d16-4284-b0ab-733a2a294cbe -->

100 cases, but only 10 are positive. A lazy classifier says "negative" every time: 0 true positives, 10 false negatives, 0 false positives, 90 true negatives.

1. **Observed agreement:** $p_o = \frac{0 + 90}{100} = 0.90$. That is 90% accurate.
2. **Chance agreement:** it said "positive" 0 times and "negative" 100 times. $p_e = \frac{10 \times 0 + 90 \times 100}{100^2} = \frac{9{,}000}{10{,}000} = 0.90$.
3. **Kappa:** $\kappa = \frac{0.90 - 0.90}{1 - 0.90} = 0$.

90% accurate, kappa 0. It never found a single positive, and kappa sees straight through the accuracy.

## Seeing kappa example 2
<!-- bite: 32dc0858-8e21-4c8c-af3f-ae5c4c88f64f -->

The whole left column is empty: it never said "positive".

![Confusion matrix of a classifier that always says negative: TP 0, FN 10, FP 0, TN 90. Observed agreement 0.9, chance agreement 0.9, kappa 0.](../images/pnp2-ex2-kappa-lazy.svg)

## Kappa worked example 3: worse than chance
<!-- bite: 05aeb7f2-24b2-4149-9dcd-e6723fbb2e15 -->

100 cases, 50 positive. A badly broken classifier gets 10 true positives, 40 false negatives, 40 false positives and 10 true negatives.

1. $p_o = \frac{10 + 10}{100} = 0.20$.
2. 50 are positive and it said "positive" 50 times; the same for negative. $p_e = \frac{50 \times 50 + 50 \times 50}{100^2} = 0.50$.
3. $\kappa = \frac{0.20 - 0.50}{1 - 0.50} = \frac{-0.30}{0.50} = -0.6$.

The paper's scale starts at 0, but kappa can go below it. Negative means it does worse than guessing with the same totals: flip its answers and it would be good.

## Seeing kappa example 3
<!-- bite: 10c64f32-a52a-4669-b79e-c799fee2e2bf -->

Most of the cases sit in the red, wrong cells.

![Confusion matrix of a classifier that does worse than luck: TP 10, FN 40, FP 40, TN 10. Observed agreement 0.2, chance agreement 0.5, kappa −0.6.](../images/pnp2-ex3-kappa-negative.svg)

## Terms used in this lesson
<!-- bite: 8aa4afa5-bc7b-43bb-afcd-7d902f7e3acb -->

1. **Test option**: This is the way a classifier is evaluated: on the training set, a supplied test set, by cross-validation or by a percentage split.
2. **Cross-validation**: This is splitting the data into $k$ folds and, $k$ times, training on all but one fold and testing on the one left out, then averaging the scores.
3. **Cohen's kappa ($\kappa$)**: This is the agreement between predictions and true classes after removing the agreement expected by chance: $(p_o - p_e) / (1 - p_e)$.

## Common pitfalls and traps
<!-- bite: 4aadac27-613c-4e30-af4e-a85523074e07 -->

- **Reading kappa like accuracy.** A 70% accurate classifier can have a kappa of only 0.40, because chance alone would give 50%.
- **Trusting a high accuracy on unbalanced data.** A classifier that always says "negative" on 90% negative data is 90% accurate with a kappa of 0.

## Check your understanding
<!-- bite: 8435c186-2ad5-4f76-9893-dfa08fcbe913 -->

Try each one before you open the answer.

1. <!-- q: exact id="9ae3da52" answer="0.8" accept="0.80" -->
   A classifier is tested on 100 cases: 45 true positives, 5 false negatives, 5 false positives and 45 true negatives. What is its kappa?

   <details><summary>Answer</summary>

   $p_o = (45 + 45)/100 = 0.9$. There are 50 real positives and 50 predicted positives, and 50 real and 50 predicted negatives, so $p_e = (50 \times 50 + 50 \times 50)/10{,}000 = 0.5$. $\kappa = (0.9 - 0.5)/(1 - 0.5) = 0.8$.

   </details>

2. <!-- q: mcq id="a0c13c38" -->
   Which test options evaluate a classifier on data it was not trained on? (choose all that apply)

   - [ ] Use training set
   - [x] Supplied test set
   - [x] Cross-validation
   - [x] Percentage split

   <details><summary>Answer</summary>

   Supplied test set, cross-validation and percentage split. "Use training set" tests on the training data itself.

   </details>

3. <!-- q: mcq id="083898df" -->
   On the paper's scale, what is a kappa of 0.65?

   - [ ] Moderate
   - [x] Substantial
   - [ ] Outstanding

   <details><summary>Answer</summary>

   Substantial: 0.60–0.79. Moderate is 0.40–0.59 and outstanding is above 0.80.

   </details>

## Check your understanding: worked problems
<!-- bite: b2af30e6-5140-4626-ab5a-6387ed408342 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9b6d0e3f" answer="0.6" accept="0.60|3/5" -->
   A classifier on 100 cases has 40 true positives, 10 false negatives, 10 false positives and 40 true negatives. What is its kappa?

   <details><summary>Answer</summary>

   0.6. $p_o = \frac{80}{100} = 0.8$. 50 are positive and it said "positive" 50 times, so $p_e = \frac{50 \times 50 + 50 \times 50}{10{,}000} = 0.5$. $\kappa = \frac{0.8 - 0.5}{0.5} = 0.6$.

   </details>

2. <!-- q: mcq id="d83a5b16" -->
   A classifier on 200 cases, 20 of them positive, says "negative" for all 200. What are its accuracy and kappa?

   - [ ] Accuracy 0.9, kappa 0.9
   - [x] Accuracy 0.9, kappa 0
   - [ ] Accuracy 0.1, kappa 0

   <details><summary>Answer</summary>

   Accuracy 0.9 and kappa 0. $p_o = \frac{180}{200} = 0.9$. It never says "positive", so $p_e = \frac{20 \times 0 + 180 \times 200}{200^2} = 0.9$, and $\kappa = \frac{0.9 - 0.9}{0.1} = 0$.

   </details>

## Before moving on
<!-- bite: 48365335-3046-435c-b78e-abfd362875fc -->

You're done when you can draw the supervised classification process with its four test options and compute kappa by hand.

Recap: the process runs problem → data → preprocessing → training set → classifier selection → training → evaluation → tune or finish. Test options are use training set, supplied test set, cross-validation and percentage split; only the last three test on unseen data. Kappa removes the agreement you'd get by chance, so a lazy classifier scores 0.

**Next:** [[machine-learning/06-classical-ml/38-parametric-and-non-parametric-classifiers-4|Parametric and Non-Parametric Classifiers 4]]. Kappa counts right and wrong answers. Next: MAE, RMSE and ROC area, and what the course paper's results really show.

## About this lesson
<!-- bite: eb9afe05-fcc8-402d-bbd1-86402258801b -->

**Level:** intermediate. Lesson 37 of the classical ML section, part 3 of 4 on parametric and non-parametric classifiers. It covers the process of supervised classification, the four test options, and kappa with three worked examples (including a lazy classifier and a negative kappa). Split from the longer lesson on 2026-12-04, so each part fits one sitting.

**Source:** Y. Kumar and G. Sahoo, *Analysis of Parametric & Non Parametric Classifiers for Classification Technique using WEKA*, International Journal of Information Technology and Computer Science, 2012 (figure 2 and section III), the paper SSG 518 uses for weeks 8–9. The worked kappa examples are computed and asserted by `scripts/diagrams/ml_pattern_recognition.py` and `scripts/diagrams/ml_more_examples_4.py`.
