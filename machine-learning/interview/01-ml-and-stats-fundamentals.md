---
id: 9564f961-2480-404b-9f98-024c9f68a5f7
kind: interview-bank
---

# Machine Learning Interview Questions: ML and Statistics Fundamentals

These fundamentals come up even in AI-engineering interviews, because they test whether you can reason about how a model behaves rather than just call an API: why it overfits, why a high accuracy can mean nothing, how results leak, and why a model that tested well decays in production.

## Models and errors

### Bias and variance
<!-- q: interview id="f3d49087" level="beginner" hot="2" -->

Explain the bias-variance trade-off.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Bias is error from wrong assumptions: the model is too simple to capture the pattern (underfitting).
- Variance is sensitivity to the particular training sample: the model memorises noise (overfitting).
- Expected error splits into bias squared, plus variance, plus noise nothing can remove.
- High training error points to high bias: add capacity, better features, or train longer.
- Low training error with high validation error points to high variance: more data, regularisation, a simpler model, early stopping.

**Follow-up:** Does adding parameters always increase overfitting?

**Detail worth adding:** No. With "double descent", very over-parameterised models (deep nets, LLMs) get worse and then better again once they're past the point where they can fit the training data exactly. That's why "more parameters means more overfitting" stopped being reliable advice; the classic U-shaped curve isn't the whole story.

**Revise:** [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]].

</details>

### L1 and L2 regularisation
<!-- q: interview id="8c076285" level="intermediate" hot="1" -->

Explain regularisation. What's the difference between L1 and L2?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Both add a penalty on large weights to the loss, to reduce variance.
- L2 (ridge) penalises the squared size of the weights: it shrinks them smoothly towards zero and spreads weight across correlated features.
- L1 (lasso) penalises their absolute size and drives some weights exactly to zero, so it also selects features.
- Elastic net blends the two.
- Dropout, early stopping, data augmentation and weight decay are regularisation too: anything that cuts effective capacity or adds noise to training.

**Follow-up:** *Why* does L1 set weights exactly to zero when L2 doesn't?

**Detail worth adding:** It's geometric. The L1 constraint region is a diamond with corners on the axes, so the point where the loss's contours first touch it is often a corner, where some weights are exactly zero. The L2 region is a circle with no corners, so the touching point almost never lies on an axis. Saying *why*, not just *that*, is the differentiator.

**Revise:** [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]].

</details>

### Gradient boosting or a neural network
<!-- q: interview id="b794aa56" level="intermediate" hot="1" -->

When would you use a gradient-boosted tree model over a neural network?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- On tabular data, gradient boosting (XGBoost, LightGBM, CatBoost) usually still wins.
- It handles mixed types and missing values natively, needs little preprocessing, trains fast on a CPU and gives usable feature importances.
- Neural networks win where structure matters (images, audio, text, sequences), because their architecture builds in assumptions like locality and attention, and because of transfer learning from large pretrained models.
- Start with an almost embarrassingly simple baseline (predict the mean, or logistic regression), then gradient boosting.

**Follow-up:** Why insist on the simple baseline first?

**Detail worth adding:** Without it you can't tell whether the fancy model is any good: a 0.85 AUC means nothing until you know the baseline got 0.83. It also catches pipeline bugs early, and sometimes the baseline is good enough. And a model you can't explain to a stakeholder has a real cost that belongs in the decision.

**Revise:** [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8: Pruning, Strengths and Ensembles]].

</details>

## Evaluation

### 99% accuracy that's worthless
<!-- q: interview id="bf3f4604" level="intermediate" hot="2" -->

Your fraud model is 99% accurate. Why might that be worthless?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Class imbalance: if 99% of transactions are legitimate, always predicting "legitimate" scores 99% and catches no fraud.
- Precision: of the cases flagged, how many were real (the cost of false alarms).
- Recall: of the real cases, how many were caught (the cost of misses).
- F1, their harmonic mean, when you need one number.
- For heavy imbalance, prefer PR-AUC to ROC-AUC, because ROC looks deceptively good when true negatives dominate.

**Follow-up:** How do you pick the decision threshold?

**Detail worth adding:** From the cost of each kind of error, not from maximising F1. In cancer screening recall dominates, because a miss is catastrophic and a false alarm means another test. In spam filtering precision dominates, because losing a real email is worse than letting spam through. Show the precision-recall curve so the trade-off is an explicit business decision.

**Revise:** [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]], [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|Evaluation Metrics 4]].

</details>

### Data leakage
<!-- q: interview id="25e6759d" level="intermediate" hot="2" -->

What is data leakage, and where does it hide?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Information available during training that won't be there at prediction time, giving a model that looks brilliant offline and fails in production.
- Preprocessing before splitting: fitting a scaler or imputer on all the data leaks test statistics into training; fit on train only, ideally inside a pipeline.
- Time: random splits on time series let the model see the future, so split by time.
- Target leakage: a feature that's really a proxy for the answer, or is only filled in after the event.
- Groups: the same user or patient in both train and test.

**Follow-up:** Your new model's accuracy jumped from 78% to 97% overnight. What do you do?

**Detail worth adding:** Treat it as a bug report, not a success. Check for leakage first: which feature suddenly carries the signal, whether the split changed, whether a column is populated after the outcome. Also remember that repeatedly checking the test set and adjusting leaks it through *your* decisions, which is what the validation set is for.

**Revise:** [[machine-learning/03-working-with-data/03-train-val-test-splits|Train, Validation and Test Splits]].

</details>

### Cross-validation
<!-- q: interview id="9b8a0019" level="intermediate" hot="1" -->

Explain cross-validation, and say when a random split is wrong.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- k-fold cross-validation splits the data into k parts, trains on k − 1 and validates on the remaining one, rotating so every point is validated once.
- It gives a spread of scores, an estimate of how much performance varies, not just one number; that's its real value.
- Time series need forward-chaining splits: never let the model see the future.
- Grouped data needs GroupKFold, so one user appears in only one fold; imbalanced classes need StratifiedKFold, so rare classes appear in every fold.

**Follow-up:** Where does the test set fit if you're already cross-validating?

**Detail worth adding:** Outside it, touched once at the very end. Cross-validation (or a validation set) is for choosing models and settings; the test set gives the final, unbiased estimate. Every time you look at the test set and change something, it quietly becomes a validation set and stops being unbiased.

**Revise:** [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]].

</details>

## Statistics and experiments

### Running an A/B test
<!-- q: interview id="9b2032e6" level="intermediate" hot="2" -->

How do you run and interpret an A/B test?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Before starting, choose one primary metric and the minimum effect worth detecting.
- Work out the sample size from that, the baseline rate and the power you want (usually 80%).
- Randomise by user, not by session or page view, or one user lands in both arms.
- Run for a fixed duration that covers whole weeks.
- Don't peek and stop early when it looks significant; don't test 20 metrics at p < 0.05 (about one will be "significant" by chance); and report the confidence interval, which shows the size of the effect.

**Follow-up:** What does a p-value of 0.03 actually mean?

**Detail worth adding:** If there were truly no difference, data at least this extreme would turn up 3% of the time. It is *not* the probability that the null hypothesis is true, nor the probability your feature works. Almost everyone gets this wrong, so getting it right is a strong signal. Also check segments for Simpson's paradox and watch for novelty effects that fade.

**Revise:** [[data-science/06-experimentation-and-ab-testing|Experimentation and A/B Testing]].

</details>

### Establishing causation
<!-- q: interview id="65b39218" level="intermediate" hot="1" -->

Correlation isn't causation. So how *do* you establish causation?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A randomised controlled trial (an A/B test) when you can randomise: randomisation balances confounders on average, even ones you didn't think of.
- Difference-in-differences: compare the change over time in a treated group with an untreated one.
- Regression discontinuity: use a sharp cutoff, where units just above and just below are otherwise alike.
- Instrumental variables: something that affects the treatment but not the outcome directly; propensity score matching is the weakest, adjusting only for confounders you measured.

**Follow-up:** What makes an analysis with these methods convincing?

**Detail worth adding:** Stating its assumption, because each rests on one you can't fully check from the data: parallel trends for difference-in-differences, the exclusion restriction for instruments, no unmeasured confounding for matching. Naming the assumption and arguing why it holds *is* the analysis, and it's stronger than naming the method.

**Revise:** [[data-science/07-causal-inference-and-econometrics|Causal Inference and Econometrics]].

</details>

## Production

### A model degrading in production
<!-- q: interview id="cda06dd9" level="intermediate" hot="2" -->

Your model did well in testing and is getting worse in production. Why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Data drift: the inputs' distribution moved (new users, a changed upstream feature, a different sensor).
- Concept drift: the relationship between inputs and answer moved (fraudsters adapt, tastes change), so the model is wrong even on familiar-looking inputs.
- Training-serving skew: features are computed differently in production than in training; very common, and the case for a shared feature pipeline.
- Feedback loops: the model's own predictions shape the data it later learns from.
- A silent upstream change: a new schema, a changed unit, a column that became null.

**Follow-up:** How would you catch it early?

**Detail worth adding:** Monitor the input feature distributions, not just the output metric; track the distribution of predictions; and measure against ground truth when it arrives, even if late. Have a retraining routine and a rollback path, because the question isn't whether it degrades but when.

**Revise:** [[machine-learning/13-mlops/03-serving-and-monitoring|Serving and Monitoring]], [[machine-learning/13-mlops/04-monitoring-and-edge|Monitoring and Edge]].

</details>

### Putting a model in production
<!-- q: interview id="e03ee639" level="intermediate" hot="1" -->

What does "putting a model in production" actually involve?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Reproducibility: versioned data, code and model files, so "which model made this prediction?" can be answered.
- One feature pipeline shared by training and serving, to avoid skew.
- Serving: batch or real-time, a latency budget, autoscaling.
- Monitoring of inputs, predictions, business metrics and ground truth, plus a rollback path and a shadow or canary release before a new model decides anything.
- Retraining, on a schedule or triggered by drift, through the same evaluation gate; and governance: who approved it, what data trained it, fairness across groups, an audit trail.

**Follow-up:** How much of the work is the model itself?

**Detail worth adding:** Maybe a tenth; the rest is the system around it. Building one end-to-end project, from data to a monitored, rollback-able deployment, proves this far better than saying it.

**Revise:** [[machine-learning/13-mlops/01-mlops-fundamentals|MLOps Fundamentals]], [[machine-learning/13-mlops/02-experiment-tracking-and-pipelines|Experiment Tracking and Pipelines]].

</details>
