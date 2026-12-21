# 05 — Model Evaluation

**Model evaluation is checking how good a model really is, on data it has never seen.**

A model can look perfect on the data it learned from and still fail on new data, so this is how you tell a real result from a number that only looks nice.

Start at lesson 1. Each lesson builds on the one before.

## What you'll be able to do

By the end of this section you will be able to:

- build a confusion matrix and work out accuracy, precision, recall and F1 by hand;
- score probabilities with log loss and draw a ROC curve with its AUC;
- score number predictions with MAE, MSE, RMSE, R² and MAPE;
- spot overfitting and fight it with regularization, dropout and early stopping;
- cross-validate, tune with grid search and choose a model fairly.

1. [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|01 — Evaluation Metrics 1]] — the confusion matrix, and accuracy, precision, recall and F1-score
2. [[machine-learning/05-model-evaluation/02-evaluation-metrics-2|02 — Evaluation Metrics 2]] — the precision/recall trade-off, scikit-learn, and more than two classes
3. [[machine-learning/05-model-evaluation/03-evaluation-metrics-3|03 — Evaluation Metrics 3]] — judging a model's probabilities with log loss
4. [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|04 — Evaluation Metrics 4]] — the ROC curve and AUC, drawn and worked out by hand
5. [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|05 — Evaluation Metrics 5]] — metrics for predicted numbers: MAE, MSE, RMSE, R² and MAPE
6. [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|06 — Overfitting and Regularization 1]] — when a model memorises instead of learning, and how to spot it from training and test scores
7. [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|07 — Overfitting and Regularization 2]] — regularization: L2 penalties, dropout, early stopping and more data
8. [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|08 — Validation and Tuning 1]] — K-fold cross-validation, fold sizes and stratified folds
9. [[machine-learning/05-model-evaluation/09-validation-and-tuning-2|09 — Validation and Tuning 2]] — reading fold scores, grid search, and choosing a model fairly

When you finish, try the past paper in the [[machine-learning/question-bank|question bank]].

## Related

[[machine-learning/03-working-with-data/03-train-val-test-splits|03 — Train/Val/Test Splits]] — the split honest evaluation rests on

[[machine-learning/06-classical-ml/index|Classical ML]] — the models being evaluated

## About this section

- **Level:** intermediate.
- **Sources:** the metrics lessons (1–5), over- and under-fitting (6) and cross-validation (8) follow the SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. Regularization, tuning and model selection come from the roadmap.sh machine-learning roadmap.
- **Checked:** not run yet; the outputs in these lessons are what the code should print.
