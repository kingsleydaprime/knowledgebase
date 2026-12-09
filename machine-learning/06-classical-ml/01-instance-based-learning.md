---
id: 20acd03a-309a-40a4-9779-148106ec37a0
---

# Instance-Based Learning

Most models we've met squeeze the data into a rule and throw the data away. But what if a learner kept the data itself? That's instance-based learning.

## Before you start
<!-- bite: e93430fe-e4b3-4f6c-9289-d5a22b6ad9d1 -->

You should know what supervised learning, labels and features are ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]) and what a model is ([[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]).

After this lesson you will be able to:

- say what instance-based (lazy) learning is, and how it differs from building a model;
- list its key characteristics and how it makes a prediction;
- give its advantages and disadvantages, especially on large datasets.

## What instance-based learning is
<!-- bite: fd54e617-eb28-489b-a99c-c120a3df05ee -->

Most learners you have met so far study the training data once and squeeze it into a model, such as a line or a set of rules, and then throw the data away. An instance-based learner does the opposite. It keeps every training example and does nothing until a new question arrives. Then it looks for the stored examples most like the question and answers from them.

Next: the idea in full, its three key characteristics, how it works step by step, and what it is good and bad at.

## Instance-Based Learning
<!-- bite: efdfddbc-1579-457b-9af9-345abaacb9fc -->

You'll hear this idea under three names. But what does it actually say, and why would anyone call a learner lazy?

Instance-based learning, also known as **memory-based learning** or **lazy learning**, is a type of machine learning where the algorithm stores instances of training data and uses them to make predictions on new data. Instead of explicitly creating a model during the training phase, instance-based learning methods delay the generalization process until a query is made during the prediction phase.

The best-known instance-based learner is K-nearest neighbours (KNN), the next lesson.

## Key characteristics of instance-based learning
<!-- bite: fad4364f-1071-4b7b-95ae-6e369691e847 -->

- **Lazy learning:** No explicit model is built during training. The algorithm simply stores the training instances. Generalization occurs at the time of prediction.
- **Similarity-based:** Predictions are made based on the similarity between the new data instance and stored training instances. Common similarity measures include Euclidean distance, Manhattan distance, cosine similarity.
- **Local decision making:** Decisions are made based on the local neighbourhood of the input instance. The algorithm considers only a subset of the training data (e.g. k-nearest neighbours) to make a prediction.

Euclidean, Manhattan, cosine: what are those? Each is a way of putting a number on how close two examples are. [[machine-learning/06-classical-ml/06-distance-measures|Distance Measures]], a few lessons on, works out the main ones.

## How instance-based learning works
<!-- bite: eca69ad0-f3dd-44fd-81e1-399203eeb3bf -->

1. Store all training data (instances)
2. When a new query instance arrives:
   - compute distance/similarities to the stored instances
   - select the nearest neighbours
3. Predict output using the neighbours (vote or average)

## Seeing eager and lazy learning
<!-- bite: 328322a3-948d-4cee-84b0-92f0b30ea8f0 -->

![Two ways to learn. An eager learner, such as a line fitted to the data, does its work at training time: it squeezes the examples into a model, keeps the model and can throw the data away. An instance-based (lazy) learner does nothing at training time but store the examples; when a question arrives it finds the stored examples most like it and answers from them](../images/sweep-instance-eager-lazy.svg)

Left, an eager learner: it fits a line at training time and answers a new question (?) by checking which side of the line it falls on. Right, a lazy learner: it stores every example and answers by looking at the nearest few, the dashed lines.

## Advantages of instance-based learning
<!-- bite: d8cdec6c-0502-4a52-ba27-dab1ddc40447 -->

- It is easy to implement and understand
- It does not need a complex model training phase
- It can adapt quickly to new data without retraining the entire model
- It is useful for applications where the data distribution changes over time
- It is effective for problems where the decision boundary is irregular and cannot be easily captured by a global model

That last point uses a new phrase. But what is a decision boundary? It's the line or curve on a plot where the prediction switches from one class to the other.

## Disadvantages of instance-based learning
<!-- bite: 4a8ad553-a10f-4857-8f4f-bb993b01b68b -->

- It has high storage requirements since all training instances are retained
- Prediction can be slow for large datasets due to the need to compute distances to all stored instances
- It can be sensitive to noisy data, as outliers can affect the prediction
- Its performance depends on the proper scaling of features, as different scales can distort distance calculations

Scaling is back from [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]]. In short: it puts every feature on a similar range, so a feature measured in thousands (income in naira) doesn't drown one measured in ones (number of children).

## Check your understanding
<!-- bite: 7f334c4b-d78f-4d7e-ba54-79d240afaae7 -->

Try each one before you open the answer.

1. <!-- q: gap id="d1f03417" answers="memory-based|memory based;lazy" -->
   Fill in the gaps. Instance-based learning is also known as ___ learning or ___ learning.

   <details><summary>Answer</summary>

   Memory-based, then lazy. The algorithm stores the training instances and delays generalization until a query is made.

   </details>

2. <!-- q: mcq id="94cebf2f" -->
   What is the main characteristic of instance-based learning?

   - [ ] It builds a general model before making predictions
   - [ ] It does not need labelled data
   - [x] It delays computation until a query instance arrives
   - [ ] It is used for dimensionality reduction

   <details><summary>Answer</summary>

   It delays computation until a query arrives. Training only stores the examples; the work of comparing and deciding happens at prediction time.

   </details>

3. <!-- q: mcq id="b69a0e5c" -->
   What is the main disadvantage of instance-based learning?

   - [ ] It is expensive to train
   - [x] It needs a lot of computation at prediction time
   - [ ] It cannot work with numbers
   - [ ] It forgets the training data

   <details><summary>Answer</summary>

   Prediction is expensive: every new question is compared with all the stored examples. Training is cheap, because it only stores them.

   </details>

4. <!-- q: open id="766be091" -->
   A hospital keeps adding new patient records every day and wants predictions that use the newest cases straight away. Give one reason an instance-based learner suits this, and one problem it will run into as the records grow.

   <details><summary>Answer</summary>

   It suits it because a new record is used as soon as it is stored, with no retraining. The problem: storage grows with every record, and each prediction gets slower because it compares the question with all stored records.

   </details>

## Flashcards
<!-- bite: 491d948b-5e7c-4eb2-824a-f60969f64a11 -->

1. <!-- card: id="e9df7333" --> What is instance-based learning?

   <details><summary>Answer</summary>

   Learning that keeps every training example instead of building a model. When a new question arrives, it finds the most similar stored examples and answers from them.

   </details>

2. <!-- card: id="dd81a9da" --> What are the three steps an instance-based learner takes to predict?

   <details><summary>Answer</summary>

   1. Store all the training examples.
   2. When a query arrives, measure its distance to the stored examples and pick the nearest.
   3. Predict from those neighbours: a vote for a class, or an average for a number.

   </details>

3. <!-- card: id="4721611e" --> Name three measures of how similar two examples are.

   <details><summary>Answer</summary>

   Euclidean distance, Manhattan distance and cosine similarity.

   </details>

4. <!-- card: id="3989ef0e" --> What does "local decision making" mean in instance-based learning?

   <details><summary>Answer</summary>

   The prediction uses only the neighbourhood of the query (for example its k nearest examples), not the whole training set.

   </details>

5. <!-- card: id="9e8a4039" --> Why does an instance-based learner adapt quickly to new data?

   <details><summary>Answer</summary>

   A new example is simply added to the store. Nothing needs retraining.

   </details>

6. <!-- card: id="140e443c" --> Why does feature scaling matter for an instance-based learner?

   <details><summary>Answer</summary>

   Predictions rest on distances. A feature with a big range swamps the others in the distance unless the features are scaled.

   </details>

7. <!-- card: id="e33e1bb1" --> What is the best-known instance-based learner?

   <details><summary>Answer</summary>

   K-nearest neighbours (KNN).

   </details>

## Before moving on
<!-- bite: 425a09d2-e780-4f25-bfaf-62cd785a1c18 -->

An instance-based learner stores the training examples and answers each question by comparing it with the most similar ones. Training costs almost nothing; prediction does all the work, so it needs memory and time on large data, and it is hurt by noise and unscaled features.

**Next:** [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]]. KNN is the classic instance-based learner. Next we work it by hand: store the points, measure distances, and let the nearest ones vote.

## About this lesson
<!-- bite: b2771a7a-6d7b-4361-9c30-6ba6ca3739a4 -->

**Level:** Beginner. **Covers:** instance-based (lazy) learning: what it is, its key characteristics, how it works, and its advantages and disadvantages. SSG 535 past papers ask for these directly (define instance-based learning; its main characteristic; its main disadvantage; discuss its advantages and disadvantages), and past question 4(a) in the [[machine-learning/question-bank|question bank]] is on this lesson. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the opening section, links and checks were added. Moved out of K-Nearest Neighbours 4 on 2026-12-05 so the idea comes before its best-known example.
