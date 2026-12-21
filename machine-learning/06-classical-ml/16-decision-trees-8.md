---
id: db728c1f-21ef-4d34-942b-12b335ee0bc2
---

# Decision Trees 8: Pruning, Strengths and Ensembles

**Pruning is how we stop a decision tree from over-fitting: stopping its growth early, or cutting it back after it has grown.**

## Before you start
<!-- bite: 74f478d0-7a92-454c-ac1b-e9c73fb71d57 -->

You should be able to build a tree with entropy or Gini ([[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]]) and know what over-fitting means ([[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting]]).

After this lesson you will be able to:

- name pre-pruning and post-pruning and three pre-pruning criteria;
- list the advantages, disadvantages and applications of decision trees;
- explain how random forests and gradient boosting combine many trees;
- work a forest's vote and average, a bootstrap sample, and two rounds of gradient boosting by hand.

## What pruning is
<!-- bite: c0f0e488-ba1f-48cb-9a1c-edc84c637f3e -->

A tree grown until every leaf is pure fits its training data too closely. But how do we stop that? That's pruning. Remember that decision trees are prone to over-fitting. If we let the tree grow until every leaf is pure, it fits the training data too closely and will not generalize well.

> **Note:** There are two common strategies to prevent over-fitting:
>
> - stopping the creation of the tree early (also called **pre-pruning**)
> - building the tree but then removing or collapsing nodes that contain little information (also called **post-pruning** or just **pruning**)

Possible criteria for pre-pruning include:

- Limiting the maximum depth of the tree
- Limiting the maximum number of leaves
- Requiring a minimum number of points in a node to keep splitting it

## Advantages and Disadvantages of Decision Trees
<!-- bite: b67ea0bc-7a34-4275-b560-07d42ecc1464 -->

| Advantages | Disadvantages |
| --- | --- |
| 1. It is easy to interpret | 1. Prone to over-fitting |
| 2. It is more flexible | 2. It has high variance estimators |
| 3. It requires little to no data preparation | 3. It can be costly |

## Applications
<!-- bite: dffb0f46-74d6-464b-b4bf-e5967565fd37 -->

1. Fraud detection
2. Loan Approval in Banking
3. Medical diagnosis
4. Predicting exam results in education

## Decision trees in scikit-learn
<!-- bite: a12f15e3-e5ad-4b36-92b3-61262ccc00d4 -->

A decision tree learns a sequence of yes/no questions on the features, splitting the data at each node to separate the classes (or reduce variance, for regression):

![A decision tree of yes or no questions: age under 30 leads to an income question, otherwise to a home-ownership question, and each of those splits again.](../images/yes-no-tree.svg)

At each node the tree picks the split that best separates the target (by Gini impurity or entropy for classification). The result is **highly interpretable** — you can read the decision path — and handles non-linear relationships and feature interactions naturally, with no scaling needed.

```python
from sklearn.tree import DecisionTreeClassifier
DecisionTreeClassifier(max_depth=5).fit(X_train, y_train)   # max_depth limits overfitting
```

The catch: a single unconstrained tree **overfits badly** — grown deep enough, it memorizes the training data. `max_depth` and `min_samples_leaf` constrain it, but the real fix is ensembles.

## Random forests — many trees, averaged
<!-- bite: 16c2c210-2d18-4b05-b093-80317ae6c055 -->

The last bite said the real fix is an ensemble. But what is an ensemble? It's many models whose answers are combined into one. The best-known one for trees is the random forest.

Train many decision trees, each on a random subset of the data *and* a random subset of features, then average their predictions (or majority-vote). This **bagging** (bootstrap aggregating) dramatically reduces the overfitting of a single tree — individual trees overfit in *different* ways, and averaging cancels the noise:

```python
from sklearn.ensemble import RandomForestClassifier
RandomForestClassifier(n_estimators=200).fit(X_train, y_train)
model.feature_importances_    # which features mattered — a built-in interpretability win
```

Robust, strong out-of-the-box with little tuning, resistant to overfitting, and gives feature importances. A superb default for tabular data.

## Worked example 1: a forest votes
<!-- bite: f075733d-1da6-4903-9731-0b749c8968b5 -->

Five trees each classify the same loan application. Their answers: Yes, No, Yes, Yes, No.

Count them: Yes 3, No 2. The forest predicts **Yes**, the majority, exactly like KNN's vote.

With two classes, use an odd number of trees so there can't be a tie. Real forests use hundreds, such as `n_estimators=200`.

## Seeing example 1
<!-- bite: 0eb725bf-cd92-439e-8b7c-cd40f14c2175 -->

Green trees say Yes and red trees say No. Three against two.

![Five trees vote on a loan: Yes, No, Yes, Yes, No. Yes wins 3 to 2, so the forest approves.](../images/dt6-ex1-vote.svg)

## Worked example 2: a forest averages
<!-- bite: 5366991c-fdfc-47a2-9015-e4e983fd5ee1 -->

For a number, the forest averages. Five regression trees predict a house price, in thousands: 118, 125, 96, 130 and 121.

$$
\hat{y} = \frac{118 + 125 + 96 + 130 + 121}{5} = \frac{590}{5} = 118
$$

Tree 3 guessed 96, far below the others, perhaps because its sample had a few cheap houses. On its own it would be badly wrong. In the average it moves the answer by only a few thousand. That is what "averaging cancels the noise" means in numbers.

## Seeing example 2
<!-- bite: cb3c2a13-5df2-4072-b800-a53450d33bc5 -->

Each dot is one tree's guess. The dashed line is their average.

![Five tree predictions of a house price, 118, 125, 96, 130 and 121 thousand, with their average, 118, as a dashed line. The low guess of 96 is pulled back by the others.](../images/dt6-ex2-average.svg)

## Worked example 3: a bootstrap sample
<!-- bite: a2b26595-dfb5-4d6f-8861-9fdbeda8bd2e -->

"Bootstrap" means drawing rows **with replacement**: pick a row at random, put it back, pick again, as many times as there are rows. Take a dataset of 5 rows. One tree's five draws come out as 2, 5, 2, 1, 5.

- Rows 2 and 5 were drawn twice, so this tree sees them twice.
- Rows 3 and 4 were never drawn. They are **out of bag** for this tree.

How often is a row left out? On each draw, a given row is missed with probability $\frac{4}{5}$. Five draws in a row miss it with probability

$$
\left(\tfrac{4}{5}\right)^5 \approx 0.328
$$

With $n$ rows it is $\left(1 - \frac{1}{n}\right)^n$. That is $0.99^{100} \approx 0.366$ for 100 rows, and it settles near 0.368 for big datasets. So each tree sees about 63% of the distinct rows, and the other 37% can test it for free.

## Seeing example 3
<!-- bite: da357180-95c4-4618-bd2a-4f7fcb85e5ba -->

Top: the five rows. Bottom: the five draws. Rows 3 and 4 never come up.

![Rows 1 to 5 and five draws with replacement: 2, 5, 2, 1, 5. Rows 3 and 4 are out of bag. The chance a row is never drawn in 5 draws is (4/5) to the power 5, about 0.328.](../images/dt6-ex3-bootstrap.svg)

## Gradient boosting — the tabular-data champion
<!-- bite: 285a7176-2e58-4f4b-b5db-a028e5a8a78a -->

Averaging isn't the only way to combine trees. What if each new tree fixed the mistakes of the trees before it?

Instead of averaging independent trees, **boosting** builds trees *sequentially*, each new tree correcting the errors of the ensemble so far. This is usually the **most accurate** approach on structured/tabular data, full stop:

- **XGBoost**, **LightGBM**, **CatBoost** — the dominant, highly-optimized implementations. LightGBM is fast on large data; CatBoost handles categorical features gracefully.

```python
from lightgbm import LGBMClassifier
LGBMClassifier(n_estimators=500, learning_rate=0.05).fit(X_train, y_train)
```

More powerful than random forests but more tuning-sensitive (learning rate, tree depth, number of trees interact — [[machine-learning/05-model-evaluation/09-validation-and-tuning-2|hyperparameter tuning]] matters here), and it *can* overfit without care.

## Worked example 4: two rounds of boosting
<!-- bite: 2fa60397-03ce-4b55-b5bf-282b45da578e -->

Four houses sell for 100, 120, 140 and 160 thousand. The first two are small and the last two are big. We boost with a **learning rate** of 0.5, which means each new tree's correction is cut in half before it is added.

**Round 0.** Predict the mean for everyone: 130. The errors (actual minus predicted) are $-30, -10, 10, 30$.

**Round 1.** Fit a tiny tree to the *errors*. It splits small from big houses and predicts each group's average error: $\frac{-30 - 10}{2} = -20$ for small and $+20$ for big. Add half of that:

$$
130 + 0.5 \times (-20) = 120 \quad \text{(small)} \qquad 130 + 0.5 \times 20 = 140 \quad \text{(big)}
$$

The new errors are $-20, 0, 0, 20$.

## Seeing round 1
<!-- bite: b8e1daa1-9492-4bda-8e28-b62106baff97 -->

![Round 1 of boosting on four houses priced 100, 120, 140 and 160 thousand. Round 0 predicts the mean, 130, for all four, leaving errors of -30, -10, 10 and 30. A tiny tree fitted to those errors predicts -20 for the two small houses and +20 for the two big ones. Adding half of that moves the predictions to 120 and 140, and the errors shrink to -20, 0, 0 and 20](../images/sweep-dt-boosting-round1.svg)

Round 0 predicts 130 for every house (grey). The tiny tree fitted to the errors says small $-20$, big $+20$; half of that moves the predictions to 120 and 140 (blue), and two of the four errors drop to 0.

Next: one more round, on what is still wrong.

## Example 4: round 2
<!-- bite: a6c1016c-7e87-4345-8882-807b6724925e -->

**Round 2.** A new tree fits these errors: $-10$ for small and $+10$ for big. Add half: small houses go to $120 - 5 = 115$ and big ones to $140 + 5 = 145$.

The squared error falls each round: $900 + 100 + 100 + 900 = 2000$, then $400 + 0 + 0 + 400 = 800$, then $225 + 25 + 25 + 225 = 500$. Each tree fixes part of what the trees before it got wrong.

## Seeing example 4
<!-- bite: 48704a63-d294-4299-9526-7041177e3b48 -->

The dots are the real prices. The short lines are each round's prediction for each house.

![Four houses priced 100, 120, 140 and 160. Round 0 predicts 130 for all (squared error 2000). Round 1 predicts 120, 120, 140, 140 (error 800). Round 2 predicts 115, 115, 145, 145 (error 500).](../images/dt6-ex4-boosting.svg)

## Bagging vs boosting — the distinction
<!-- bite: 71318f7d-df18-430c-a337-4e9ac4d0ff9e -->

| | Bagging (Random Forest) | Boosting (XGBoost/LightGBM) |
|---|---|---|
| Trees built | independently, in parallel | sequentially, each fixing the last |
| Reduces | variance (overfitting) | bias (underfitting) *and* variance |
| Tuning | forgiving | sensitive — tune it |
| Default? | great safe default | best accuracy, more effort |

## Why this family matters so much
<!-- bite: e6ed63d0-c50b-4997-89c9-6e6d6feb97b6 -->

For **structured/tabular data** — the most common real-world business case (spreadsheets, transactions, logs) — gradient-boosted trees frequently **outperform deep learning** while training in a fraction of the time, needing no GPU, no feature scaling, and giving feature importances for free. The reflex to reach for a neural network on tabular data is usually wrong ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|choosing the approach]]); start here.

## Check your understanding
<!-- bite: c4ec5e08-2b36-4f92-8a4f-8ca3531918d5 -->

Try each one before you open the answer.

1. <!-- q: gap id="d68d1c11" answers="pre-pruning|prepruning|pre pruning;post-pruning|postpruning|post pruning|pruning" -->
   Fill in the gaps. Stopping the tree early is called ___. Building the whole tree, then removing nodes with little information, is called ___.

   <details><summary>Answer</summary>

   Pre-pruning (stopping the creation of the tree early) and post-pruning (building the tree, then removing or collapsing nodes that contain little information).

   </details>

2. <!-- q: mcq id="a2368e04" -->
   Which of these are pre-pruning criteria? Choose all that apply.

   - [x] Limit the maximum depth
   - [x] Limit the maximum number of leaves
   - [x] Require a minimum number of points in a node to keep splitting it
   - [ ] Scale the features first

   <details><summary>Answer</summary>

   The first three. Trees don't need scaling at all.

   </details>

3. <!-- q: mcq id="33132dba" -->
   How does gradient boosting build its trees?

   - [ ] Independently and in parallel, then averages them
   - [x] One after another, each new tree correcting the errors of the trees so far

   <details><summary>Answer</summary>

   Sequentially, each fixing the last. Building independent trees in parallel and averaging them is bagging (random forests).

   </details>

4. <!-- q: mcq id="e27d106f" -->
   You have a spreadsheet of customer transactions. What does the lesson suggest you try first?

   - [ ] A deep neural network
   - [x] Gradient-boosted trees (XGBoost, LightGBM, CatBoost)

   <details><summary>Answer</summary>

   Gradient-boosted trees. On tabular data they often beat deep learning, train faster, need no GPU and no scaling, and give feature importances.

   </details>

5. <!-- q: open id="89602b5b" -->
   Why does a random forest over-fit less than one deep tree?

   <details><summary>Answer</summary>

   Each tree is trained on a random part of the data and features, so the trees over-fit in different ways. Averaging their answers cancels much of that noise.

   </details>

## Check your understanding: worked problems
<!-- bite: e306d389-b1b5-4ba6-b360-bfc72e783424 -->

Work each one out on paper first, then answer.

1. <!-- q: mcq id="8a3f61d7" -->
   A random forest has 7 trees. Four say No and three say Yes. What does the forest predict?

   - [x] No
   - [ ] Yes
   - [ ] It's a tie

   <details><summary>Answer</summary>

   No. The majority vote is No, 4 to 3.

   </details>

2. <!-- q: exact id="f5c09b24" answer="23" -->
   Four regression trees predict 20, 24, 22 and 26. What does the forest predict?

   <details><summary>Answer</summary>

   23. $\frac{20 + 24 + 22 + 26}{4} = \frac{92}{4} = 23$.

   </details>

3. <!-- q: exact id="6e2d84a1" answer="2" accept="two" -->
   A dataset has 6 rows, numbered 1 to 6. A bootstrap sample draws 3, 3, 1, 4, 4, 6. How many rows are out of bag?

   <details><summary>Answer</summary>

   2. Rows 1, 3, 4 and 6 were drawn. Rows 2 and 5 never were.

   </details>

4. <!-- q: exact id="0c7b93e5" answer="0.316406" sigfigs="2" -->
   A dataset has 4 rows, and a bootstrap sample makes 4 draws with replacement. What is the probability that a given row is never drawn?

   <details><summary>Answer</summary>

   About 0.32. Each draw misses it with probability $\frac{3}{4}$, so four draws miss it with probability $\left(\frac{3}{4}\right)^4 = \frac{81}{256} \approx 0.316$.

   </details>

5. <!-- q: exact id="a49d17c6" answer="19" -->
   Boosting on two points with targets 10 and 30. Round 0 predicts their mean for both. The next tree predicts each point's error exactly, and the learning rate is 0.1. What is the new prediction for the point whose target is 10?

   <details><summary>Answer</summary>

   19. The mean is 20, so the error is $10 - 20 = -10$. Add a tenth of it: $20 + 0.1 \times (-10) = 19$. A small learning rate means many small steps.

   </details>

## Flashcards
<!-- bite: f564ccce-c507-4712-a486-1c129891326f -->

1. <!-- card: id="b0089e54" --> Why does a decision tree grown until every leaf is pure do badly on new data?

   <details><summary>Answer</summary>

   It fits the training data too closely (over-fits), so it memorises noise instead of the pattern.

   </details>

2. <!-- card: id="c40c0fb0" --> Name three advantages and three disadvantages of decision trees.

   <details><summary>Answer</summary>

   Advantages: easy to interpret, flexible, need little or no data preparation.
   Disadvantages: prone to over-fitting, high variance, can be costly.

   </details>

3. <!-- card: id="84bc6ad4" --> What is bagging?

   <details><summary>Answer</summary>

   Bootstrap aggregating: train many models on random samples of the data (drawn with replacement), then average or vote their predictions.

   </details>

4. <!-- card: id="272ca0b4" --> What makes a random forest different from plain bagging of trees?

   <details><summary>Answer</summary>

   Each tree also sees a random subset of the features, not only a random sample of the rows.

   </details>

5. <!-- card: id="cd3aeb8d" --> How do bagging and boosting build their trees?

   <details><summary>Answer</summary>

   Bagging builds trees independently, in parallel. Boosting builds them one after another, each new tree fixing the errors of the ones before.

   </details>

6. <!-- card: id="2a492b57" --> What does bagging mainly reduce, and what does boosting reduce?

   <details><summary>Answer</summary>

   Bagging reduces variance (over-fitting). Boosting reduces bias (under-fitting) as well as variance.

   </details>

7. <!-- card: id="e80ceef5" --> Name three gradient boosting libraries.

   <details><summary>Answer</summary>

   XGBoost, LightGBM and CatBoost.

   </details>

## Practice — independent task
<!-- bite: 57c3dc48-e6a3-4540-8103-27f36d3c85f6 -->

Past question 6(b) in the [[machine-learning/question-bank|question bank]] asks for a full decision tree workflow for predicting student performance: preprocessing, model choice, evaluation. Write your answer as three short lists. **Done when** your answer mentions the train/test split, a pruning setting and at least two metrics. Then compare with the solution.

## Before moving on
<!-- bite: 1c395886-dbb2-4b1b-9542-f383344edac3 -->

Pruning stops a tree memorising its training data. Trees are easy to interpret and need little data preparation, but they over-fit and have high variance. Many trees together (random forests, boosting) fix most of that.

**Next:** [[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes]]. KNN used distance and decision trees used questions. Naive Bayes uses probability.

## About this lesson
<!-- bite: 5e918c84-ef8d-48da-97e5-400005ddd3f6 -->

**Level:** Intermediate. **Covers:** pre-pruning and post-pruning, advantages, disadvantages and applications of decision trees, random forests and gradient boosting, with four worked examples (a forest's vote, a forest's average, a bootstrap sample, two rounds of boosting). Part 8 of 8 on decision trees. The ensembles part comes from the roadmap.sh machine-learning roadmap, not the class notes. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. Their numbers are asserted by `scripts/diagrams/ml_more_examples_2.py`.
