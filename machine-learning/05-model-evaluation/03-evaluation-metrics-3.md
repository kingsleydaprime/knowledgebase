---
id: 7ab0fb1f-9263-4c6a-9c17-ad87451b5609
---

# Evaluation Metrics 3: Log Loss

So far we only scored the final yes or no. But what about the probability the model gave? That's what log loss judges.

## Before you start
<!-- bite: 867d879d-a3ce-4992-b285-ef2541014082 -->

Read [[machine-learning/05-model-evaluation/02-evaluation-metrics-2|Evaluation Metrics 2]] first. You need natural logarithms: your calculator's ln key, with $\ln 1 = 0$.

After this lesson you will be able to:

- calculate log loss for a few predictions, with two or more classes;
- explain why one confident wrong prediction can dominate it.

## What log loss is
<!-- bite: e2af155f-5930-4b74-bfd3-cff9e9586ce6 -->

The metrics so far only looked at the final yes or no. But most classifiers first give a probability, such as "0.9 chance of spam". Log loss scores those probabilities: it is small when the model gave a high probability to the true class, and large when it didn't.

Next: the formula, then three worked examples.

## Logarithmic Loss (Log Loss)
<!-- bite: 8c375efa-d567-47c9-b50c-17bb748ebd4c -->

Log loss measures the uncertainty of the model's predictions. It is calculated by penalizing the model for assigning low probabilities to the correct classes. This metric is used in multi-class classification and is helpful when we want to assess a model's confidence in its predictions. If there are N samples belonging to the M class, then we calculate the Log Loss this way:

$$
LogLoss = -\frac{1}{N} \sum_{i=1}^{N} \sum_{j=1}^{M} y_{ij} \cdot \log(p_{ij})
$$

where:

- **y\_ij** = Actual class (0 or 1) for sample i and class j
- **p\_ij** = Predicted probability for sample i and class j

The goal is to minimize Log Loss, as a lower Log Loss shows higher prediction accuracy.

## Seeing what log loss punishes
<!-- bite: ff69c4a0-5dbc-4f55-82ea-a04a6857d12d -->

![The log loss for one sample is minus the log of the probability the model gave the correct class. Confident and right, p = 0.9, costs 0.105. Unsure, p = 0.5, costs 0.693. Confident and wrong, giving the true class only 0.1, costs 2.303, and the cost grows without limit as p goes to 0](../images/sweep-log-loss.svg)

Each sample costs $-\log(p)$, where $p$ is the probability the model gave the true class. Confident and right ($p = 0.9$) costs 0.105; unsure ($p = 0.5$) costs 0.693; confident and wrong ($p = 0.1$) costs 2.303, and the cost keeps climbing as $p$ falls towards 0.

## Worked example 1: log loss for three predictions
<!-- bite: eb3edb56-41f5-445b-a59c-41429af4062d -->

With two classes the formula keeps one term per sample: minus the log of the probability the model gave to the **true** class. If the true class is 0, that probability is $1 - p$, where $p$ is the probability of class 1. We use natural logs.

| Sample | True class | $p$ (class 1) | Probability of the true class | Loss $-\ln(\cdot)$ |
|---|---|---|---|---|
| 1 | 1 | 0.9 | 0.9 | 0.105 |
| 2 | 0 | 0.2 | 0.8 | 0.223 |
| 3 | 1 | 0.6 | 0.6 | 0.511 |

$$
\text{Log loss} = \frac{0.105 + 0.223 + 0.511}{3} \approx 0.280
$$

Sample 3 costs the most: the model was right, but not sure.

## Seeing example 1
<!-- bite: 97bf18d7-3d29-4382-be9a-feb1ee01ed6a -->

The green part of each bar is the probability given to the true class. The shorter it is, the bigger the loss.

![Three samples. True 1 given 0.9 loses 0.105; true 0 given 0.2 for class 1, so 0.8 for the true class, loses 0.223; true 1 given 0.6 loses 0.511. Average 0.280.](../images/em-ex5-logloss.svg)

## Worked example 2: one confident mistake
<!-- bite: a155ecaf-9b00-4363-a9ee-61f67662c051 -->

Three samples, all truly class 1. The model gives them 0.9, 0.9 and 0.01.

$$
-\ln 0.9 \approx 0.105 \qquad -\ln 0.01 \approx 4.605 \qquad \text{Log loss} = \frac{0.105 + 0.105 + 4.605}{3} \approx 1.605
$$

Two good predictions and one confident wrong one, and the wrong one is almost all of the loss. That is what log loss is for: a model that says "1% chance" about something that happens should pay heavily.

## Seeing example 2
<!-- bite: 50e7c6f9-2e51-4392-b59d-337820e1829f -->

The loss curve shoots up as the probability on the true class falls towards 0.

![The curve of −ln p against the probability given to the true class. At 0.9 the loss is 0.105; at 0.01 it is 4.605. The average of 0.105, 0.105 and 4.605 is 1.605.](../images/em-ex6-confident-wrong.svg)

## Worked example 3: three classes
<!-- bite: 9a3e8e11-614a-43aa-a099-9e48a168dba8 -->

With more classes, $y_{ij}$ is 1 only for the true class, so again only the true class's probability counts.

- Sample 1 is truly B, and the model gives A 0.2, B 0.7, C 0.1. Loss $= -\ln 0.7 \approx 0.357$.
- Sample 2 is truly C, and the model gives A 0.1, B 0.3, C 0.6. Loss $= -\ln 0.6 \approx 0.511$.

$$
\text{Log loss} = \frac{0.357 + 0.511}{2} \approx 0.434
$$

The probabilities on the wrong classes don't appear in the sum at all. They matter only because they take probability away from the true class.

## Seeing example 3
<!-- bite: 60e5eba6-e7fb-4e16-bafd-f17a7c7bd759 -->

Only the green bar, the true class, enters the loss.

![Two samples with probabilities for classes A, B and C. Sample 1 is truly B with 0.7, losing 0.357; sample 2 is truly C with 0.6, losing 0.511. Average 0.434.](../images/em-ex7-multiclass-logloss.svg)

## Check your understanding
<!-- bite: d24a4be1-b7da-416e-b428-5a744ebd0bf1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7314857e" -->
   For one sample whose true class is 1, the model gave probability 0.9. For another, 0.1. Which one adds more to the log loss?

   - [ ] The 0.9 one
   - [x] The 0.1 one

   <details><summary>Answer</summary>

   The 0.1 one: −log(0.1) ≈ 2.30 against −log(0.9) ≈ 0.105. Log loss punishes giving a low probability to the correct class.

   </details>

2. <!-- q: mcq id="4bb4ce53" -->
   Is a lower or a higher log loss better?

   - [x] Lower
   - [ ] Higher

   <details><summary>Answer</summary>

   Lower. A perfect model gives probability 1 to every true class, and $-\ln 1 = 0$.

   </details>

3. <!-- q: exact id="e062868a" answer="0" accept="zero" -->
   A model gives probability 1 to the true class of every sample. What is its log loss?

   <details><summary>Answer</summary>

   0. Each sample loses $-\ln 1 = 0$.

   </details>

## Check your understanding: worked problems
<!-- bite: 8b6f5e31-6811-4813-8c43-1bc77d03f8a5 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="4375478f" answer="0.223143551314" sigfigs="2" -->
   One sample's true class is 1, and the model gave it probability 0.8. What is its log loss, −ln(0.8)?

   <details><summary>Answer</summary>

   About 0.22. −ln(0.8) ≈ 0.223. A confident, correct prediction costs little.

   </details>

2. <!-- q: exact id="12b7c498" answer="0.399253848109" sigfigs="2" -->
   Two samples, both truly class 1. The model gave them probabilities 0.9 and 0.5. What is the average log loss (natural log)?

   <details><summary>Answer</summary>

   About 0.40. −ln(0.9) ≈ 0.105 and −ln(0.5) ≈ 0.693, and their average is about 0.399. The less confident answer costs far more.

   </details>

3. <!-- q: exact id="474ab106" answer="1.38629" sigfigs="3" -->
   A three-class model gives one sample the probabilities 0.5, 0.25 and 0.25. Its true class is the second one. What is this sample's log loss (natural log)?

   <details><summary>Answer</summary>

   About 1.39. Only the true class counts: $-\ln 0.25 \approx 1.386$.

   </details>

## Flashcards
<!-- bite: 1232537d-1f36-428f-b343-aeac926a2897 -->

1. <!-- card: id="812757cd" --> What does log loss judge that accuracy doesn't?

   <details><summary>Answer</summary>

   The probabilities a model gives, not just its final answer. It punishes a low probability on the true class.

   </details>

2. <!-- card: id="dc4f28a3" --> State the log loss formula.

   <details><summary>Answer</summary>

   $LogLoss = -\frac{1}{N} \sum_{i=1}^{N} \sum_{j=1}^{M} y_{ij} \log(p_{ij})$, where $y_{ij}$ is 1 for sample $i$'s true class $j$ and $p_{ij}$ is the predicted probability.

   </details>

3. <!-- card: id="6b07a40c" --> With two classes, what is one sample's log loss?

   <details><summary>Answer</summary>

   $-\ln$ of the probability the model gave to the true class. If the true class is 0, that probability is $1 - p$, where $p$ is the probability of class 1.

   </details>

4. <!-- card: id="59b707d2" --> Why can one prediction take over a whole log loss?

   <details><summary>Answer</summary>

   A confident wrong answer has a tiny probability on the true class, and $-\ln$ of a tiny number is huge. For example, $-\ln 0.01 \approx 4.6$, against $-\ln 0.9 \approx 0.1$.

   </details>

5. <!-- card: id="3af16f53" --> Do the probabilities on the wrong classes enter the log loss sum?

   <details><summary>Answer</summary>

   No. Only the true class's probability counts. The wrong classes matter only because they take probability away from it.

   </details>

6. <!-- card: id="904302b4" --> What is a well-calibrated model?

   <details><summary>Answer</summary>

   One whose probabilities match how often it is right: when it says 90%, it is right about 90% of the time.

   </details>

7. <!-- card: id="76ddc4aa" --> Which model is trained by minimising log loss?

   <details><summary>Answer</summary>

   Logistic regression.

   </details>

## Before moving on
<!-- bite: a2935b86-f82c-432e-a42e-b73dfe8e9b5f -->

Log loss is the average of $-\ln$(probability given to the true class). Confident right answers cost almost nothing; confident wrong ones cost a lot, so one of them can dominate the average.

**Next:** [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|Evaluation Metrics 4]]. Log loss judges probabilities one at a time. Next: the ROC curve and AUC, which judge how well the scores rank positives above negatives.

## About this lesson
<!-- bite: da18c5f1-0fc9-46d9-a7fd-45e38b995028 -->

**Level:** Intermediate. **Covers:** log loss, with three worked examples (two classes, one confident mistake, three classes). Part 3 of 5 on evaluation metrics. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_eval_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
