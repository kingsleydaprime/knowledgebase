---
id: 37f13a4d-8388-4ae1-80a5-c47be5b7e1ba
---

# K-Nearest Neighbours 1: Predicting from the Closest Points

KNN predicts from the closest points in the training data.

## Before you start
<!-- bite: 1adc21c7-1c23-40ef-a22b-e6b90d54a635 -->

You should know what supervised learning, classification and features are ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]), and how to find the distance between two points on a grid ([[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]], the part on distance).

After this lesson you will be able to:

- explain how KNN makes a prediction, step by step;
- say what K means and what changes when K goes from 1 to 3 or 5;
- work out a KNN prediction by hand: the distances, the K nearest, and the vote;
- build and score a first KNN model on the Iris dataset in scikit-learn.

## What KNN is
<!-- bite: 4e199812-ac7a-4c40-860f-50191c40a438 -->

The KNN algorithm is arguably the simplest machine learning algorithm. To make a prediction for a new data point, the algorithm finds the closest data point in the training dataset.

KNN is our first supervised algorithm. It can do both types of supervised learning we saw earlier, classification and regression.

KNN is a supervised learning algorithm used for classification and regression. It is simple, and often used as baseline model in ML.

> **Note:**
>
> - A datapoint is classified based on the majority class of its K-nearest neighbors
> - K = number of nearest data points considered
> - Uses distance
> - No explicit training phase – lazy learner

## How KNN Works (step by step)
<!-- bite: 54ffbd34-a60f-46df-bdb1-8800e0dca5d4 -->

1. Choose a value for K
2. Calculate the distance between the new point and all training points
3. Select the K closest points

**Classification** → Majority vote. **Regression** → Average value.

Here it is with K = 3. The three closest training points to the new grey point are two blue and one orange, so the vote says blue.

![KNN with K = 3: a new grey point among orange class A points and blue class B points; its three nearest neighbours, circled inside a dashed ring, are two blue and one orange, so it is predicted as B.](../images/knn-k3-vote.svg)

## K-Neighbors Classification
<!-- bite: 4258d2f8-5e0d-45b2-819d-5f4e8b1648ed -->

In its simplest version, the KNN algorithm only considers exactly one nearest neighbor, which is the closest training data point to the point we want to make the prediction for. The prediction is then simply the known output for this training point.

Next: how KNN decides which point is "closest".

## Measuring "closest"
<!-- bite: 8e772599-1c05-42c9-9176-be6751040451 -->

Step 2 says "calculate the distance". KNN usually uses the straight-line distance, the same one you get from Pythagoras on a grid ([[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]]). For a new point $q = (q_1, q_2)$ and a training point $p = (p_1, p_2)$:

$$
d(p, q) = \sqrt{(p_1 - q_1)^2 + (p_2 - q_2)^2}
$$

Take the difference on each feature, square it, add the squares, then take the square root. With three features you add a third square under the root, and each extra feature adds one more square.

This straight-line distance is called the **Euclidean distance**. It is not the only way to measure closeness, and [[machine-learning/06-classical-ml/03-distance-measures|Distance Measures]] shows the others. For now, Euclidean is all we need.

Next: four worked examples, each one a different case.

## Worked example 1: K = 1
<!-- bite: 16c699b2-072b-4205-b7c9-e5cfc79211c1 -->

Two classes, A and B, and two features. Here is the training data, and a new point $q = (3, 3)$. We use K = 1.

| Training point | Class | Working | Distance |
|---|---|---|---|
| (1, 1) | A | $\sqrt{(1-3)^2 + (1-3)^2} = \sqrt{4 + 4} = \sqrt{8}$ | 2.83 |
| (2, 4) | A | $\sqrt{(2-3)^2 + (4-3)^2} = \sqrt{1 + 1} = \sqrt{2}$ | 1.41 |
| (5, 3) | B | $\sqrt{(5-3)^2 + (3-3)^2} = \sqrt{4 + 0}$ | 2 |
| (6, 5) | B | $\sqrt{(6-3)^2 + (5-3)^2} = \sqrt{9 + 4} = \sqrt{13}$ | 3.61 |

The smallest distance is 1.41, to (2, 4). That point is class A, so with K = 1 **the prediction is A**.

## Seeing example 1
<!-- bite: 44ed6c8a-e530-4810-8c9c-29f79be8d035 -->

The new point (3, 3) and its four distances. The shortest line, 1.41, goes to (2, 4), class A.

![Example 1: the new point (3, 3) with lines to four training points, labelled with their distances: 1.41 to (2, 4) class A, 2 to (5, 3) class B, 2.83 to (1, 1) class A and 3.61 to (6, 5) class B. The nearest, (2, 4), is circled, so the prediction is A.](../images/knn-ex1-k1.svg)

## Worked example 2: K changes the answer
<!-- bite: fc37ec67-5f71-4674-9b1c-0c258e8fb56d -->

Same method, new data. The new point is $q = (4, 3)$. This time we sort the distances from smallest to largest, because we want to try two values of K.

| Rank | Training point | Class | Working | Distance |
|---|---|---|---|---|
| 1 | (4, 2) | A | $\sqrt{0^2 + 1^2} = \sqrt{1}$ | 1 |
| 2 | (5, 4) | B | $\sqrt{1^2 + 1^2} = \sqrt{2}$ | 1.41 |
| 3 | (3, 5) | B | $\sqrt{1^2 + 2^2} = \sqrt{5}$ | 2.24 |
| 4 | (6, 1) | B | $\sqrt{2^2 + 2^2} = \sqrt{8}$ | 2.83 |
| 5 | (1, 1) | A | $\sqrt{3^2 + 2^2} = \sqrt{13}$ | 3.61 |

- **K = 1:** only rank 1 counts, (4, 2), class A. The prediction is **A**.
- **K = 3:** ranks 1 to 3 vote: A, B, B. B wins 2 to 1, so the prediction is **B**.

One close A point decides everything when K = 1. With K = 3, two B points that are only a little further away outvote it. This is why K matters so much.

## Seeing example 2
<!-- bite: b0e302fd-1fcf-49b0-9cd8-110007ce0053 -->

The small ring is K = 1 and holds only one A. The big ring is K = 3 and holds one A and two B.

![Example 2: the new point (4, 3). A small ring holds only (4, 2), class A, so K = 1 predicts A. A bigger ring holds (4, 2) A, (5, 4) B and (3, 5) B, so K = 3 votes 2 B to 1 A and predicts B.](../images/knn-ex2-k-changes.svg)

## A shortcut: squared distances
<!-- bite: e62c8c16-38cf-4359-8cf1-e5cb6a7e7460 -->

To find the nearest points we only need to *rank* the distances, not know them exactly. If $a < b$, then $\sqrt{a} < \sqrt{b}$, so taking the square root never changes which distance is smaller.

That means we can stop at the sum of squares, called the **squared distance**, and skip every square root. For (2, 4) and (3, 3) in example 1, the squared distance is $1 + 1 = 2$ and the distance is $\sqrt{2} \approx 1.41$. Either one ranks the same.

Next: a three-feature example that uses the shortcut.

## Worked example 3: three features
<!-- bite: 4ebd7d40-ff1f-4564-91be-41965053201e -->

Now each flower has three measurements, rounded to whole centimetres: petal length, petal width and sepal length. The new flower is $q = (5, 2, 4)$, and K = 3. We rank by squared distance.

| Flower | Measurements | Class | Squared distance |
|---|---|---|---|
| P1 | (1, 0, 5) | setosa | $4^2 + 2^2 + 1^2 = 21$ |
| P2 | (2, 1, 5) | setosa | $3^2 + 1^2 + 1^2 = 11$ |
| P3 | (4, 1, 6) | versicolor | $1^2 + 1^2 + 2^2 = 6$ |
| P4 | (5, 2, 6) | versicolor | $0^2 + 0^2 + 2^2 = 4$ |
| P5 | (6, 2, 6) | virginica | $1^2 + 0^2 + 2^2 = 5$ |
| P6 | (7, 3, 7) | virginica | $2^2 + 1^2 + 3^2 = 14$ |

The three smallest are P4 (4), P5 (5) and P3 (6). They vote versicolor, virginica, versicolor, so **the prediction is versicolor**. If someone asks for the real distances, take the roots only now: $\sqrt{4} = 2$, $\sqrt{5} \approx 2.24$ and $\sqrt{6} \approx 2.45$.

## Seeing example 3
<!-- bite: 30de9a55-ae7c-43cc-b655-17fa713062d7 -->

Each bar is a squared distance, smallest at the top. The dashed line is where K = 3 stops counting.

![Example 3: bars of squared distance from the new flower (5, 2, 4), smallest first: P4 4 versicolor, P5 5 virginica, P3 6 versicolor, then P2 11 setosa, P6 14 virginica and P1 21 setosa. A dashed line after the third bar marks K = 3. The top three vote versicolor.](../images/knn-ex3-squared.svg)

## Worked example 4: a tie, and why K is usually odd
<!-- bite: 483bf16c-fc3c-4bcb-a60a-f742c04aa50b -->

The new point is $q = (3, 3)$. Sorted distances:

| Rank | Training point | Class | Working | Distance |
|---|---|---|---|---|
| 1 | (2, 3) | A | $\sqrt{1^2 + 0^2}$ | 1 |
| 2 | (3, 5) | B | $\sqrt{0^2 + 2^2}$ | 2 |
| 3 | (1, 1) | A | $\sqrt{2^2 + 2^2} = \sqrt{8}$ | 2.83 |
| 4 | (6, 3) | B | $\sqrt{3^2 + 0^2}$ | 3 |

- **K = 2:** one A and one B. The vote is a 1 to 1 tie, so the data gives no answer. A library has to fall back on some tie-break rule, and that rule, not your data, picks the class.
- **K = 3:** A, B, A. A wins 2 to 1, so the prediction is **A**. Notice how close it was: the next point, B at 3, only just missed the cut.

With two classes, an odd K can never tie, so pick K = 1, 3, 5 and so on. (With three classes even an odd K can tie, for example one vote each with K = 3.)

## Seeing example 4
<!-- bite: 9136515d-8007-4fb6-a263-8ebec7d53c58 -->

The small ring is K = 2: one A, one B, a tie. The big ring is K = 3, and the extra A breaks the tie.

![Example 4: the new point (3, 3). A small ring holds (2, 3) class A and (3, 5) class B, a 1 to 1 tie for K = 2. A bigger ring adds (1, 1) class A at 2.83, so K = 3 votes 2 A to 1 B and predicts A.](../images/knn-ex4-tie.svg)

Next: we stop working by hand and let scikit-learn do the same steps for us.

## Building my first model
<!-- bite: 75d45fb7-4336-4aec-b594-70b259a1634d -->

> **Note:**
>
> - K-nearest neighbors classifier is easy to understand
> - Building this model only consists of storing the training set
> - To make a prediction for a new data point, the algorithm finds the point on the training set that is closest to the new point, then it assigns the label of the training point to the new data point.
> - The K in K-nearest neighbors signifies that instead of using only the closest neighbor to the new data point, we can consider any fixed number K of neighbors in the training. For example, the closest 3 or 5 neighbors.

All machine learning models in scikit-learn are implemented in their own classes which are called **estimator classes**.

The most important parameter of K-Neighbors Classifier is the number of neighbors, which we will set to 1.

In code, that looks like this:

```python
knn = KNeighborsClassifier(n_neighbors=1)
```

## The Iris dataset
<!-- bite: 00cc89e9-85ce-4f17-a419-c583320a3a82 -->

Our first model learns from the Iris dataset of flowers. Two words first:

- The possible species are called **classes**
- The species of a single iris is called its **label**

The Iris dataset consists of 2 NumPy arrays, one containing the data which is referred to as **X** in scikit-learn, one containing the correct or desired outputs, which is called **y**.

1. **X**: A 2D array of features, with one row per data point and one column per feature.
2. **y**: A one dimensional array which here contains one class label, an integer ranging from 0-2, for each of the samples.

## K-Neighbors Algorithm Using scikit-learn
<!-- bite: 50c1ff28-3960-485b-a2c2-d0fd0e3b1a06 -->

- Split the data into a training and a test set so we can evaluate generalization performance.

> **Note:** **Decision boundary** is the divide between where the algorithm assigns class 0 versus where it assigns class 1.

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

## Check your understanding
<!-- bite: 7fa7563d-7fa1-4962-9f43-103c9c9c81d4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="234f9545" -->
   K = 3. The three nearest training points to a new flower have the labels setosa, versicolor, versicolor. What does KNN classification predict?

   - [ ] setosa
   - [x] versicolor
   - [ ] virginica

   <details><summary>Answer</summary>

   Versicolor. Classification uses a majority vote, and two of the three neighbours are versicolor.

   </details>

2. <!-- q: gap id="07720c41" answers="vote|majority vote;average|mean" -->
   Fill in the gaps. For classification, KNN takes a majority ___ of the K neighbours. For regression, it takes their ___.

   <details><summary>Answer</summary>

   Vote, then average. Classification → majority vote. Regression → average value.

   </details>

3. <!-- q: open id="388396ed" -->
   Why is KNN called a lazy learner?

   <details><summary>Answer</summary>

   Because it has no explicit training phase. Building the model only consists of storing the training set; all the work (computing distances) happens when we ask for a prediction.

   </details>

4. <!-- q: mcq id="58c40633" -->
   In the Iris dataset, what is y?

   - [ ] A 2D array of features, one row per flower
   - [x] A one-dimensional array holding the class label (0, 1 or 2) for each flower
   - [ ] The number of neighbours

   <details><summary>Answer</summary>

   y is the one-dimensional array of class labels. X is the 2D array of features, one row per flower and one column per measurement.

   </details>

5. <!-- q: gap id="2bd8a1cd" answers="decision boundary;random state|random_state" -->
   Fill in the gaps. The divide between where the algorithm assigns class 0 and where it assigns class 1 is the ___. The setting that controls the shuffling before the train/test split is the ___.

   <details><summary>Answer</summary>

   Decision boundary, then random state. A different `random_state` gives a different split, so the score moves a little.

   </details>

## Check your understanding: worked problems
<!-- bite: 44a40b63-67d2-4008-9352-bbf803cf3696 -->

Work each one out on paper first, then answer.

1. <!-- q: exact id="e9466e5f" answer="10" -->
   KNN uses the straight-line (Euclidean) distance. What is the distance between the new point (1, 3) and the training point (7, 11)?

   <details><summary>Answer</summary>

   10. $\sqrt{(7-1)^2 + (11-3)^2} = \sqrt{36 + 64} = \sqrt{100} = 10$.

   </details>

2. <!-- q: mcq id="38dcb48a" -->
   K = 1. Which class does KNN predict for the new point (3, 2)?

   | Training point | Class |
   |---|---|
   | (1, 2) | A |
   | (2, 5) | A |
   | (4, 3) | B |
   | (6, 1) | B |

   - [ ] A
   - [x] B

   <details><summary>Answer</summary>

   B. The distances are 2, $\sqrt{10} \approx 3.16$, $\sqrt{2} \approx 1.41$ and $\sqrt{10} \approx 3.16$. The nearest is (4, 3) at 1.41, class B.

   </details>

3. <!-- q: mcq id="62c6560c" -->
   K = 3. Which class does KNN predict for the new point (5, 5)?

   | Training point | Class |
   |---|---|
   | (4, 4) | A |
   | (7, 6) | A |
   | (5, 7) | B |
   | (2, 5) | B |
   | (8, 8) | B |

   - [x] A
   - [ ] B

   <details><summary>Answer</summary>

   A. Sorted distances: (4, 4) A at 1.41, (5, 7) B at 2, (7, 6) A at 2.24, (2, 5) B at 3, (8, 8) B at 4.24. The three nearest vote A, B, A, so A wins 2 to 1, even though B has more points overall.

   </details>

4. <!-- q: exact id="9a2e61e4" answer="5" -->
   Each point has three features. What is the Euclidean distance between (2, 4, 1) and (5, 0, 1)?

   <details><summary>Answer</summary>

   5. $\sqrt{(5-2)^2 + (0-4)^2 + (1-1)^2} = \sqrt{9 + 16 + 0} = \sqrt{25} = 5$.

   </details>

5. <!-- q: mcq id="bb3e3de5" -->
   A new point's five nearest training points, sorted by distance, are: A at 1.0, B at 1.4, A at 2.0, B at 2.2 and A at 3.1. What do K = 4 and K = 5 give?

   - [ ] K = 4 predicts A; K = 5 predicts A
   - [x] K = 4 is a 2 to 2 tie; K = 5 predicts A
   - [ ] K = 4 predicts B; K = 5 predicts B
   - [ ] K = 4 is a tie; K = 5 is also a tie

   <details><summary>Answer</summary>

   K = 4 takes A, B, A, B: a 2 to 2 tie, so the data gives no answer. K = 5 adds the A at 3.1, so A wins 3 to 2.

   </details>

## Before moving on
<!-- bite: 195e6d85-e4ce-4ac7-9088-bcc4ddc4ffdd -->

KNN stores the training set. To predict, it measures the distance to every training point, takes the K closest, and votes (classification) or averages (regression).

**Next:** [[machine-learning/06-classical-ml/02-k-nearest-neighbours-2|K-Nearest Neighbours 2]]. We used KNN for classification here. Next is the regression version, and the bigger idea KNN belongs to: instance-based learning.

## About this lesson
<!-- bite: 806ad64a-23f7-4cb1-91c3-90a85f1b6216 -->

**Level:** Beginner. **Covers:** how KNN works, Euclidean distance, four worked KNN classifications by hand (K = 1, K changing the answer, three features with the squared-distance shortcut, a tie), K-neighbours classification, estimator classes in scikit-learn, the Iris dataset, decision boundaries and random state. Part 1 of 2 on KNN. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The example numbers and pictures are asserted by `scripts/diagrams/ml_knn_examples.py`.
