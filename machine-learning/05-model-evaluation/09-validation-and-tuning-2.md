---
id: fc169f7b-bc69-4c34-866e-d132d1992b89
---

# Validation and Tuning 2: Tuning and Model Selection

Every model has settings you choose before training. But how do you pick the best ones without touching the test set? That's tuning.

## Before you start
<!-- bite: 03dc4ffb-6665-4fca-986c-5989f163f241 -->

Read [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]] first: you need K-fold cross-validation. You also need the mean and standard deviation ([[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/01-dispersion|Dispersion]]).

After this lesson you will be able to:

- run cross-validation in scikit-learn and read the mean and spread of its scores;
- tell parameters from hyperparameters;
- run a grid search, count its fits and pick the best settings;
- choose between models without peeking at the test set.

## What tuning is
<!-- bite: 4afcfec7-6e3f-403d-9b7d-818427069428 -->

Tuning works on a model's hyperparameters. But what are those?

A model's hyperparameters are settings you choose before training, such as a tree's depth or $\lambda$ in L2 regularization. Tuning tries different values and keeps the ones with the best cross-validated score. This lesson runs cross-validation in scikit-learn and reads its scores, then tunes.

Next: cross-validation in code.

## Cross-validation in scikit-learn
<!-- bite: 60e092e7-1492-4c33-a1da-bd11235fc1ef -->

And here is cross-validation again, this time in code. In [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]] we explained it, but just to remind you: K-fold cross-validation cuts the data into K folds, and each fold takes one turn as the test set while the rest train the model.

```python
from sklearn.model_selection import cross_val_score
scores = cross_val_score(model, X, y, cv=5)   # 5-fold
scores.mean(), scores.std()                    # estimate AND its stability
```

- **Stratified k-fold** preserves class proportions in each fold — essential for imbalanced classification.
- **LOOCV** (leave-one-out) is k-fold taken to the extreme (`k` = number of points) — nearly unbiased but expensive and high-variance; rarely worth it over 5- or 10-fold.
- **Time-series data breaks ordinary CV** — you can't validate on the past using a model trained on the future. Use forward-chaining / `TimeSeriesSplit` so validation is always chronologically after training.

The discipline that ties it together: keep a **final test set** completely untouched until the very end. Tune with cross-validation on the training data; touch the test set once, to report the number you'll actually trust.

## Worked example 1: reading five fold scores
<!-- bite: 6dde0755-535b-4f88-8e20-dc4f10f96d83 -->

`cross_val_score` gives one score per fold. Two models, 5 folds each:

| Fold | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Model A | 0.80 | 0.85 | 0.90 | 0.75 | 0.80 |
| Model B | 0.83 | 0.82 | 0.81 | 0.82 | 0.82 |

**Step 1: the means.** Both sets add to 4.10, so both means are $\frac{4.10}{5} = 0.82$. A tie.

Standard deviation is back from [[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation and Variance]]. In short: it says how far the numbers typically sit from their mean. Small means they all sit close together.

**Step 2: the standard deviations.** `scores.std()` divides by the number of folds.

- A's differences from 0.82 are $-0.02, 0.03, 0.08, -0.07, -0.02$. Their squares add to $0.0004 + 0.0009 + 0.0064 + 0.0049 + 0.0004 = 0.0130$, so the standard deviation is $\sqrt{0.0130 / 5} = \sqrt{0.0026} \approx 0.051$.
- B's differences are $0.01, 0, -0.01, 0, 0$. Their squares add to 0.0002, so $\sqrt{0.0002 / 5} \approx 0.006$.

Report A as $0.82 \pm 0.05$ and B as $0.82 \pm 0.006$. Same average, but A swings from 0.75 to 0.90 depending on the split. B is the one to trust.

## Seeing example 1
<!-- bite: 703b7410-3500-4e11-ac9a-c5d976eb3861 -->

The dashed line is the mean, 0.82, for both. Only the spread differs.

![Model A's fold scores 0.80, 0.85, 0.90, 0.75, 0.80 swing around the mean of 0.82, standard deviation 0.051. Model B's 0.83, 0.82, 0.81, 0.82, 0.82 sit on it, standard deviation 0.006.](../images/cv-ex1-fold-scores.svg)

## Hyperparameter tuning
<!-- bite: c5fc996c-9784-4a52-a7cb-d0ae307e24e1 -->

**Parameters** are learned during training (the weights); **hyperparameters** are set *before* training and control the learning (a tree's `max_depth`, regularization `alpha`, a boosting `learning_rate`, `k` in KNN). Finding good ones is a search, evaluated by cross-validation:

```python
from sklearn.model_selection import GridSearchCV
grid = GridSearchCV(model, {"max_depth": [3, 5, 10], "n_estimators": [100, 300]}, cv=5)
grid.fit(X_train, y_train)
grid.best_params_
```

So finding good hyperparameters is a search. But how do you search? There are three common ways.

- **Grid search** — try every combination. Exhaustive but explodes combinatorially.
- **Random search** — sample random combinations; often finds near-best settings far faster, because usually only a few hyperparameters actually matter.
- **Bayesian optimization** (Optuna, Hyperopt) — model which settings are promising and search intelligently; the efficient choice for expensive models.

**The cardinal rule: tune using cross-validation on the training data, never on the test set.** The moment you pick hyperparameters by test-set performance, the test set is contaminated and your final number is optimistic. Nesting (an inner CV loop for tuning, an outer for evaluation) makes this rigorous.

## Worked example 2: a grid search by hand
<!-- bite: 27b3a07a-009a-4745-9bdd-7a21f84d4d74 -->

Tune a boosting model over `max_depth` 2, 4 or 6 and `learning_rate` 0.05 or 0.1, with 4-fold cross-validation on the training data.

**Step 1: count the combinations.** $3 \times 2 = 6$.

**Step 2: score each one.** Each combination is trained and tested 4 times, once per fold, and its 4 scores are averaged. For depth 4 with rate 0.1 the fold scores are 0.86, 0.88, 0.85 and 0.89, so the mean is $\frac{3.48}{4} = 0.87$. All six means:

| `max_depth` | `learning_rate` 0.05 | `learning_rate` 0.1 |
| --- | --- | --- |
| 2 | 0.78 | 0.80 |
| 4 | 0.85 | 0.87 |
| 6 | 0.86 | 0.83 |

Next: picking the winner and counting the work.

## Worked example 2, continued: picking and counting
<!-- bite: aaf88701-f414-4a30-9144-96458edcfe13 -->

The six mean scores are in the table above. **Step 3: pick the best mean.** Depth 4 with rate 0.1, at 0.87. Depth 6 does worse at rate 0.1: the deeper model starts to over-fit.

**Step 4: count the fits.** $6 \times 4 = 24$ during the search, plus 1 final refit of the best settings on all the training data (`GridSearchCV` does this for you): 25.

The test set appears nowhere in this table. It is used once, after all of this, to report the final score.

## Seeing example 2
<!-- bite: 33c1e134-a706-4fab-ac5e-6681651e7021 -->

The grid of mean scores, with the best cell outlined.

![A 3 by 2 grid of mean 4-fold scores: depth 2 gives 0.78 and 0.80, depth 4 gives 0.85 and 0.87, depth 6 gives 0.86 and 0.83. The best is depth 4 with learning rate 0.1. 6 combinations × 4 folds = 24 fits, plus 1 refit = 25.](../images/cv-ex4-grid-search.svg)

## Model selection
<!-- bite: 6bcdd09e-b2ca-4a22-ab66-51914ffaac77 -->

Choosing *which* model, not just its settings, follows the same logic: compare candidates by cross-validated performance on the training data, then confirm the winner once on the held-out test set. Don't forget the non-accuracy axes — training/inference cost, interpretability ([[machine-learning/12-building-and-fine-tuning/04-explainable-ai|explainability]]), and maintenance — a slightly-less-accurate model that's interpretable and cheap often wins in production.

## Check your understanding
<!-- bite: 94a2a40a-9c03-4e57-affd-1eade0753f15 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e52dfcf6" -->
   Which of these are hyperparameters, set before training? Choose all that apply.

   - [x] A tree's `max_depth`
   - [x] `k` in KNN
   - [x] A boosting `learning_rate`
   - [ ] The weights learned by linear regression

   <details><summary>Answer</summary>

   The first three. The weights are parameters: they are learned during training.

   </details>

2. <!-- q: open id="4fc55dfb" -->
   Why must you tune hyperparameters with cross-validation on the training data, and not against the test set?

   <details><summary>Answer</summary>

   If you pick settings by test-set performance, the test set has helped shape the model. It is contaminated, and the final number becomes too optimistic. Tune with cross-validation on the training data, then touch the test set once to report a number you can trust.

   </details>

3. <!-- q: mcq id="5c21c95a" -->
   Two models have the same mean cross-validation score, 0.84. Model A's fold scores have a standard deviation of 0.01; model B's, 0.09. Which would you trust more?

   - [x] Model A
   - [ ] Model B
   - [ ] Neither: only the mean matters

   <details><summary>Answer</summary>

   Model A. Its score barely changes from fold to fold, so it doesn't depend on a lucky split. Model B's score swings widely.

   </details>

## Check your understanding: worked problems
<!-- bite: 642e262b-7f97-4fff-88fd-a79a7a8dd8ef -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="39569a85" answer="0.75" tolerance="0.001" -->
   A model's five fold scores are 0.70, 0.75, 0.80, 0.75 and 0.75. What is its mean cross-validation score?

   <details><summary>Answer</summary>

   0.75. The scores add to 3.75, and $3.75 \div 5 = 0.75$.

   </details>

2. <!-- q: exact id="9474ee7b" answer="30" -->
   A grid search tries `max_depth` 3, 5 or 10 and `n_estimators` 100 or 300, with 5-fold cross-validation. How many models does it train during the search, before the final refit?

   <details><summary>Answer</summary>

   30. $3 \times 2 = 6$ combinations, each trained 5 times. With the final refit on all the training data, it is 31.

   </details>

3. <!-- q: gap id="8e8ec9d5" answers="2|two;13|thirteen" -->
   Fill in the gaps. A grid search tries `max_depth` 1 or 2 and `learning_rate` 0.05 or 0.1, with 3-fold cross-validation. The mean scores are 0.71 (depth 1, rate 0.05), 0.74 (depth 1, rate 0.1), 0.79 (depth 2, rate 0.05) and 0.77 (depth 2, rate 0.1). The best `max_depth` is ___, and the total number of fits, including the final refit, is ___.

   <details><summary>Answer</summary>

   Depth 2 (with rate 0.05), the highest mean at 0.79. Fits: $2 \times 2 = 4$ combinations × 3 folds = 12, plus 1 refit = 13.

   </details>

## Before moving on
<!-- bite: e816fe14-389d-4975-88c0-07823733d068 -->

Cross-validation gives a steadier score and its spread. Tuning uses it to pick hyperparameters, and model selection uses it to pick between models, all on the training data. The test set is touched once, at the end.

**Next:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]]. You can now judge any model fairly. Section 06 starts with the simplest kind of learner: one that builds no model at all, but keeps the examples and compares new cases with them.

## Related
<!-- bite: 71661771-2ac7-4e56-a09b-5b3460aad805 -->
- [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics]] — the metrics being cross-validated
- [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]] — what honest validation detects
- [[machine-learning/03-working-with-data/03-train-val-test-splits|Train/Val/Test Splits]] — the untouched-test-set discipline

## About this lesson
<!-- bite: db7e6064-acd7-48cc-9cfd-2898b8581098 -->

**Level:** Intermediate → Advanced. **Covers:** cross-validation in scikit-learn and reading its scores, hyperparameter tuning and model selection, with two worked examples (two models with the same mean and a different spread, and a grid search by hand). Part 2 of 2 on validation and tuning. The tuning and model selection parts come from the roadmap.sh machine-learning roadmap. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_validation_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
