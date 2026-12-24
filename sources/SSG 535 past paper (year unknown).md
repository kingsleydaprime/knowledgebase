# SSG 535 past paper, 2024/25

Pasted by Kingsley on 2026-12-05. It is the 2024/2025 first-semester paper (found 2026-12-24 from a scan, which says 120 minutes and prints Q3(d) with no confusion matrix). Kept as he gave it; still to be added to the [[machine-learning/question-bank|ML question bank]] (see BUILD-PLAN). Already in the bank: Section B Q2(a) (as "SSG 535 practice question 1") and Q3(d) (as "SSG 535 practice question 2"). Q3(d) arrived without its confusion-matrix results.

---

**SSG 535: INTRODUCTION TO MACHINE LEARNING**
University of Lagos | Faculty of Engineering | Department of Systems Engineering

Instruction: Answer ALL the questions in Section A and ANY TWO questions in Section B.

## SECTION A: Answer ALL

1. What is the primary function of a decision tree in machine learning?
   A. Clustering data
   B. Predicting categorical and numerical outcomes
   C. Reducing dimensionality
   D. Performing feature scaling
2. Which of the following is NOT a splitting criterion in decision trees?
   A. Gini Index
   B. Information Gain
   C. Entropy
   D. Mean Squared Error
3. What does the "leaf node" in a decision tree represent?
   A. A node that contains a decision rule
   B. A node with child nodes
   C. A node that represents the final prediction/class
   D. A node that has a single feature
4. In decision trees, which term describes the purity of a node?
   A. Precision
   B. Gini Index
   C. Recall
   D. R-squared
5. What is a Bayesian Network?
   A. A type of supervised learning algorithm
   B. A probabilistic graphical model that represents variables and their dependencies
   C. A deterministic model for rule-based systems
   D. A clustering algorithm used for unsupervised learning
6. Which of the following best represents the structure of a Bayesian Network?
   A. Undirected Graph
   B. Directed Acyclic Graph (DAG)
   C. Fully Connected Graph
   D. Bipartite Graph
7. What does each node in a Bayesian Network represent?
   A. A single feature value
   B. A probability distribution over a random variable
   C. A deterministic outcome
   D. A clustering center
8. What assumption is made in Bayesian Networks to simplify computations?
   A. All variables are independent
   B. Conditional independence between some variables
   C. All edges form cycles
   D. No prior knowledge is required
9. Which of the following is an advantage of Bayesian Networks?
   A. They cannot handle missing data
   B. They only work with categorical data
   C. They explicitly model uncertainty using probability
   D. They require all variables to be independent
10. What is Instance-Based Learning (IBL) in Machine Learning?
    A. A type of supervised learning that memorizes training data and makes predictions based on it
    B. A method that creates a mathematical model from the dataset
    C. A technique used only for clustering
    D. A method that eliminates training data after learning
11. Which of the following is an example of an Instance-Based Learning algorithm?
    A. Decision Trees
    B. Naïve Bayes
    C. k-Nearest Neighbors (k-NN)
    D. Logistic Regression
12. What is the main characteristic of Instance-Based Learning?
    A. It builds a general model before making predictions
    B. It does not require labeled data
    C. It delays computation until a query instance is encountered
    D. It is used for dimensionality reduction
13. What is the primary disadvantage of Instance-Based Learning algorithms?
    A. They are computationally expensive during training
    B. They require a lot of computation at prediction time
    C. They do not work with non-numeric data
    D. They require feature scaling
14. In k-Nearest Neighbors (k-NN), how is the label of a new data point determined?
    A. By finding the most common label among the k-nearest training examples
    B. By computing the average of all data labels
    C. By constructing a decision tree
    D. By applying gradient descent
15. Which distance metric is most commonly used in k-Nearest Neighbors (k-NN)?
    A. Manhattan Distance
    B. Euclidean Distance
    C. Hamming Distance
    D. Cosine Similarity
16. What is the primary purpose of using a kernel in machine learning?
    A. To increase the number of training examples
    B. To transform data into a higher-dimensional space for better classification
    C. To reduce the number of features in the dataset
    D. To eliminate the need for labeled data
17. Kernel methods are most commonly associated with which machine learning algorithm?
    A. Decision Trees
    B. k-Nearest Neighbors
    C. Support Vector Machines (SVM)
    D. Naïve Bayes
18. What is the "Kernel Trick" in machine learning?
    A. A technique that allows the transformation of non-linearly separable data into a higher-dimensional space
    B. A method to reduce the number of training examples
    C. A way to replace missing data in a dataset
    D. A technique for speeding up neural network training
19. Which of the following is NOT a commonly used kernel function?
    A. Polynomial Kernel
    B. Radial Basis Function (RBF) Kernel
    C. Gaussian Kernel
    D. Activation Kernel
20. The Radial Basis Function (RBF) kernel is also known as:
    A. Polynomial Kernel
    B. Sigmoid Kernel
    C. Gaussian Kernel
    D. Linear Kernel
21. Which of the following machine learning tasks is best suited for kernel-based methods?
    A. Clustering
    B. Dimensionality Reduction
    C. Non-linear Classification
    D. Reinforcement Learning
22. What is Clustering in machine learning?
    A. A type of supervised learning used for classification
    B. A technique for grouping similar data points together
    C. A method used only for image recognition
    D. A type of reinforcement learning
23. Which of the following is NOT a clustering algorithm?
    A. K-Means
    B. Hierarchical Clustering
    C. Support Vector Machine (SVM)
    D. DBSCAN
24. In K-Means clustering, what does the parameter 'K' represent?
    A. The number of iterations
    B. The number of clusters
    C. The number of nearest neighbors
    D. The number of features in the dataset
25. What metric does K-Means clustering use to evaluate cluster assignments?
    A. Cosine Similarity
    B. Manhattan Distance
    C. Euclidean Distance
    D. Jaccard Similarity
26. What is Inductive Logic Programming (ILP)?
    A. A type of supervised learning that learns from structured logical representations
    B. A method used for clustering large datasets
    C. A probabilistic learning algorithm
    D. A technique used exclusively in reinforcement learning
27. Inductive Logic Programming (ILP) is mainly based on which of the following?
    A. Decision Trees
    B. First-Order Logic (FOL)
    C. Neural Networks
    D. k-Nearest Neighbors (k-NN)
28. Which of the following is the primary goal of ILP?
    A. To discover new logical rules from given examples and background knowledge
    B. To classify unstructured data
    C. To optimize gradient descent algorithms
    D. To perform dimensionality reduction
29. Which of the following fields commonly use ILP?
    A. Bioinformatics and Drug Discovery
    B. Image Recognition
    C. Time-Series Forecasting
    D. Unsupervised Anomaly Detection
30. Which logic programming language is most commonly used in ILP?
    A. Python
    B. Prolog
    C. C++
    D. R

## SECTION B: Answer ANY TWO questions in this section

### Question One

You are given the following dataset. Implement a Decision Tree using manual calculations for Entropy and Gini Impurity, then construct the resulting tree. (20 marks)

| Day | Weather | Temperature | Humidity | Wind | Play? |
| --- | --- | --- | --- | --- | --- |
| 1 | Sunny | Hot | High | Weak | No |
| 2 | Cloudy | Hot | High | Weak | Yes |
| 3 | Sunny | Mild | Normal | Strong | Yes |
| 4 | Cloudy | Mild | High | Strong | Yes |
| 5 | Rainy | Mild | High | Strong | No |
| 6 | Rainy | Cool | Normal | Strong | No |
| 7 | Rainy | Mild | High | Weak | Yes |
| 8 | Sunny | Hot | High | Strong | No |
| 9 | Cloudy | Hot | Normal | Weak | Yes |
| 10 | Rainy | Mild | High | Strong | No |

### Question Two

a) Given the table below, calculate the Mean Absolute Percentage Error (MAPE), R-squared (R²) Score, and the RMSE. (10 marks)

| Index | Actual Values | Predicted Values |
| --- | --- | --- |
| 0 | 88 | 77.95 |
| 1 | 78 | 75.54 |
| 2 | 64 | 65.96 |
| 3 | 92 | 87.35 |
| 4 | 57 | 57.40 |
| 5 | 70 | 69.20 |
| 6 | 88 | 88.11 |
| 7 | 68 | 65.86 |
| 8 | 72 | 69.34 |
| 9 | 60 | 59.41 |

b) Give 2 use cases each in which you could apply a Regression Model and a Classification Model. (10 marks)

### Question Three

a) Define instance-based learning. (2 marks)

b) Discuss the advantages and disadvantages of instance-based learning. (6 marks)

c) Define Inductive Logic Programming. (2 marks)

d) A data scientist is evaluating different binary classification models. A false positive result is 10 times more expensive (from a business perspective) than a false negative result. The models should be evaluated based on the following criteria:

1. Must have a recall rate of at least 60%
2. Must have a false positive rate (FPR) of 20% or less
3. Must minimize business costs

After creating each binary classification model, the data scientist generates the corresponding confusion matrix/results. Assuming we have 10,000 total instances in our dataset, calculate the precision, recall, and F1 score. (10 marks)
