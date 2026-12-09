---
id: d932c93f-8218-4b49-a215-37f5d92c5a8d
---

# K-Nearest Neighbours 4: Strengths, Weaknesses and Choosing K

We can now use KNN for classes and for numbers. But when is it a good choice, and how do you choose K?

## Before you start
<!-- bite: ab83b6df-4a5e-42d8-9b83-99c4ec2eb58d -->

Read [[machine-learning/06-classical-ml/04-k-nearest-neighbours-3|K-Nearest Neighbours 3]] first.

After this lesson you will be able to:

- give KNN's two main parameters and its strengths and weaknesses;
- say how K and the number of features affect KNN.

## What this part covers
<!-- bite: 551929c6-9fbd-4fcf-92ff-d4f95e72976c -->

KNN is an instance-based learner ([[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]]): it keeps every training example and does all its work when a question arrives. That explains both its strengths and its costs.

Next: KNN's parameters, strengths and weaknesses, then how to choose K.

## Strengths, Weaknesses and Parameters of KNN
<!-- bite: f839a4bc-f6f0-47d5-aeea-661b17796fff -->

Two important parameters to the KNeighbors classifiers:

- The number of neighbours
- How you measure distance between points

Strengths and weaknesses:

- It is very easy to understand, often gives reasonable performance without a lot of adjustments.
- It is very fast, but when the training set is very large (meaning a large number of features or samples) prediction can be slow.

You'll see the word "sparse" in exam questions about KNN. But what is a sparse dataset?

> **Note:** A sparse dataset is a dataset in which most features are 0 most of the time.

## Choosing K, and why too many features hurt
<!-- bite: 42ba8cfb-2b50-424b-8750-60088c72e759 -->

The laziest algorithm, and the most intuitive: to classify a new point, find its `k` nearest points in the training data and take the majority vote (or average, for regression). There's **no training** — it just stores the data and does all the work at prediction time.

```python
from sklearn.neighbors import KNeighborsClassifier
KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)
```

## What KNN costs you
<!-- bite: 717e4498-3833-454d-b87d-3c858f7ee2f6 -->

So KNN is simple. But what does that simplicity cost, and where does K come in?

- Simple, no assumptions about the data's shape, naturally handles multi-class.
- **Prediction is slow** (must compare to all training points) and it degrades in high dimensions (the "curse of dimensionality" — distances become meaningless when there are many features). Needs scaling, since it's distance-based.
- `k` is the key hyperparameter: small `k` overfits (noisy), large `k` oversmooths.

"Hyperparameter" is back from [[machine-learning/05-model-evaluation/09-validation-and-tuning-2|Validation and Tuning 2]]: a setting you choose before training, not a number the model learns. So you pick `k` the same way, by trying a few values with cross-validation.

The *idea* — "similar inputs have similar outputs, measured by distance" — is exactly the intuition behind [[ai-engineering/06-rag-and-embeddings/index|semantic search over embeddings]], which is essentially KNN in a learned vector space.

## Seeing the curse of dimensionality
<!-- bite: 08afadb2-b378-4bfb-b9ec-a3023486c394 -->

![Why too many features hurt KNN, measured. For 300 random points and a random query, the ratio of the nearest distance to the farthest, averaged over 20 queries. With 2 features the nearest point is about 0.03 of the way to the farthest: near really means near. With 1000 features the ratio is about 0.91: every point is almost equally far, so "nearest" stops meaning much](../images/sweep-knn-curse-of-dimensionality.svg)

Measured, not assumed: 300 random points and a random query, the nearest distance divided by the farthest. With 2 features the nearest point is far nearer than the farthest (0.03). With 1000 features the ratio is 0.91: every point is about equally far, so "nearest" stops meaning much.

## Check your understanding
<!-- bite: 6128aa88-bb26-46ec-b286-2454307e2079 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d83e0cb" -->
   K is the key hyperparameter. What happens when K is very small?

   - [x] The model overfits and is noisy
   - [ ] The model oversmooths
   - [ ] Nothing, K doesn't matter

   <details><summary>Answer</summary>

   Small K overfits (noisy). Large K oversmooths.

   </details>

2. <!-- q: open id="bd3d3374" -->
   A shop has 10 million customers. Name two problems KNN will have, and say why.

   <details><summary>Answer</summary>

   High storage, because all training instances are kept. Slow predictions, because every prediction computes the distance to all stored instances. (Also: it needs scaled features and is hurt by noisy data.)

   </details>

3. <!-- q: open id="2a205407" -->
   A dataset has house size in square metres (50 to 400) and number of bedrooms (1 to 6). Why will KNN give poor answers if you use the raw numbers, and what should you do?

   <details><summary>Answer</summary>

   KNN measures distance, so the feature with the bigger range (size) swamps the other: a difference of 1 bedroom counts for almost nothing next to a difference of 100 square metres. Scale the features first (for example to 0–1 or to standard scores) so each one counts fairly.

   </details>

## Before moving on
<!-- bite: 16af9664-7713-4456-b058-e4c6267c0778 -->

KNN is easy to understand and needs no training, but predictions are slow and memory-hungry on big data, the features must be scaled, and too many features make distances meaningless. K has to be chosen: too small overfits, too large oversmooths.

**Next:** [[machine-learning/06-classical-ml/06-distance-measures|Distance Measures]]. Every step of KNN said "closest". Next we see the other ways that closeness can be measured.

## About this lesson
<!-- bite: 72d840d5-88c6-4a53-b18a-3bae1cb21e37 -->

**Level:** Beginner. **Covers:** the parameters, strengths and weaknesses of KNN, and choosing K. Part 4 of 4 on KNN. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; headings, links and checks were added. The "Choosing K" part comes from the roadmap.sh machine-learning roadmap. Split from the longer lesson on 2026-12-04, so each part fits one sitting. Its instance-based learning sections moved to their own lesson (06/01) on 2026-12-05.
