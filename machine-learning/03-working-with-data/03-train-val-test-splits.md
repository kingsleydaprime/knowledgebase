---
id: 86d5ab0d-6408-444b-a844-54619f967522
---

# Train / Validation / Test Splits

Splitting data means keeping some of it aside so you can test the model honestly.

## Before you start
<!-- bite: 07330ca4-4373-4be5-aac3-9ddda2b557b7 -->

Read [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|Feature Engineering & Scaling]] first: you need min-max scaling.

After this lesson you will be able to:

- say what the training, validation and test sets are each for;
- work out the size of each set that `train_test_split` makes;
- split time-ordered data by date;
- fit a scaler on the training set only and apply it to new data.

## What splitting data is
<!-- bite: 5f5acddb-c308-4f95-8883-a7f7a080ff12 -->

A model's whole point is to perform well on data it hasn't seen (see [[machine-learning/01-foundations-of-ml/02-what-is-a-model|generalization]]) — so evaluating it on the same data it trained on tells you almost nothing useful. Splitting data into separate, non-overlapping sets is how you get an honest read on whether a model actually generalizes.

Next: the three sets and what each one is for.

## The three sets and what each is for
<!-- bite: 9ecbe432-940f-43ac-aaca-a4c5f6f70247 -->

- **Training set** — what the model actually learns from; parameters get updated based on this data (see [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimization]]).
- **Validation set** — used *during* development to make decisions: which hyperparameters to use, when to stop training, which of several model variants to keep. The model never trains on this directly, but you *do* make choices based on it — which means it gets a little "used up" as a fair test the more decisions you make against it.
- **Test set** — touched exactly once, at the very end, to report a final, honest performance number. If you tune anything based on test-set performance, it stops being a fair test — it's effectively become a second validation set, whether or not that's the intention.

## Seeing the split
<!-- bite: 5dc14239-f643-4779-868a-3f5875be04fa -->

The common 70/15/15 split, with the job of each part underneath.

![A bar split into 70 percent training (learn the parameters), 15 percent validation (tune) and 15 percent test (score once).](../images/train-val-test-split.svg)

## Making the three sets in code
<!-- bite: c5c62fc6-8069-46d8-bec1-25a9a560e6e9 -->

`train_test_split` splits twice: once to set the training data apart, then again to cut the rest into validation and test.

```python
from sklearn.model_selection import train_test_split

X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.3, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.5, random_state=42)
# common ratio: 70% train, 15% validation, 15% test
```

## Worked example 1: the sizes of the three sets
<!-- bite: bc13b3f9-b525-4cfc-a239-44b9f3e6b291 -->

Each `train_test_split` call puts a share of the rows, set by `test_size`, in its second output, and rounds that share **up** to a whole row.

**1,000 rows.**

- First call, `test_size=0.3`: $0.3 \times 1000 = 300$ rows set aside, $1000 - 300 = 700$ for training.
- Second call, on those 300, `test_size=0.5`: $0.5 \times 300 = 150$ for test, $300 - 150 = 150$ for validation.
- Result: 700, 150 and 150, exactly 70/15/15.

**1,001 rows.**

- First call: $0.3 \times 1001 = 300.3$, rounded up to 301, leaving 700 for training.
- Second call: $0.5 \times 301 = 150.5$, rounded up to 151 for test, leaving 150 for validation.
- Result: 700, 150 and 151. Check that they add up: $700 + 150 + 151 = 1001$.

## Seeing example 1
<!-- bite: 2dc2607c-cc54-42c3-8d99-e879ff8469be -->

The same code on 1,000 and on 1,001 rows. The extra row ends up in the test set.

![1,000 rows split into 700, 150 and 150; 1,001 rows split into 700, 150 and 151, because each call rounds its test part up.](../images/sp-ex1-sizes.svg)

## Why the split needs to be random (usually)
<!-- bite: dddf61bf-1d05-4a4d-8caa-c0ab6373cd38 -->

A dataset sorted by some incidental order (by date, by category) that gets split by simply taking the first 70% as training risks the training set looking systematically different from the rest — shuffling before splitting (what `train_test_split` does by default) avoids that. The exception is genuinely time-ordered data (see below), where a random shuffle is actually the wrong choice.

## Time series — why random splitting can be wrong
<!-- bite: fbdebfb7-ae98-4755-9a94-5b8d0028887a -->

If the data has a time dimension and the model is meant to predict the future from the past, a random split can leak future information into training (the model implicitly "sees" patterns from data chronologically after the point it's meant to predict). The correct split for this case is chronological: train on earlier data, validate/test on strictly later data, matching how the model will actually be used in practice.

```python
# chronological split, not random, for time-dependent data
cutoff_train = "2024-01-01"
cutoff_val = "2024-06-01"
train = df[df["date"] < cutoff_train]
val = df[(df["date"] >= cutoff_train) & (df["date"] < cutoff_val)]
test = df[df["date"] >= cutoff_val]
```

## Worked example 2: a chronological split
<!-- bite: 8edafd6a-acd7-4fcd-bae9-4f10ff4dc0e8 -->

Monthly sales rows run from January 2023 to December 2024: 24 rows. Use the cutoffs in the code above, `2024-01-01` and `2024-06-01`.

- Training: every month before January 2024, so the 12 months of 2023.
- Validation: January to May 2024, 5 months.
- Test: June to December 2024, 7 months.

That's $12 + 5 + 7 = 24$ rows, about 50/21/29 rather than 70/15/15: with dates, the cutoffs decide the sizes, not a percentage. What matters is the order. The model is always checked on months after the ones it learned from, just as it will be used.

## Seeing example 2
<!-- bite: 1e816236-4abf-4cf7-a90a-3988253e361d -->

Each colour block comes strictly after the one before it.

![24 monthly rows from January 2023 to December 2024: 12 training months, then 5 validation months (January to May 2024), then 7 test months (June to December 2024).](../images/sp-ex2-chronological.svg)

## Cross-validation — squeezing more out of limited data
<!-- bite: 7e232db1-e5af-4507-b88e-8b0c7a17b3be -->

With a small dataset, a single validation split wastes data and can give a noisy, split-dependent estimate of performance. **K-fold cross-validation** splits the training data into k chunks, trains k times, each time holding out a different chunk as validation, then averages the results — giving a more stable performance estimate at the cost of k times the training compute. Common for smaller, classic-ML-scale datasets; less common for large deep learning models where a single training run is already expensive.

## Fit the scaler on the training set only
<!-- bite: e51b50b6-67ea-4288-8089-e47f85dae3ef -->

We keep part of the data (for example 20%) aside as a test set, and train only on the rest. This lets us check how the model does on data it has never seen, which is how we catch overfitting (see [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|overfitting]] and [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|cross-validation]]). One important rule: work out the scaling numbers (the mean, the minimum and so on) from the training set only, then apply them to the test set. If the test data helps decide the scaling, the model gets a hidden peek at the test set.

```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
scaler = StandardScaler().fit(X_train)   # learn the mean and spread from training data only
X_train_scaled = scaler.transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

## Worked example 3: scaling new values with the training scaler
<!-- bite: ad30106c-43d8-41af-ac64-bbe2622fb633 -->

Training ages: 20, 30, 40 and 50. Test ages: 60 and 35. Use min-max scaling.

**Step 1: fit on the training set only.** $x_{min} = 20$ and $x_{max} = 50$, a range of 30.

**Step 2: transform the test values with those numbers.**

- 35 becomes $\frac{35 - 20}{30} = 0.5$
- 60 becomes $\frac{60 - 20}{30} \approx 1.333$

A value above 1 is fine. It only means this test age is bigger than any training age.

**The leaky way.** Fitting on all six ages would make $x_{max} = 60$, so the training age 50 would become $\frac{50 - 20}{60 - 20} = 0.75$ instead of 1. The test set would have changed how the training data looks.

## Seeing example 3
<!-- bite: 68f04390-8cb6-4fa0-88fa-5cc25ea8c413 -->

Blue dots are the training ages, rings the test ages. One test age lands past 1.

![Fitted on training ages 20 to 50, the test age 35 becomes 0.5 and 60 becomes 1.333. Fitting on all ages would turn the training age 50 into 0.75.](../images/sp-ex3-train-only-scaler.svg)

## Gotchas
<!-- bite: afb41356-6154-4d55-9de2-87bf1b735918 -->

- **Data leakage** — any information from validation/test data influencing training (fitting a scaler on the whole dataset before splitting, duplicate rows split across train and test, features that implicitly encode the target) inflates reported performance in a way that won't hold up on genuinely new data. This is one of the most common, hardest-to-notice mistakes in applied ML — see the same concern raised in [[01-missing-data-and-cleaning|missing-data-and-cleaning]] and [[02-feature-engineering-and-scaling|feature-engineering-and-scaling]].
- Repeatedly tuning against the same validation set across many iterations can cause a model to indirectly overfit to that validation set, even without ever training on it directly — a large gap between validation performance and true test/production performance is the usual symptom.
- Reusing the test set more than once (checking it, adjusting something, checking again) quietly turns it into another validation set — the final reported number stops being an honest, one-shot estimate.

## Check your understanding
<!-- bite: d551dd45-692f-4bd3-9520-2af0f6884298 -->

Try each one before you open the answer.

1. <!-- q: mcq id="52f857bb" -->
   Which set do you use to pick hyperparameters and decide when to stop training?

   - [ ] Training set
   - [x] Validation set
   - [ ] Test set

   <details><summary>Answer</summary>

   The validation set. The training set is for learning the parameters, and the test set is used once at the very end for the final honest score.

   </details>

2. <!-- q: exact id="334c4345" answer="150" -->
   You have 1000 rows and split them 70% train, 15% validation, 15% test. How many rows are in the test set?

   <details><summary>Answer</summary>

   150. 15% of 1000 is 150.

   </details>

3. <!-- q: mcq id="e7d818d5" -->
   You are predicting next month's sales from past sales. How should you split the data?

   - [ ] Randomly shuffle, then split
   - [x] By time: train on earlier dates, validate and test on strictly later ones

   <details><summary>Answer</summary>

   By time. A random split lets the model see the future during training, which won't happen when it's actually used.

   </details>

4. <!-- q: gap id="8e5f87fe" answers="cross-validation|cross validation|k-fold cross-validation|k-fold" -->
   Fill in the gap. On a small dataset, k-fold ___ trains k times, each time holding out a different chunk for validation, then averages the results.

   <details><summary>Answer</summary>

   Cross-validation. It gives a more stable estimate than one split, at the cost of k times the training.

   </details>

5. <!-- q: open id="821ebe13" -->
   You check the test score, change something, and check the test score again. Why is that a problem?

   <details><summary>Answer</summary>

   Each time you adjust something based on the test score, the test set influences the model. It quietly becomes another validation set, and the final number is no longer an honest one-shot estimate of performance on new data.

   </details>

## Check your understanding: worked problems
<!-- bite: 576efc38-19c8-46b6-ba21-f809b57a9ed4 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="af3727ff" answers="1400;300;300" -->
   Fill in the gaps. 2,000 rows are split with `train_test_split(test_size=0.3)`, and the 30% part is split again with `test_size=0.5`. The training, validation and test sets have ___, ___ and ___ rows.

   <details><summary>Answer</summary>

   1400, 300 and 300. $0.3 \times 2000 = 600$ are set aside, leaving 1400; then $0.5 \times 600 = 300$ go to test and 300 to validation.

   </details>

2. <!-- q: exact id="f6fced0c" answer="1.5" -->
   A min-max scaler is fitted on training values running from 10 to 30. What does a test value of 40 become?

   <details><summary>Answer</summary>

   1.5. $\frac{40 - 10}{30 - 10} = \frac{30}{20} = 1.5$. It's above 1 because 40 is bigger than every training value, and that's fine.

   </details>

3. <!-- q: exact id="3e691a07" answer="24" -->
   Monthly rows run from January 2022 to December 2024. Training is every month before 2024-01-01. How many training rows are there?

   <details><summary>Answer</summary>

   24: the 12 months of 2022 and the 12 months of 2023.

   </details>

## Before moving on
<!-- bite: 67cbc6f3-d18d-4c48-93e9-aeb147902370 -->

A test score depends on chance: which rows landed in the test set, and how spread out the data is. Before measuring models, you need the language of chance and spread that every score is written in. **Next:** [[machine-learning/04-probability-and-statistics/01-distributions|Probability Distributions]].

## Related
<!-- bite: 56c9b983-21f0-4e80-a45f-929f979c8d7b -->
- [[01-missing-data-and-cleaning|missing-data-and-cleaning]]
- [[02-feature-engineering-and-scaling|feature-engineering-and-scaling]]
- [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|overfitting-and-regularization]]

## About this lesson
<!-- bite: 45892af6-b946-4baf-84ac-b0539bbb2c4b -->

**Level:** Beginner. **Covers:** training, validation and test sets, random and chronological splits, cross-validation, and fitting the scaler on the training set only, with three worked examples (the sizes `train_test_split` makes, a chronological split, and scaling test values with the training scaler). From the roadmap.sh `machine-learning` roadmap; the worked examples and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_data_examples.py`.
