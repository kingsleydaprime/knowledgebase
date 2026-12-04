---
id: d932c93f-8218-4b49-a215-37f5d92c5a8d
---

# K-Nearest Neighbours 4: Instance-Based Learning and Choosing K

KNN is a lazy learner: it stores the data and does all its work when a question arrives.

## Before you start
<!-- bite: ab83b6df-4a5e-42d8-9b83-99c4ec2eb58d -->

Read [[machine-learning/06-classical-ml/03-k-nearest-neighbours-3|K-Nearest Neighbours 3]] first.

After this lesson you will be able to:

- explain instance-based (lazy) learning and how it differs from building a model;
- list its advantages and disadvantages, especially on large datasets;
- say how K and the number of features affect KNN.

## What instance-based learning is
<!-- bite: 551929c6-9fbd-4fcf-92ff-d4f95e72976c -->

KNN never builds a model during training. It keeps every training example and waits until a question arrives, then does all the work. That idea has a name, instance-based learning, and it explains both KNN's strengths and its costs.

Next: KNN's strengths and parameters, then instance-based learning in general, then choosing K.

## Strengths, Weaknesses and Parameters of KNN
<!-- bite: f839a4bc-f6f0-47d5-aeea-661b17796fff -->

Two important parameters to the KNeighbors classifiers:

- The number of neighbours
- How you measure distance between points

Strengths and weaknesses:

- It is very easy to understand, often gives reasonable performance without a lot of adjustments.
- It is very fast, but when the training set is very large (meaning a large number of features or samples) prediction can be slow.

> **Note:** A sparse dataset is a dataset in which most features are 0 most of the time.

## Instance-Based Learning
<!-- bite: efdfddbc-1579-457b-9af9-345abaacb9fc -->

KNN is one example of a bigger idea called instance-based learning. Instance-based learning, also known as **memory-based learning** or **lazy learning**, is a type of machine learning where the algorithm stores instances of training data and uses them to make predictions on new data. Instead of explicitly creating a model during the training phase, instance-based learning methods delay the generalization process until a query is made during the prediction phase.

## Key characteristics of instance-based learning
<!-- bite: fad4364f-1071-4b7b-95ae-6e369691e847 -->

- **Lazy learning:** No explicit model is built during training. The algorithm simply stores the training instances. Generalization occurs at the time of prediction.
- **Similarity-based:** Predictions are made based on the similarity between the new data instance and stored training instances. Common similarity measures include Euclidean distance, Manhattan distance, cosine similarity.
- **Local decision making:** Decisions are made based on the local neighbourhood of the input instance. The algorithm considers only a subset of the training data (e.g. k-nearest neighbours) to make a prediction.

## How instance-based learning works
<!-- bite: eca69ad0-f3dd-44fd-81e1-399203eeb3bf -->

1. Store all training data (instances)
2. When a new query instance arrives:
   - compute distance/similarities to the stored instances
   - select the nearest neighbours
3. Predict output using the neighbours (vote or average)

## Advantages of instance-based learning
<!-- bite: d8cdec6c-0502-4a52-ba27-dab1ddc40447 -->

- It is easy to implement and understand
- It does not need a complex model training phase
- It can adapt quickly to new data without retraining the entire model
- It is useful for applications where the data distribution changes over time
- It is effective for problems where the decision boundary is irregular and cannot be easily captured by a global model

## Disadvantages of instance-based learning
<!-- bite: 4a8ad553-a10f-4857-8f4f-bb993b01b68b -->

- It has high storage requirements since all training instances are retained
- Prediction can be slow for large datasets due to the need to compute distances to all stored instances
- It can be sensitive to noisy data, as outliers can affect the prediction
- Its performance depends on the proper scaling of features, as different scales can distort distance calculations

## Choosing K, and why too many features hurt
<!-- bite: 42ba8cfb-2b50-424b-8750-60088c72e759 -->

The laziest algorithm, and the most intuitive: to classify a new point, find its `k` nearest points in the training data and take the majority vote (or average, for regression). There's **no training** — it just stores the data and does all the work at prediction time.

```python
from sklearn.neighbors import KNeighborsClassifier
KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)
```

- Simple, no assumptions about the data's shape, naturally handles multi-class.
- **Prediction is slow** (must compare to all training points) and it degrades in high dimensions (the "curse of dimensionality" — distances become meaningless when there are many features). Needs scaling, since it's distance-based.
- `k` is the key hyperparameter: small `k` overfits (noisy), large `k` oversmooths.

The *idea* — "similar inputs have similar outputs, measured by distance" — is exactly the intuition behind [[ai-engineering/06-rag-and-embeddings/index|semantic search over embeddings]], which is essentially KNN in a learned vector space.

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

2. <!-- q: gap id="d1f03417" answers="memory-based|memory based;lazy" -->
   Fill in the gaps. Instance-based learning is also known as ___ learning or ___ learning.

   <details><summary>Answer</summary>

   Memory-based, then lazy. The algorithm stores the training instances and delays generalization until a query is made.

   </details>

3. <!-- q: open id="bd3d3374" -->
   A shop has 10 million customers. Name two problems KNN will have, and say why.

   <details><summary>Answer</summary>

   High storage, because all training instances are kept. Slow predictions, because every prediction computes the distance to all stored instances. (Also: it needs scaled features and is hurt by noisy data.)

   </details>

## Before moving on
<!-- bite: 16af9664-7713-4456-b058-e4c6267c0778 -->

KNN is one example of instance-based learning: store the data, delay the work until a query arrives. Training costs nothing, but predictions are slow and memory-hungry on big data, the features must be scaled, and K has to be chosen: too small overfits, too large oversmooths.

**Next:** [[machine-learning/06-classical-ml/05-distance-measures|Distance Measures]]. Every step of KNN said "closest". Next we see the other ways that closeness can be measured.

## About this lesson
<!-- bite: 72d840d5-88c6-4a53-b18a-3bae1cb21e37 -->

**Level:** Beginner. **Covers:** strengths and parameters of KNN, instance-based learning (characteristics, how it works, advantages and disadvantages) and choosing K. Part 4 of 4 on KNN; past question 4(a) in the [[machine-learning/question-bank|question bank]] is on this lesson. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; headings, links and checks were added. The "Choosing K" part comes from the roadmap.sh machine-learning roadmap. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
