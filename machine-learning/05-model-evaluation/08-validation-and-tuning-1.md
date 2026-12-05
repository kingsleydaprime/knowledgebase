---
id: 7632d626-7ddf-4321-8bda-2f655f8709ff
---

# Validation and Tuning 1: Cross-Validation

One train/test split can be lucky or unlucky. But how do we get a score we can trust? That's cross-validation.

## Before you start
<!-- bite: 9b9de903-5d62-43b3-aaee-ec8e94946d07 -->

Read [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]] first. You need over-fitting and a train/test split ([[machine-learning/03-working-with-data/03-train-val-test-splits|Train/Val/Test Splits]]).

After this lesson you will be able to:

- explain five-fold cross-validation with the table of folds;
- work out the fold sizes and training sizes for any number of rows;
- give the benefits and the cost of cross-validation, and name its variants;
- say why stratified folds matter for imbalanced classes.

## What cross-validation is
<!-- bite: 7a6d892b-74e6-404d-a8b6-89f822dfba8b -->

Cross-validation is a statistical method of evaluating generalization performance that is more stable and thorough than using a split into a training and a test set. It splits the data several ways and tests the model on each.

Next: what goes wrong with a single train/test split.

## The problem with a single train/test split
<!-- bite: 521c4fcd-82f0-4099-b9ff-ed9a3c5b8389 -->

Quick reminder from [[machine-learning/03-working-with-data/03-train-val-test-splits|Train/Val/Test Splits]]: we hold back part of the data, the test set, so we can check the model on rows it never trained on.

A single [[machine-learning/03-working-with-data/03-train-val-test-splits|train/test split]] gives one estimate of performance — and that estimate is noisy. You might have gotten a lucky (or unlucky) test set. Worse, if you tune your model against the test set repeatedly, you start *overfitting to the test set itself*, and your reported number stops meaning anything.

## Cross-validation
<!-- bite: d761afb8-0af6-48af-96ce-eade68f3a1fa -->

Cross-validation is a statistical method of evaluating generalization performance that is more stable and thorough than using a split into a training and a test set. In cross-validation, the data is split repeatedly and multiple models are trained. The most commonly used version of cross-validation is **K-fold cross-validation**, where K is a user-specified number, usually 5 or 10. When performing five-fold cross-validation, the data is first partitioned into five parts of (approximately) equal size called **folds**.

## K-fold cross-validation step by step
<!-- bite: 93387baf-a5c8-4a80-b3c8-d6038f561ef0 -->

Next, a sequence of models is trained. The first model is trained using the first fold as the test set, and the remaining folds (2-5) are used as the training set. The model is built using the data on folds 2-5, and then the accuracy is evaluated on fold 1. Then another model is built, this time using fold 2 as the test set and the data in folds 1, 3, 4, and 5 as the training set. The process is repeated using folds 3, 4, and 5 as test sets. For each of these five splits of the data into training and test sets, we compute the accuracy. In the end, we have collected five accuracy values.

| Split | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 |
| --- | --- | --- | --- | --- | --- |
| Split 1 | **Test** | Train | Train | Train | Train |
| Split 2 | Train | **Test** | Train | Train | Train |
| Split 3 | Train | Train | **Test** | Train | Train |
| Split 4 | Train | Train | Train | **Test** | Train |
| Split 5 | Train | Train | Train | Train | **Test** |

*Data splitting in five-fold cross-validation.*

## Benefits of Cross-Validation
<!-- bite: 0d193771-7b47-4260-9ffe-0511dbc7430c -->

- **It reduces randomness bias**
  - A single train-test split may be "lucky" or "unlucky"
  - Cross-validation ensures every sample is used for both training and testing
  - It provides a more reliable estimate of model performance
- **It is a more efficient use of data**
  - More training data usually improves model accuracy
  - A single split (e.g. 75/25) uses less data for training. Note that 5-fold CV uses 80% of data for training each time. 10-fold CV uses 90% of data for training
## More benefits of cross-validation
<!-- bite: cb062c78-e0f3-43ca-a099-8949a5bee167 -->

- **It is a better generalization assessment**
  - Each example is used as a test case exactly once
  - The model must perform well across all folds to achieve a high average score
- **It gives performance variability insight**
  - It shows the range of accuracy scores (e.g. 90%-100%)
  - It helps understand best-case and worst-case performance scenarios
  - It indicates how sensitive the model is to different training sets

## Disadvantage of Cross-Validation
<!-- bite: 40cb10e2-8a1f-4c0b-950a-66f25cca4c78 -->

- It has a higher computation cost
  - It trains the model K times
  - It is approximately K times slower than a single split

> **Note:** Cross-validation does not produce a final model. It is used only to evaluate how well a model is expected to generalize. After cross-validation, you must still train a final model on the full dataset.

## Worked example 1: fold sizes when the rows don't divide evenly
<!-- bite: dd999da1-7dd1-46bd-bb0e-3f784bccdaae -->

You run 5-fold cross-validation on 103 rows.

**Step 1: divide.** $103 \div 5 = 20$ remainder 3. Every fold gets 20 rows, and the 3 left over go one each to the first three folds.

| Fold | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Rows | 21 | 21 | 21 | 20 | 20 |

Check: $3 \times 21 + 2 \times 20 = 63 + 40 = 103$.

**Step 2: training sizes.** Each model trains on every fold except its test fold.

- Testing on a 21-row fold: $103 - 21 = 82$ training rows.
- Testing on a 20-row fold: $103 - 20 = 83$ training rows.

So the five models train on 82, 82, 82, 83 and 83 rows, close to the 80% that 5-fold always gives. scikit-learn's `KFold` splits this way.

## Seeing example 1
<!-- bite: 7ec127f3-0cea-4e9d-bf3e-e40e7f27689f -->

Five folds of 103 rows: three of 21, two of 20.

![103 rows in 5 folds: folds 1 to 3 have 21 rows and folds 4 and 5 have 20. Testing on a 21-row fold leaves 82 training rows; testing on a 20-row fold leaves 83.](../images/cv-ex2-fold-sizes.svg)

## Techniques of Cross-Validation
<!-- bite: d33f1c64-7556-4ac8-ac85-43facf13f117 -->

K-fold is only one kind. You'll hear a few others named in exams. But what are they, and when do you use each?

- **Stratified K-Fold:** A K-fold variation ensuring each fold maintains class proportions, ideal for imbalanced datasets.
- **Leave-one-Out Cross Validation:** Exhaustive method where p (here, one) observation is used for validation, offering low bias but high computational cost.
- **Shuffle-Split Cross Validation:** It is a very flexible strategy for cross validation. This is a technique that generates a user-defined number of independent, random training and testing dataset splits (it randomly splits data into train and validation set multiple times).
- **Stratified ShuffleSplit:** It gives more reliable results for classification tasks.
- **Group K-Fold Cross Validation:** It ensures that data from specific groups (e.g. patients) are not split across train/test sets.

## Worked example 2: why stratified folds matter
<!-- bite: bc5c2091-4676-44e8-aacc-5f68fe60ac90 -->

100 rows, 20 of them positive (20%), split into 5 folds of 20 rows.

**A plain split, unlucky.** The rows are shuffled at random, and the positives land 9, 6, 3, 2 and 0 per fold.

- Fold 1 is $\frac{9}{20} = 45\%$ positive; fold 5 is 0%.
- When fold 5 is the test set there are no positives to find, so recall there is $\frac{0}{0}$. It can't be calculated, and the average over the folds breaks.

**A stratified split.** Each fold keeps the class proportions of the whole data:

- positives per fold: $20 \div 5 = 4$;
- negatives per fold: $80 \div 5 = 16$;
- each fold is $\frac{4}{20} = 20\%$ positive, like the whole data.

Every fold now tests the model on the same mix it will meet in real use. With rare classes, use stratified K-fold (scikit-learn's `StratifiedKFold`).

## Seeing example 2
<!-- bite: 45556c57-1d29-4f9e-b411-4f9dc5c45c61 -->

The positives in each fold, with a plain split and with a stratified one.

![100 rows with 20 positives in 5 folds of 20. An unlucky plain split puts 9, 6, 3, 2 and 0 positives in the folds; a stratified split puts 4 in every fold.](../images/cv-ex3-stratified.svg)

## Check your understanding
<!-- bite: 465b33b0-6272-460c-bbba-b83cd4927541 -->

Try each one before you open the answer.

1. <!-- q: gap id="d221e660" answers="90%|90|0.9;10|ten" -->
   Fill in the gaps. In 10-fold cross-validation, ___ of the data trains each model, and ___ models are trained.

   <details><summary>Answer</summary>

   90% of the data trains each model, and 10 models are trained.

   </details>

2. <!-- q: mcq id="dc9572c8" -->
   Does cross-validation give you the final model to deploy?

   - [ ] Yes, the best fold's model
   - [x] No, you still train a final model on the full dataset

   <details><summary>Answer</summary>

   No. It only estimates how well a model is expected to generalize. After it, you train a final model on the full dataset.

   </details>

3. <!-- q: mcq id="350864f3" -->
   Your data has 200 patients with several rows each. Which cross-validation keeps one patient's rows out of both train and test at once?

   - [ ] Stratified K-Fold
   - [ ] Leave-one-out
   - [x] Group K-Fold
   - [ ] Shuffle-Split

   <details><summary>Answer</summary>

   Group K-Fold cross-validation.

   </details>

## Check your understanding: worked problems
<!-- bite: 1147cffb-c3f9-420d-81f7-695abca152c2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="5d9078fc" answers="200;800" -->
   Fill in the gaps. In 5-fold cross-validation on 1000 rows, each test fold has ___ rows and each model trains on ___ rows.

   <details><summary>Answer</summary>

   200 and 800. Each fold is 1000 ÷ 5, and the other four folds train.

   </details>

2. <!-- q: exact id="a941371c" answer="50" -->
   You run leave-one-out cross-validation on 50 rows. How many models are trained?

   <details><summary>Answer</summary>

   50, one per left-out row. That is why LOOCV is expensive.

   </details>

3. <!-- q: exact id="ca4782ba" answer="2" accept="two" -->
   You run 5-fold cross-validation on 52 rows. How many of the folds have 11 rows?

   <details><summary>Answer</summary>

   2. $52 \div 5 = 10$ remainder 2, so every fold gets 10 rows and the first two get one extra: 11, 11, 10, 10, 10.

   </details>

4. <!-- q: exact id="c3392fd5" answer="6" accept="six" -->
   A dataset has 200 rows, 30 of them positive. With stratified 5-fold cross-validation, how many positives are in each fold?

   <details><summary>Answer</summary>

   6. Stratified folds keep the class proportions, so the 30 positives are shared equally: $30 \div 5 = 6$ per fold, 15% of each 40-row fold, just like the whole data.

   </details>

## Before moving on
<!-- bite: d1095ef3-15d0-4a02-8c42-d4c4249563cf -->

Cross-validation splits the data K ways so that every row is tested once. That gives a steadier score and shows its spread, at K times the cost. When the rows don't divide evenly, the first folds get one extra row; with imbalanced classes, stratify the folds.

**Next:** [[machine-learning/05-model-evaluation/09-validation-and-tuning-2|Validation and Tuning 2]]. Now put cross-validation to work: run it in scikit-learn, read its scores, and use it to tune a model's settings.

## About this lesson
<!-- bite: 42fa6e80-83d2-4092-9636-52f95b9b674f -->

**Level:** Intermediate. **Covers:** why one split isn't enough, K-fold cross-validation, and its benefits, cost and variants, with two worked examples (fold sizes when the rows don't divide evenly, and stratified folds). Part 1 of 2 on validation and tuning. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_validation_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
