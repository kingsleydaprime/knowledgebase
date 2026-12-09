---
id: 7c818753-a24a-4b3a-9cde-dd2d7a769f04
---

# K-Nearest Neighbours 2: Your First Model in scikit-learn

In K-Nearest Neighbours 1 you did KNN by hand. But how do you do it in code? scikit-learn does every step in a few lines.

## Before you start
<!-- bite: cb88d883-7405-4c23-b86c-bfb249e17398 -->

Read [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]] first. You need Python with scikit-learn installed (`pip install scikit-learn`).

After this lesson you will be able to:

- say what an estimator class, X and y are;
- split data into a training and a test set, and say what `random_state` does;
- build and score a first KNN model on the Iris dataset in scikit-learn.

## What a first model is
<!-- bite: 5b9d93af-2fe5-42f6-8b3c-7d94011f8927 -->

In K-Nearest Neighbours 1 you did KNN by hand: measure the distances, take the K closest, vote. scikit-learn does exactly the same steps for you. In this lesson you meet the pieces it needs (an estimator, the data as X and y, a training and a test set), then run a whole KNN model in one short file.

Next: building the model.

## Building my first model
<!-- bite: 75d45fb7-4336-4aec-b594-70b259a1634d -->

> **Note:**
>
> - K-nearest neighbors classifier is easy to understand
> - Building this model only consists of storing the training set
> - To make a prediction for a new data point, the algorithm finds the point on the training set that is closest to the new point, then it assigns the label of the training point to the new data point.
> - The K in K-nearest neighbors signifies that instead of using only the closest neighbor to the new data point, we can consider any fixed number K of neighbors in the training. For example, the closest 3 or 5 neighbors.

scikit-learn has its own word for a model. But what is it?

All machine learning models in scikit-learn are implemented in their own classes which are called **estimator classes**.

The most important parameter of K-Neighbors Classifier is the number of neighbors, which we will set to 1.

In code, that looks like this:

```python
knn = KNeighborsClassifier(n_neighbors=1)
```

## The Iris dataset
<!-- bite: 00cc89e9-85ce-4f17-a419-c583320a3a82 -->

Our first model learns from the Iris dataset of flowers. Two words first. You met both in [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]], but what do they mean for flowers?

- The possible species are called **classes**
- The species of a single iris is called its **label**

The Iris dataset consists of 2 NumPy arrays, one containing the data which is referred to as **X** in scikit-learn, one containing the correct or desired outputs, which is called **y**.

1. **X**: A 2D array of features, with one row per data point and one column per feature.
2. **y**: A one dimensional array which here contains one class label, an integer ranging from 0-2, for each of the samples.

## K-Neighbors Algorithm Using scikit-learn
<!-- bite: 50c1ff28-3960-485b-a2c2-d0fd0e3b1a06 -->

- Split the data into a training and a test set so we can evaluate generalization performance.

> **Note:** **Decision boundary** is the divide between where the algorithm assigns class 0 versus where it assigns class 1.

One more setting appears in the code below. But what does random state do?

> **Note:** **Random state** controls the shuffling applied to the data before applying the split.

## Worked example: the whole first model
<!-- bite: c066c3c8-3869-47a1-a980-ddde551e48ef -->

Here is the whole first model in one file. Save it as `knn_iris.py` and run `python3 knn_iris.py` from the folder you saved it in (you need `pip install scikit-learn`).

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

iris = load_iris()                      # a Bunch: iris.data is X, iris.target is y
X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target, random_state=0)   # random_state fixes the shuffle

knn = KNeighborsClassifier(n_neighbors=1)     # K = 1
knn.fit(X_train, y_train)                     # "training" = storing the training set
print("Test set score:", knn.score(X_test, y_test))
```

The score is the fraction of test flowers it got right. With this split it should be about 0.97. A different `random_state` gives a different split, so the number moves a little.

**Predict before you run it:** change `n_neighbors=1` to `n_neighbors=3`. Will every prediction stay the same? Write your guess down, then run it and compare.

## Seeing the first model, stage by stage
<!-- bite: 0e467c27-08e4-4aca-87eb-15bd068f62d0 -->

![The first KNN model, stage by stage. load_iris gives 150 flowers, each with 4 measurements and one of 3 species. train_test_split keeps a quarter aside: 112 flowers to train on and 38 to test with. fit with K = 1 only stores the 112. score predicts the 38 test flowers and reports the fraction right: about 0.97, which is 37 of the 38](../images/sweep-knn-iris-pipeline.svg)

The four lines of code as four stages. `train_test_split` keeps a quarter of the 150 flowers aside, so 112 are stored by `fit` and 38 are kept for `score`. A score of about 0.97 means 37 of the 38 test flowers were classified correctly.

## Check your understanding
<!-- bite: cc92c726-f367-4457-8687-468d40277eb7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="58c40633" -->
   In the Iris dataset, what is y?

   - [ ] A 2D array of features, one row per flower
   - [x] A one-dimensional array holding the class label (0, 1 or 2) for each flower
   - [ ] The number of neighbours

   <details><summary>Answer</summary>

   y is the one-dimensional array of class labels. X is the 2D array of features, one row per flower and one column per measurement.

   </details>

2. <!-- q: gap id="2bd8a1cd" answers="decision boundary;random state|random_state" -->
   Fill in the gaps. The divide between where the algorithm assigns class 0 and where it assigns class 1 is the ___. The setting that controls the shuffling before the train/test split is the ___.

   <details><summary>Answer</summary>

   Decision boundary, then random state. A different `random_state` gives a different split, so the score moves a little.

   </details>

3. <!-- q: exact id="b9fe3415" answer="30" -->
   A KNN model's `score` on a test set of 40 flowers is 0.75. How many of the 40 did it classify correctly?

   <details><summary>Answer</summary>

   30. The score is the fraction right, so $0.75 \times 40 = 30$.

   </details>

4. <!-- q: open id="f7bf6a1b" -->
   Why do we score the model on a test set instead of on the flowers it was trained on?

   <details><summary>Answer</summary>

   Because a KNN model with K = 1 would score perfectly on its own training flowers: each one's nearest neighbour is itself. That tells us nothing about new flowers. The test set holds flowers the model has never seen, so its score shows how well it generalises.

   </details>

## Before moving on
<!-- bite: a5acb0e6-fba4-46a6-9347-0cfecad8f63e -->

scikit-learn's KNN is three steps: make the estimator with `n_neighbors`, `fit` it (which only stores the training set), and `score` it on the test set. The score is the fraction of test examples it got right.

**Next:** [[machine-learning/06-classical-ml/04-k-nearest-neighbours-3|K-Nearest Neighbours 3]]. So far KNN predicted a class. Next it predicts a number.

## About this lesson
<!-- bite: 3eb37f26-2e12-45a8-9760-f255fc733d71 -->

**Level:** Beginner. **Covers:** estimator classes in scikit-learn, the Iris dataset, X and y, the train/test split, decision boundaries and random state, and a whole first KNN model. Part 2 of 4 on KNN. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; headings, links and checks were added. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
