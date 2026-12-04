---
id: c83dabe3-dd68-4fc1-b014-a4183932a5a6
---

# Parametric and Non-Parametric Classifiers 4: MAE, RMSE and the Paper's Results

MAE and RMSE measure how far off a classifier's probabilities are, and the course paper shows why a training-set score can't be trusted.

## Before you start
<!-- bite: 80a2ee30-9fa7-4146-b088-562645f32b2e -->

Read [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-3|Parametric and Non-Parametric Classifiers 3]] first: you need the test options and kappa.

After this lesson you will be able to:

1. compute MAE and RMSE from a list of errors, or from probabilities and true classes;
2. say what ROC area summarises;
3. describe the course paper's experiment and its results;
4. explain why the paper's "use training set" results are misleading, and which results to trust.

## What MAE, RMSE and ROC area are
<!-- bite: 0ffe5cc8-be84-43a4-94d9-ad4859adaffc -->

Kappa counts right and wrong answers. When a classifier gives probabilities, we can also measure how far off each one is: that is MAE and RMSE. ROC area sums up how well it separates the classes. With all four measures, we can read the course paper's results, and spot its problem.

Next: MAE and RMSE, then ROC area, then the paper.

## Measures 2 and 3: MAE and RMSE
<!-- bite: 8ae7e973-816b-4e01-8320-7f5583626b00 -->

When a classifier outputs a probability, such as "0.9 chance of class 1", each prediction has an error: the gap between the probability and the true answer (1 or 0).

1. **MAE (mean absolute error)** is the sum of the absolute errors divided by the number of predictions.
2. **RMSE (root mean square error)** is the square root of the average squared error. Squaring punishes big errors more than small ones.

For both, smaller is better. Example: four predictions with errors 0.1, 0.4, 0.2 and 0.3.

1. MAE = (0.1 + 0.4 + 0.2 + 0.3) / 4 = **0.25**.
2. RMSE = $\sqrt{(0.01 + 0.16 + 0.04 + 0.09)/4} = \sqrt{0.075} \approx$ **0.274**.

RMSE is a bit larger than MAE because the 0.4 error counts extra when squared.

## MAE and RMSE worked example 2: one big error
<!-- bite: fa401bf7-9709-406d-897b-5ff94e5405be -->

Four predictions with errors 0.1, 0.1, 0.1 and 0.9.

1. MAE $= \frac{0.1 + 0.1 + 0.1 + 0.9}{4} = \frac{1.2}{4} = 0.3$.
2. RMSE $= \sqrt{\frac{0.01 + 0.01 + 0.01 + 0.81}{4}} = \sqrt{0.21} \approx 0.458$.

The MAE is 0.3, but the RMSE is 0.458, much higher, because the one big error, squared to 0.81, takes over. When RMSE is much bigger than MAE, look for a few large mistakes.

## Seeing MAE and RMSE example 2
<!-- bite: 0eaf3c14-c7f9-463d-9e2e-0a4996caa9d6 -->

One tall bar lifts the RMSE line well above the MAE line.

![Errors 0.1, 0.1, 0.1 and 0.9 as bars. The MAE line sits at 0.3 and the RMSE line at 0.458, pulled up by the one big error.](../images/pnp2-ex4-one-big-error.svg)

## MAE and RMSE worked example 3: from probabilities
<!-- bite: fce85b44-12be-492a-b3de-8fa184cf7563 -->

Usually you get probabilities, not errors. A classifier gives the probabilities 0.9, 0.2, 0.6 and 0.7 of class 1, and the true classes are 1, 0, 0 and 1.

**Errors** = |true − probability|: $|1 - 0.9| = 0.1$, $|0 - 0.2| = 0.2$, $|0 - 0.6| = 0.6$, $|1 - 0.7| = 0.3$.

1. MAE $= \frac{0.1 + 0.2 + 0.6 + 0.3}{4} = 0.3$.
2. RMSE $= \sqrt{\frac{0.01 + 0.04 + 0.36 + 0.09}{4}} = \sqrt{0.125} \approx 0.354$.

Same MAE as example 2, but a smaller RMSE: the errors are more even, with no single 0.9.

## Seeing MAE and RMSE example 3
<!-- bite: ddbb4b49-4be2-44ea-8f8e-b0abb5fa438e -->

The errors are more even, so the two lines sit closer together.

![Errors 0.1, 0.2, 0.6 and 0.3 from probabilities 0.9, 0.2, 0.6, 0.7 against true classes 1, 0, 0, 1. MAE 0.3, RMSE 0.354.](../images/pnp2-ex5-from-probabilities.svg)

## Measure 4: ROC area
<!-- bite: 007d4eac-9ae7-4499-ad43-198a412fe2b5 -->

The **ROC area** (area under the ROC curve) summarises how well a classifier separates the classes across every possible decision threshold. The paper explains that by default a binary classifier predicts a class when its probability is 0.5 or more; moving that threshold, say to 0.7, makes fewer positive predictions and changes the confusion matrix. The ROC curve plots the trade-off across all thresholds. The area runs from 0 to 1; 0.5 is no better than guessing and 1 is perfect. [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|Evaluation Metrics 4]] draws the curve.

## The paper's experiment
<!-- bite: c63f86f7-2629-4ada-8999-deb784d98b47 -->

The paper uses a breast-feeding dataset from the US National Longitudinal Survey of Youth: 927 first-born children, with 10 attributes about the mother and birth, such as the mother's age, education, and whether she smoked or was in poverty. It compares four classifiers:

1. **Parametric** (in the paper's terms): naive Bayes and Bayesian network.
2. **Non-parametric** (in the paper's terms): multilayer perceptron (MLP) and logistic regression.

It tests each one twice: with "use training set" and with 10-fold cross-validation.

## The paper's results
<!-- bite: 37c9661d-0e90-4b84-b34c-293c99b6f046 -->

Here are the paper's figures for kappa:

| Classifier | Kappa, use training set | Kappa, 10-fold cross-validation |
|---|---|---|
| Naive Bayes | 0.2724 | 0.1165 |
| Bayesian net | 0.2724 | 0.1165 |
| Logistic regression | 0.2232 | 0.1165 |
| Multilayer perceptron | **0.9144** | **0.045** |

The paper concludes that the "use training set" method performs better than 10-fold cross-validation, and that the MLP performs best of all.

Before reading on, look at the MLP row. What do you think happened?

## What the results really show
<!-- bite: 46c04556-07e4-4ef2-b980-541fb3259bce -->

The MLP scored an "outstanding" 0.91 kappa on the data it was trained on, and a nearly worthless 0.045 on data it hadn't seen. That's the memorising student from the everyday picture. A neural network has enough weights to memorise 927 examples, so it learned the training set, not the pattern. This is **overfitting**.

So the "use training set" method didn't *perform* better. It *flattered* every classifier, by marking them on questions they'd already seen. The 10-fold cross-validation numbers are the honest ones, and they say something quite different: all four classifiers do poorly on this dataset (kappa around 0.1 or below), and the MLP does worst.

## Two more things to notice
<!-- bite: 73479e98-8ae2-41e3-87f3-94a7c566658d -->

The table shows two more things worth noticing:

1. Naive Bayes and the Bayesian net scored exactly the same. The paper notes it without explaining; most likely WEKA's Bayesian net learned the same structure as naive Bayes here.
2. The paper's comparison can't show parametric beating non-parametric or the reverse: with honest testing, the differences are tiny and the dataset is simply hard.

The lesson for every classifier you'll ever build: **report the score on unseen data.** A training-set score tells you about memory, not about skill. [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]] covers how to prevent it.

## Terms used in this lesson
<!-- bite: 298e4bbd-d8b2-4ac1-98e0-1745539a2443 -->

1. **MAE (mean absolute error)**: The letters stand for those words. It's the average size of the errors.
2. **RMSE (root mean square error)**: The letters stand for those words. It's the square root of the average squared error, which punishes large errors more.
3. **ROC area**: This is the area under the ROC curve, summarising how well a classifier separates the classes across all thresholds. 0.5 is guessing; 1 is perfect.
4. **Overfitting**: This is when a model learns its training examples, including their noise, so well that it does badly on new data.
5. **WEKA**: This is a free data-mining tool with many ready-made classifiers, used in the course paper.

## Common pitfalls and traps
<!-- bite: e01fc8d8-d651-49be-ab35-add0f36aef36 -->

- **Trusting a training-set score.** It measures memory, not skill. The paper's MLP went from 0.91 to 0.045.
- **Forgetting which way MAE and RMSE go.** Smaller is better for both. Bigger is better for kappa and ROC area.

## Check your understanding
<!-- bite: 79cdcba6-773c-42f5-a6ea-7d64aeeaa216 -->

Try each one before you open the answer.

1. <!-- q: exact id="912255e8" answer="0.25" -->
   Four predictions have errors 0.2, 0.2, 0.6 and 0.0. What is the MAE?

   <details><summary>Answer</summary>

   (0.2 + 0.2 + 0.6 + 0.0) / 4 = 1.0 / 4 = 0.25.

   </details>

2. <!-- q: exact id="3a209308" answer="0.331662" sigfigs="2" -->
   Four predictions have errors 0.2, 0.2, 0.6 and 0.0. What is the RMSE?

   <details><summary>Answer</summary>

   About 0.33. $\sqrt{\frac{0.04 + 0.04 + 0.36 + 0}{4}} = \sqrt{0.11} \approx 0.332$. It is bigger than the MAE, 0.25, because the 0.6 error counts extra when squared.

   </details>

3. <!-- q: open id="1d273b8d" -->
   In the course paper, the multilayer perceptron had a kappa of 0.9144 with "use training set" and 0.045 with 10-fold cross-validation. The paper concludes that "use training set" performs better. What's wrong with that conclusion?

   <details><summary>Answer</summary>

   "Use training set" tests the classifier on the same examples it learned from, so it measures how well it memorised them, not how well it handles new data. The MLP overfitted: it memorised the 927 training examples (0.91) but did almost no better than chance on unseen data (0.045). Cross-validation tests on data each model hasn't seen, so its numbers are the honest ones. The right conclusion is that the MLP overfits badly and all four classifiers perform poorly on this dataset.

   </details>

## Check your understanding: worked problems
<!-- bite: 1daa1dba-f7e8-4b2f-8d57-8ca5b1989a8d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="2c47f8a1" answer="0.547723" sigfigs="2" -->
   Four predictions have errors 0.2, 0.4, 0.6 and 0.8. What is the RMSE?

   <details><summary>Answer</summary>

   About 0.55. $\sqrt{\frac{0.04 + 0.16 + 0.36 + 0.64}{4}} = \sqrt{\frac{1.2}{4}} = \sqrt{0.3} \approx 0.548$. (The MAE is 0.5.)

   </details>

## Before moving on
<!-- bite: f901ffc1-3e82-4fdf-b10e-26b96b119fba -->

You're done when you can compute MAE and RMSE by hand, say what ROC area measures, and explain why the paper's training-set results can't be trusted.

Recap: MAE and RMSE measure probability errors, and RMSE punishes big ones more; ROC area summarises separation. In the course paper, the MLP's kappa fell from 0.91 on training data to 0.045 under cross-validation: overfitting, not good performance.

That completes the classical ML section, and the SSG 518 pattern-recognition topics (the whole course is mapped week by week in the [[artificial-intelligence/index|Artificial Intelligence]] subject index). Every model so far has been a fixed recipe: a distance, a tree, a table of probabilities, a line. A neural network is many small linear models stacked in layers, built from vectors and matrices and trained with derivatives. **Next:** [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/01-vectors|Vectors]] starts that maths.

## Related
<!-- bite: 89b34b64-72d4-4bc2-9b19-d0b0d84f4544 -->

- [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]]: cross-validation and tuning in depth.
- [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]] and [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]]: what went wrong for the MLP, and how to prevent it.

## About this lesson
<!-- bite: 0ce1f050-68a9-4722-a5af-6b3284566146 -->

**Level:** intermediate. Lesson 37 of the classical ML section, part 4 of 4 on parametric and non-parametric classifiers. It covers MAE and RMSE (three worked examples, including errors from probabilities), ROC area, and a critical reading of the course paper's results. Split from the longer lesson on 2026-12-04, so each part fits one sitting.

**Source:** Y. Kumar and G. Sahoo, *Analysis of Parametric & Non Parametric Classifiers for Classification Technique using WEKA*, International Journal of Information Technology and Computer Science, 2012 (sections III and IV, and table 1). The paper's figures are quoted as published; the reading of its results as overfitting is this lesson's, not the paper's. The worked MAE and RMSE examples are computed and asserted by `scripts/diagrams/ml_pattern_recognition.py` and `scripts/diagrams/ml_more_examples_4.py`.
