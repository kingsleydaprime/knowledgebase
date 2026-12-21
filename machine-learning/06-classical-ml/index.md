# 06 — Classical ML

**Classical machine learning is the set of models that came before deep learning.**

They are models that predict from the closest examples, ask questions in a tree, use probability, or draw a line through the data. They are still the right tool for most spreadsheet-style data, they train in seconds, and you can usually explain why they made a prediction.

Start at lesson 2 and go in order. Big topics are split into numbered parts (Decision Trees 1 to 8), and each part builds on the one before.

## What you'll be able to do

By the end of this section you will be able to:

- predict from the closest examples with KNN and LVQ, using the right distance measure;
- grow a decision tree by hand with entropy and with Gini, and stop it from memorising;
- build a naive Bayes spam filter by hand and in scikit-learn, and work out probabilities in a Bayesian network;
- fit linear and logistic regression, and separate curved data with kernels and SVMs;
- cluster with K-means, choose the number of groups, and shrink columns with PCA;
- compare parametric and non-parametric classifiers and test them with kappa, MAE and RMSE.

## Predicting from the closest examples

1. [[machine-learning/06-classical-ml/01-instance-based-learning|01 — Instance-Based Learning]] — lazy learning: keep the examples, answer from the most similar ones; its characteristics, advantages and disadvantages.
2. [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|02 — K-Nearest Neighbours 1]] — how KNN predicts from the closest training points, worked by hand
3. [[machine-learning/06-classical-ml/03-k-nearest-neighbours-2|03 — K-Nearest Neighbours 2]] — your first KNN model in scikit-learn, on the Iris dataset
4. [[machine-learning/06-classical-ml/04-k-nearest-neighbours-3|04 — K-Nearest Neighbours 3]] — predicting numbers with KNN, and scoring them with R²
5. [[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|05 — K-Nearest Neighbours 4]] — KNN's strengths, weaknesses and costs, and choosing K
6. [[machine-learning/06-classical-ml/06-distance-measures|06 — Distance Measures]] — the ways of measuring how close two points are, worked by hand
7. [[machine-learning/06-classical-ml/07-learning-vector-quantization-1|07 — Learning Vector Quantization 1]] — keeping a few typical points instead of the whole training set, and the update rule
8. [[machine-learning/06-classical-ml/08-learning-vector-quantization-2|08 — Learning Vector Quantization 2]] — more training steps, and predicting with the trained prototypes

## Asking questions: decision trees

9. [[machine-learning/06-classical-ml/09-decision-trees-1|09 — Decision Trees 1]] — the parts of a tree, and entropy: how mixed a set is
10. [[machine-learning/06-classical-ml/10-decision-trees-2|10 — Decision Trees 2]] — information gain: how much a split helps
11. [[machine-learning/06-classical-ml/11-decision-trees-3|11 — Decision Trees 3]] — Play Tennis by hand: choosing the first question
12. [[machine-learning/06-classical-ml/12-decision-trees-4|12 — Decision Trees 4]] — Play Tennis by hand: growing the branches to the final tree
13. [[machine-learning/06-classical-ml/13-decision-trees-5|13 — Decision Trees 5]] — the second way of choosing a question (Gini), and the Weekend Decision root
14. [[machine-learning/06-classical-ml/14-decision-trees-6|14 — Decision Trees 6]] — the Weekend Decision by hand: growing the branches
15. [[machine-learning/06-classical-ml/15-decision-trees-7|15 — Decision Trees 7]] — both ways side by side on the same small table
16. [[machine-learning/06-classical-ml/16-decision-trees-8|16 — Decision Trees 8]] — stopping a tree from memorising, and many trees working together

## Using probability

17. [[machine-learning/06-classical-ml/17-naive-bayes-1|17 — Naive Bayes 1]] — fast classifiers that look at each feature on its own
18. [[machine-learning/06-classical-ml/18-naive-bayes-2|18 — Naive Bayes 2]] — multinomial naive Bayes and turning text into a bag of words
19. [[machine-learning/06-classical-ml/19-naive-bayes-3|19 — Naive Bayes 3]] — a spam filter classified by hand from word counts
20. [[machine-learning/06-classical-ml/20-naive-bayes-4|20 — Naive Bayes 4]] — the same spam filter in scikit-learn
21. [[machine-learning/06-classical-ml/21-bayesian-networks-1|21 — Bayesian Networks 1]] — a graph of how variables affect each other, and Bayes theorem
22. [[machine-learning/06-classical-ml/22-bayesian-networks-2|22 — Bayesian Networks 2]] — working out real probabilities from the network

## Drawing lines and curves

23. [[machine-learning/06-classical-ml/23-linear-models-1|23 — Linear Models 1]] — predicting a number from a weighted sum, and fitting the line by least squares
24. [[machine-learning/06-classical-ml/24-linear-models-2|24 — Linear Models 2]] — logistic regression for classes, and regularization
25. [[machine-learning/06-classical-ml/25-kernel-machines-1|25 — Kernel Machines 1]] — handling data a straight line can't separate: kernels and the kernel trick
26. [[machine-learning/06-classical-ml/26-kernel-machines-2|26 — Kernel Machines 2]] — support vector machines and the widest margin

## Finding structure without labels

27. [[machine-learning/06-classical-ml/27-clustering-1|27 — Clustering 1]] — grouping similar data points, and K-means by hand
28. [[machine-learning/06-classical-ml/28-clustering-2|28 — Clustering 2]] — the four other kinds of clustering
29. [[machine-learning/06-classical-ml/29-clustering-3|29 — Clustering 3]] — choosing the number of groups and checking they are good
30. [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|30 — Dimensionality Reduction with PCA]] — shrinking many columns down to a few

## Learning rules

31. [[machine-learning/06-classical-ml/31-inductive-logic-programming|31 — Inductive Logic Programming]] — learning readable if-then rules from examples

## Pattern recognition and comparing classifiers

32. [[machine-learning/06-classical-ml/32-pattern-recognition-1|32 — Pattern Recognition 1: What It Is and the Steps]] — recognising patterns in data, and the five steps of building a system
33. [[machine-learning/06-classical-ml/33-pattern-recognition-2|33 — Pattern Recognition 2: The Four Phases and Statistical Models]] — the four phases, and a nearest-mean classifier by hand
34. [[machine-learning/06-classical-ml/34-pattern-recognition-3|34 — Pattern Recognition 3: Structural and Neural Models]] — the other two kinds of model, and choosing one
35. [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|35 — Parametric and Non-Parametric Classifiers 1: The Course's Tree and Two Definitions]] — assuming a shape for the data or not
36. [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2|36 — Parametric and Non-Parametric Classifiers 2: A Gaussian Against a Parzen Window]] — fitting a bell curve versus letting the data decide, and when the bell curve gets it wrong
37. [[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3|37 — Parametric and Non-Parametric Classifiers 3: Training, Testing and Kappa]] — the process of testing a classifier, and kappa
38. [[machine-learning/06-classical-ml/38-parametric-and-non-parametric-classifiers-4|38 — Parametric and Non-Parametric Classifiers 4: MAE, RMSE and the Paper's Results]] — error measures, and why a training-set score can't be trusted

When you finish, try the past paper in the [[machine-learning/question-bank|question bank]].

## Related

[[machine-learning/05-model-evaluation/index|Model Evaluation]] — how to judge these models

[[machine-learning/08-deep-learning/index|Deep Learning]] — when to reach past classical ML

[[machine-learning/04-probability-and-statistics/index|Probability and Statistics]] — the maths underneath

## About this section

- **Level:** intermediate.
- **Sources:** lessons 2–17, 21–29 and 31 follow the SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester, in the order they were taught. Lessons 18–20 follow the class slides on multinomial naive Bayes. Lessons 32–38 follow the SSG 518 (Artificial Intelligence II) class notes on pattern recognition and the course paper on parametric and non-parametric classifiers (Kumar and Sahoo, 2012). Lesson 30 and the ensembles, regularization and scikit-learn SVM parts come from the roadmap.sh machine-learning roadmap.
- **Checked:** not run yet; the outputs in these lessons are what the code should print.
