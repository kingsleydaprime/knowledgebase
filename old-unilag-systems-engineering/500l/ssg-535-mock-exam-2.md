---
id: 6ac29680-53cd-406f-a5f9-0e8e7ce7f589
kind: exam
minutes: 120
choose: 3
---

# SSG 535 Mock Exam 2: The 2024/25 Paper

This is the real 2024/2025 first-semester SSG 535 (Introduction to Machine Learning) exam, set out as a timed paper. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** the paper has two sections. **Section A** is Question 1 here: answer **all 30** multiple-choice questions, 1 mark each. **Section B** is Questions 2, 3 and 4 here: answer **any two**, 20 marks each. The paper is out of 70 marks. Time allowed: **2 hours**: about 30 minutes for Section A and 45 minutes for each Section B question. The app counts your best three questions, so make sure Question 1 is one of your three. Worked answers open after you submit; mark your written answers against them honestly.

## Question 1

**Section A: multiple choice.** Answer all 30. Each carries 1 mark, and only one option is correct.

### (1) What a tree is for
<!-- q: mcq id="914f4069" marks="1" -->

What is the primary function of a decision tree in machine learning?

- [ ] Clustering data
- [x] Predicting categorical and numerical outcomes
- [ ] Reducing dimensionality
- [ ] Performing feature scaling

<details><summary>Solution</summary>

Predicting categorical and numerical outcomes. A decision tree is supervised: a classification tree predicts a class, and a regression tree predicts a number.

**Revise:** [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]].

</details>

### (2) Splitting criteria
<!-- q: mcq id="c11dba3d" marks="1" -->

Which of the following is NOT a splitting criterion in decision trees?

- [ ] Gini Index
- [ ] Information Gain
- [ ] Entropy
- [x] Mean Squared Error

<details><summary>Solution</summary>

Mean Squared Error is the expected answer, because the course's splitting criteria for classification trees are entropy (with information gain) and the Gini Index. Be aware that regression trees do split by reducing squared error, so in a wider sense it is a criterion too; in this exam, pick Mean Squared Error.

**Revise:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]].

</details>

### (3) The leaf node
<!-- q: mcq id="f5825a4b" marks="1" -->

What does the "leaf node" in a decision tree represent?

- [ ] A node that contains a decision rule
- [ ] A node with child nodes
- [x] A node that represents the final prediction/class
- [ ] A node that has a single feature

<details><summary>Solution</summary>

The final prediction or class. Internal nodes hold the tests; a leaf has no children and gives the answer.

**Revise:** [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]].

</details>

### (4) Purity of a node
<!-- q: mcq id="030ff1ee" marks="1" -->

In decision trees, which term describes the purity of a node?

- [ ] Precision
- [x] Gini Index
- [ ] Recall
- [ ] R-squared

<details><summary>Solution</summary>

Gini Index. Gini impurity is 0 for a pure node and largest when the classes are evenly mixed. Precision, recall and $R^2$ measure a model's predictions, not a node.

**Revise:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]].

</details>

### (5) A Bayesian network
<!-- q: mcq id="6244fa14" marks="1" -->

What is a Bayesian Network?

- [ ] A type of supervised learning algorithm
- [x] A probabilistic graphical model that represents variables and their dependencies
- [ ] A deterministic model for rule-based systems
- [ ] A clustering algorithm used for unsupervised learning

<details><summary>Solution</summary>

A probabilistic graphical model: the nodes are variables and the arrows show which variables depend on which.

**Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

</details>

### (6) Its structure
<!-- q: mcq id="53e77762" marks="1" -->

Which of the following best represents the structure of a Bayesian Network?

- [ ] Undirected Graph
- [x] Directed Acyclic Graph (DAG)
- [ ] Fully Connected Graph
- [ ] Bipartite Graph

<details><summary>Solution</summary>

A directed acyclic graph: every edge has a direction (cause to effect), and following the arrows never brings you back to where you started.

**Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

</details>

### (7) What a node stands for
<!-- q: mcq id="99e43199" marks="1" -->

What does each node in a Bayesian Network represent?

- [ ] A single feature value
- [x] A probability distribution over a random variable
- [ ] A deterministic outcome
- [ ] A clustering center

<details><summary>Solution</summary>

A random variable with its probability distribution, given by the node's probability table (conditional on its parents).

**Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

</details>

### (8) The simplifying assumption
<!-- q: mcq id="3eff03c9" marks="1" -->

What assumption is made in Bayesian Networks to simplify computations?

- [ ] All variables are independent
- [x] Conditional independence between some variables
- [ ] All edges form cycles
- [ ] No prior knowledge is required

<details><summary>Solution</summary>

Conditional independence: each variable depends only on its parents, so the joint probability becomes a product of small tables. "All variables are independent" goes too far; that would need no arrows at all.

**Revise:** [[machine-learning/06-classical-ml/22-bayesian-networks-2|Bayesian Networks 2]].

</details>

### (9) An advantage of Bayesian networks
<!-- q: mcq id="2fd3fa4a" marks="1" -->

Which of the following is an advantage of Bayesian Networks?

- [ ] They cannot handle missing data
- [ ] They only work with categorical data
- [x] They explicitly model uncertainty using probability
- [ ] They require all variables to be independent

<details><summary>Solution</summary>

They model uncertainty explicitly with probability. The other three are either disadvantages or false.

**Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

</details>

### (10) Instance-based learning
<!-- q: mcq id="cff4e7d5" marks="1" -->

What is Instance-Based Learning (IBL) in Machine Learning?

- [x] A type of supervised learning that memorizes training data and makes predictions based on it
- [ ] A method that creates a mathematical model from the dataset
- [ ] A technique used only for clustering
- [ ] A method that eliminates training data after learning

<details><summary>Solution</summary>

It stores the training data and predicts from the stored examples most like the new one. Building a model and throwing the data away is model-based learning, the opposite.

**Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

</details>

### (11) An example of it
<!-- q: mcq id="2cb1d606" marks="1" -->

Which of the following is an example of an Instance-Based Learning algorithm?

- [ ] Decision Trees
- [ ] Naïve Bayes
- [x] k-Nearest Neighbors (k-NN)
- [ ] Logistic Regression

<details><summary>Solution</summary>

k-NN. It keeps every training example and looks for the nearest ones at prediction time. The other three build a model.

**Revise:** [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

</details>

### (12) Its main characteristic
<!-- q: mcq id="8c2520dc" marks="1" -->

What is the main characteristic of Instance-Based Learning?

- [ ] It builds a general model before making predictions
- [ ] It does not require labeled data
- [x] It delays computation until a query instance is encountered
- [ ] It is used for dimensionality reduction

<details><summary>Solution</summary>

It delays the work until a query arrives. That is why it is called lazy learning.

**Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

</details>

### (13) Its main disadvantage
<!-- q: mcq id="c01fc1d6" marks="1" -->

What is the primary disadvantage of Instance-Based Learning algorithms?

- [ ] They are computationally expensive during training
- [x] They require a lot of computation at prediction time
- [ ] They do not work with non-numeric data
- [ ] They require feature scaling

<details><summary>Solution</summary>

Prediction is slow: each new query needs a distance to every stored example. Training is almost free, so "expensive during training" is backwards. Scaling matters, but it is a step you take, not the main drawback.

**Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

</details>

### (14) A label in k-NN
<!-- q: mcq id="28bc769d" marks="1" -->

In k-Nearest Neighbors (k-NN), how is the label of a new data point determined?

- [x] By finding the most common label among the k-nearest training examples
- [ ] By computing the average of all data labels
- [ ] By constructing a decision tree
- [ ] By applying gradient descent

<details><summary>Solution</summary>

A majority vote among the k nearest training examples. (For regression, k-NN averages the k nearest values, not all of them.)

**Revise:** [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

</details>

### (15) Distance in k-NN
<!-- q: mcq id="a6a4b1c8" marks="1" -->

Which distance metric is most commonly used in k-Nearest Neighbors (k-NN)?

- [ ] Manhattan Distance
- [x] Euclidean Distance
- [ ] Hamming Distance
- [ ] Cosine Similarity

<details><summary>Solution</summary>

Euclidean distance, the straight-line distance. It is scikit-learn's default too.

**Revise:** [[machine-learning/06-classical-ml/06-distance-measures|Distance Measures]].

</details>

### (16) Why use a kernel
<!-- q: mcq id="7be102ee" marks="1" -->

What is the primary purpose of using a kernel in machine learning?

- [ ] To increase the number of training examples
- [x] To transform data into a higher-dimensional space for better classification
- [ ] To reduce the number of features in the dataset
- [ ] To eliminate the need for labeled data

<details><summary>Solution</summary>

To work as if the data were in a higher-dimensional space, where classes that are tangled in the original space can be separated by a flat boundary.

**Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

</details>

### (17) Kernels and their algorithm
<!-- q: mcq id="3ccf304a" marks="1" -->

Kernel methods are most commonly associated with which machine learning algorithm?

- [ ] Decision Trees
- [ ] k-Nearest Neighbors
- [x] Support Vector Machines (SVM)
- [ ] Naïve Bayes

<details><summary>Solution</summary>

Support vector machines. The kernel trick is what lets an SVM draw curved boundaries.

**Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

</details>

### (18) The kernel trick
<!-- q: mcq id="53bf2ecb" marks="1" -->

What is the "Kernel Trick" in machine learning?

- [x] A technique that allows the transformation of non-linearly separable data into a higher-dimensional space
- [ ] A method to reduce the number of training examples
- [ ] A way to replace missing data in a dataset
- [ ] A technique for speeding up neural network training

<details><summary>Solution</summary>

It gets the effect of moving the data into a higher-dimensional space without ever calculating the new coordinates: the kernel function gives the dot product there directly.

**Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

</details>

### (19) Not a kernel
<!-- q: mcq id="682c7d3c" marks="1" -->

Which of the following is NOT a commonly used kernel function?

- [ ] Polynomial Kernel
- [ ] Radial Basis Function (RBF) Kernel
- [ ] Gaussian Kernel
- [x] Activation Kernel

<details><summary>Solution</summary>

"Activation kernel" is not a kernel; activation functions belong to neural networks. The common kernels are linear, polynomial, RBF (Gaussian) and sigmoid.

**Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

</details>

### (20) Another name for RBF
<!-- q: mcq id="cf194225" marks="1" -->

The Radial Basis Function (RBF) kernel is also known as:

- [ ] Polynomial Kernel
- [ ] Sigmoid Kernel
- [x] Gaussian Kernel
- [ ] Linear Kernel

<details><summary>Solution</summary>

The Gaussian kernel, because its formula has the same bell shape as the Gaussian (normal) curve.

**Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

</details>

### (21) A task for kernels
<!-- q: mcq id="cba043ea" marks="1" -->

Which of the following machine learning tasks is best suited for kernel-based methods?

- [ ] Clustering
- [ ] Dimensionality Reduction
- [x] Non-linear Classification
- [ ] Reinforcement Learning

<details><summary>Solution</summary>

Non-linear classification: classes that no straight line can separate.

**Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

</details>

### (22) Clustering
<!-- q: mcq id="25795ba6" marks="1" -->

What is Clustering in machine learning?

- [ ] A type of supervised learning used for classification
- [x] A technique for grouping similar data points together
- [ ] A method used only for image recognition
- [ ] A type of reinforcement learning

<details><summary>Solution</summary>

Grouping similar data points together, with no labels given: it is unsupervised.

**Revise:** [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]].

</details>

### (23) Not a clustering algorithm
<!-- q: mcq id="4d43fcf6" marks="1" -->

Which of the following is NOT a clustering algorithm?

- [ ] K-Means
- [ ] Hierarchical Clustering
- [x] Support Vector Machine (SVM)
- [ ] DBSCAN

<details><summary>Solution</summary>

The SVM is a supervised classifier. K-Means, hierarchical clustering and DBSCAN all group unlabelled data.

**Revise:** [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]].

</details>

### (24) The K in K-Means
<!-- q: mcq id="08d842f6" marks="1" -->

In K-Means clustering, what does the parameter 'K' represent?

- [ ] The number of iterations
- [x] The number of clusters
- [ ] The number of nearest neighbors
- [ ] The number of features in the dataset

<details><summary>Solution</summary>

The number of clusters. Don't mix it up with the k in k-NN, which is the number of neighbours.

**Revise:** [[machine-learning/06-classical-ml/28-clustering-2|Clustering 2]].

</details>

### (25) The K-Means metric
<!-- q: mcq id="4d31a570" marks="1" -->

What metric does K-Means clustering use to evaluate cluster assignments?

- [ ] Cosine Similarity
- [ ] Manhattan Distance
- [x] Euclidean Distance
- [ ] Jaccard Similarity

<details><summary>Solution</summary>

Euclidean distance: each point joins the centroid it is nearest to, and K-Means makes the total squared distance as small as it can.

**Revise:** [[machine-learning/06-classical-ml/28-clustering-2|Clustering 2]].

</details>

### (26) Inductive logic programming
<!-- q: mcq id="c778d89a" marks="1" -->

What is Inductive Logic Programming (ILP)?

- [x] A type of supervised learning that learns from structured logical representations
- [ ] A method used for clustering large datasets
- [ ] A probabilistic learning algorithm
- [ ] A technique used exclusively in reinforcement learning

<details><summary>Solution</summary>

Learning from examples written as logic: from positive and negative examples plus background knowledge, it induces rules.

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

### (27) What ILP is based on
<!-- q: mcq id="20982c11" marks="1" -->

Inductive Logic Programming (ILP) is mainly based on which of the following?

- [ ] Decision Trees
- [x] First-Order Logic (FOL)
- [ ] Neural Networks
- [ ] k-Nearest Neighbors (k-NN)

<details><summary>Solution</summary>

First-order logic, which can talk about relations between things, like parent(X, Y).

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

### (28) The goal of ILP
<!-- q: mcq id="4092d398" marks="1" -->

Which of the following is the primary goal of ILP?

- [x] To discover new logical rules from given examples and background knowledge
- [ ] To classify unstructured data
- [ ] To optimize gradient descent algorithms
- [ ] To perform dimensionality reduction

<details><summary>Solution</summary>

To find rules (a hypothesis) that, with the background knowledge, cover every positive example and no negative one.

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

### (29) Where ILP is used
<!-- q: mcq id="f4cee45e" marks="1" -->

Which of the following fields commonly use ILP?

- [x] Bioinformatics and Drug Discovery
- [ ] Image Recognition
- [ ] Time-Series Forecasting
- [ ] Unsupervised Anomaly Detection

<details><summary>Solution</summary>

Bioinformatics and drug discovery, where the data is relational (atoms bonded to atoms) and readable rules are valuable.

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

### (30) The language of ILP
<!-- q: mcq id="cf8fd45a" marks="1" -->

Which logic programming language is most commonly used in ILP?

- [ ] Python
- [x] Prolog
- [ ] C++
- [ ] R

<details><summary>Solution</summary>

Prolog. ILP systems such as Progol and Aleph read and write Prolog rules.

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

## Question 2
<!-- q: open id="044057ad" marks="20" -->

**Section B, Question One.** You are given the following dataset. Implement a Decision Tree using manual calculations for **Entropy** and **Gini Impurity**, then construct the resulting tree. (20 marks)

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

<details><summary>Solution</summary>

**The plan.** Entropy and Gini impurity both measure how mixed a group is: 0 means every day in it has the same answer. For each attribute, split the days into groups and find how mixed the groups are on average. The best attribute leaves the least mixing. Then do the same again inside every group that is still mixed.

The short names used below:

- $p$ is the share of a class in a group, such as $\frac{5}{10}$ for Yes.
- $H$ is the entropy of a group, and $G$ is its Gini impurity.
- $n$ is the number of days in a group, and $N$ is the number of days being split.
- $H_{after}$ and $G_{after}$ are the averages after the split, where a bigger group counts for more. $G_{after}$ is also called the Gini Index.
- $\text{Gain}$ is the information gain: how much entropy the split removes.

**Step 1: the whole table (2 marks).** There are 10 days: 5 Yes (days 2, 3, 4, 7, 9) and 5 No (days 1, 5, 6, 8, 10).

$$\begin{aligned}
H &= -\sum p \log_2 p &&\text{put the values in} \\
H &= -\tfrac{5}{10}\log_2\tfrac{5}{10} - \tfrac{5}{10}\log_2\tfrac{5}{10} &&\text{work out each part} \\
H &= 0.5 + 0.5 &&\text{add} \\
H &= 1
\end{aligned}$$

$$\begin{aligned}
G &= 1 - \sum p^2 &&\text{put the values in} \\
G &= 1 - \left[\left(\tfrac{5}{10}\right)^2 + \left(\tfrac{5}{10}\right)^2\right] &&\text{square each one} \\
G &= 1 - (0.25 + 0.25) &&\text{add, then subtract} \\
G &= 0.5
\end{aligned}$$

Half Yes and half No is as mixed as two classes can be, so both are at their highest.

**Step 2: the mixes that keep coming back (3 marks).** Only a few different mixes appear in the groups, so work each one out once. For a group with 1 of one answer and 2 of the other:

$$\begin{aligned}
H &= -\sum p \log_2 p &&\text{put the values in} \\
H &= -\tfrac{1}{3}\log_2\tfrac{1}{3} - \tfrac{2}{3}\log_2\tfrac{2}{3} &&\text{work out each part} \\
H &= 0.52832 + 0.38998 &&\text{add} \\
H &= 0.91830
\end{aligned}$$

$$\begin{aligned}
G &= 1 - \sum p^2 &&\text{put the values in} \\
G &= 1 - \left[\left(\tfrac{1}{3}\right)^2 + \left(\tfrac{2}{3}\right)^2\right] &&\text{square each one} \\
G &= 1 - \left(\tfrac{1}{9} + \tfrac{4}{9}\right) &&\text{add, then subtract} \\
G &= \tfrac{4}{9} = 0.44444
\end{aligned}$$

The other mixes go the same way. It does not matter which answer has the bigger share.

| Mix | Entropy $H$ | Gini $G$ |
| --- | --- | --- |
| all one answer | 0 | 0 |
| 1 and 1, or 2 and 2 | 1 | 0.5 |
| 1 and 2 | 0.91830 | $\frac{4}{9} = 0.44444$ |
| 1 and 3 | 0.81128 | $\frac{3}{8} = 0.375$ |
| 2 and 3 | 0.97095 | $\frac{12}{25} = 0.48$ |
| 3 and 4 | 0.98523 | $\frac{24}{49} = 0.48980$ |

**Step 3: Weather (2 marks).**

| Weather | Days | Yes / No | $H$ | $G$ |
| --- | --- | --- | --- | --- |
| Sunny | 1, 3, 8 | 1 / 2 | 0.91830 | 0.44444 |
| Cloudy | 2, 4, 9 | 3 / 0 | 0 | 0 |
| Rainy | 5, 6, 7, 10 | 1 / 3 | 0.81128 | 0.375 |

$$\begin{aligned}
H_{after} &= \sum \tfrac{n}{N} H &&\text{put the values in} \\
H_{after} &= \tfrac{3}{10}(0.91830) + \tfrac{3}{10}(0) + \tfrac{4}{10}(0.81128) &&\text{multiply each pair} \\
H_{after} &= 0.27549 + 0 + 0.32451 &&\text{add} \\
H_{after} &= 0.6
\end{aligned}$$

$$\begin{aligned}
\text{Gain} &= H - H_{after} &&\text{put the values in} \\
\text{Gain} &= 1 - 0.6 &&\text{subtract} \\
\text{Gain} &= 0.4
\end{aligned}$$

$$\begin{aligned}
G_{after} &= \sum \tfrac{n}{N} G &&\text{put the values in} \\
G_{after} &= \tfrac{3}{10}(\tfrac{4}{9}) + \tfrac{3}{10}(0) + \tfrac{4}{10}(0.375) &&\text{multiply each pair} \\
G_{after} &= 0.13333 + 0 + 0.15 &&\text{add} \\
G_{after} &= 0.28333
\end{aligned}$$

**Step 4: Temperature (2 marks).**

| Temperature | Days | Yes / No | $H$ | $G$ |
| --- | --- | --- | --- | --- |
| Hot | 1, 2, 8, 9 | 2 / 2 | 1 | 0.5 |
| Mild | 3, 4, 5, 7, 10 | 3 / 2 | 0.97095 | 0.48 |
| Cool | 6 | 0 / 1 | 0 | 0 |

$$\begin{aligned}
H_{after} &= \sum \tfrac{n}{N} H &&\text{put the values in} \\
H_{after} &= \tfrac{4}{10}(1) + \tfrac{5}{10}(0.97095) + \tfrac{1}{10}(0) &&\text{multiply each pair} \\
H_{after} &= 0.4 + 0.48548 + 0 &&\text{add} \\
H_{after} &= 0.88548
\end{aligned}$$

$$\begin{aligned}
\text{Gain} &= H - H_{after} &&\text{put the values in} \\
\text{Gain} &= 1 - 0.88548 &&\text{subtract} \\
\text{Gain} &= 0.11452
\end{aligned}$$

$$\begin{aligned}
G_{after} &= \sum \tfrac{n}{N} G &&\text{put the values in} \\
G_{after} &= \tfrac{4}{10}(0.5) + \tfrac{5}{10}(0.48) + \tfrac{1}{10}(0) &&\text{multiply each pair} \\
G_{after} &= 0.2 + 0.24 + 0 &&\text{add} \\
G_{after} &= 0.44
\end{aligned}$$

**Step 5: Humidity (2 marks).**

| Humidity | Days | Yes / No | $H$ | $G$ |
| --- | --- | --- | --- | --- |
| High | 1, 2, 4, 5, 7, 8, 10 | 3 / 4 | 0.98523 | 0.48980 |
| Normal | 3, 6, 9 | 2 / 1 | 0.91830 | 0.44444 |

$$\begin{aligned}
H_{after} &= \sum \tfrac{n}{N} H &&\text{put the values in} \\
H_{after} &= \tfrac{7}{10}(0.98523) + \tfrac{3}{10}(0.91830) &&\text{multiply each pair} \\
H_{after} &= 0.68966 + 0.27549 &&\text{add} \\
H_{after} &= 0.96515
\end{aligned}$$

$$\begin{aligned}
\text{Gain} &= H - H_{after} &&\text{put the values in} \\
\text{Gain} &= 1 - 0.96515 &&\text{subtract} \\
\text{Gain} &= 0.03485
\end{aligned}$$

$$\begin{aligned}
G_{after} &= \sum \tfrac{n}{N} G &&\text{put the values in} \\
G_{after} &= \tfrac{7}{10}(\tfrac{24}{49}) + \tfrac{3}{10}(\tfrac{4}{9}) &&\text{multiply each pair} \\
G_{after} &= 0.34286 + 0.13333 &&\text{add} \\
G_{after} &= 0.47619
\end{aligned}$$

**Step 6: Wind (2 marks).**

| Wind | Days | Yes / No | $H$ | $G$ |
| --- | --- | --- | --- | --- |
| Weak | 1, 2, 7, 9 | 3 / 1 | 0.81128 | 0.375 |
| Strong | 3, 4, 5, 6, 8, 10 | 2 / 4 | 0.91830 | 0.44444 |

$$\begin{aligned}
H_{after} &= \sum \tfrac{n}{N} H &&\text{put the values in} \\
H_{after} &= \tfrac{4}{10}(0.81128) + \tfrac{6}{10}(0.91830) &&\text{multiply each pair} \\
H_{after} &= 0.32451 + 0.55098 &&\text{add} \\
H_{after} &= 0.87549
\end{aligned}$$

$$\begin{aligned}
\text{Gain} &= H - H_{after} &&\text{put the values in} \\
\text{Gain} &= 1 - 0.87549 &&\text{subtract} \\
\text{Gain} &= 0.12451
\end{aligned}$$

$$\begin{aligned}
G_{after} &= \sum \tfrac{n}{N} G &&\text{put the values in} \\
G_{after} &= \tfrac{4}{10}(0.375) + \tfrac{6}{10}(\tfrac{4}{9}) &&\text{multiply each pair} \\
G_{after} &= 0.15 + 0.26667 &&\text{add} \\
G_{after} &= 0.41667
\end{aligned}$$

**Step 7: pick the root (1 mark).** The largest gain wins, and so does the smallest $G_{after}$.

| Attribute | Gain (largest wins) | $G_{after}$ (smallest wins) |
| --- | --- | --- |
| **Weather** | **0.4** | **0.28333** |
| Wind | 0.12451 | 0.41667 |
| Temperature | 0.11452 | 0.44 |
| Humidity | 0.03485 | 0.47619 |

![Two bar charts of the four attributes. Information gain: Weather 0.400, Wind 0.125, Temperature 0.115, Humidity 0.035, so Weather is the tallest. Gini after the split: Weather 0.283, Wind 0.417, Temperature 0.440, Humidity 0.476, so Weather is the shortest](../../machine-learning/images/ssg535-root-scores.svg)

Both measures choose **Weather** as the root. Cloudy (days 2, 4, 9) is all Yes, so it becomes a **Yes** leaf. Sunny and Rainy are still mixed.

**Step 8: the Sunny branch, days 1, 3 and 8 (2 marks).** This group has 1 Yes and 2 No, so now $H = 0.91830$ and $N = 3$.

- **Humidity:** High (days 1, 8) is No, No, and Normal (day 3) is Yes. Both groups are pure, so $H_{after} = 0$, the gain is the full 0.91830 and $G_{after} = 0$.
- **Temperature:** Hot (days 1, 8) is No, No, and Mild (day 3) is Yes. These are the same groups, so the same scores.
- **Wind:** Strong (days 3, 8) is Yes, No, and Weak (day 1) is No. Strong is still mixed:

$$\begin{aligned}
H_{after} &= \sum \tfrac{n}{N} H &&\text{put the values in} \\
H_{after} &= \tfrac{2}{3}(1) + \tfrac{1}{3}(0) &&\text{multiply each pair, then add} \\
H_{after} &= 0.66667
\end{aligned}$$

$$\begin{aligned}
\text{Gain} &= H - H_{after} &&\text{put the values in} \\
\text{Gain} &= 0.91830 - 0.66667 &&\text{subtract} \\
\text{Gain} &= 0.25163
\end{aligned}$$

$$\begin{aligned}
G_{after} &= \sum \tfrac{n}{N} G &&\text{put the values in} \\
G_{after} &= \tfrac{2}{3}(0.5) + \tfrac{1}{3}(0) &&\text{multiply each pair, then add} \\
G_{after} &= 0.33333
\end{aligned}$$

Humidity and Temperature tie. Choose **Humidity**, because it has only two values, so every sunny day has a branch to follow. (No sunny day here is Cool, so a Temperature split would leave Cool with no answer.) High gives **No** and Normal gives **Yes**.

**Step 9: the Rainy branch, days 5, 6, 7 and 10 (2 marks).** This group has 1 Yes and 3 No, so now $H = 0.81128$ and $N = 4$.

- **Wind:** Strong (days 5, 6, 10) is No, No, No, and Weak (day 7) is Yes. Both groups are pure, so $H_{after} = 0$, the gain is the full 0.81128 and $G_{after} = 0$.
- **Temperature:** Mild (days 5, 7, 10) is 1 Yes and 2 No, and Cool (day 6) is No.
- **Humidity:** High (days 5, 7, 10) and Normal (day 6) are the same groups as Temperature, so they get the same scores:

$$\begin{aligned}
H_{after} &= \sum \tfrac{n}{N} H &&\text{put the values in} \\
H_{after} &= \tfrac{3}{4}(0.91830) + \tfrac{1}{4}(0) &&\text{multiply each pair, then add} \\
H_{after} &= 0.68872
\end{aligned}$$

$$\begin{aligned}
\text{Gain} &= H - H_{after} &&\text{put the values in} \\
\text{Gain} &= 0.81128 - 0.68872 &&\text{subtract} \\
\text{Gain} &= 0.12256
\end{aligned}$$

$$\begin{aligned}
G_{after} &= \sum \tfrac{n}{N} G &&\text{put the values in} \\
G_{after} &= \tfrac{3}{4}\left(\tfrac{4}{9}\right) + \tfrac{1}{4}(0) &&\text{multiply each pair, then add} \\
G_{after} &= 0.33333
\end{aligned}$$

**Wind** wins on both measures. Strong gives **No** and Weak gives **Yes**.

**Step 10: the finished tree (2 marks).** Every leaf is pure, so the tree gets all 10 days right.

![The Play decision tree: Weather at the root; Cloudy gives Yes; Sunny goes to Humidity (High gives No, Normal gives Yes); Rainy goes to Wind (Strong gives No, Weak gives Yes)](../../machine-learning/images/paper-ml-play-tree.svg)

**What to check in your drawing:**

1. **Weather** is the root, with three branches: Sunny, Cloudy and Rainy.
2. **Cloudy** goes straight to a **Yes** leaf.
3. **Sunny** tests **Humidity**: High → No, Normal → Yes. (Temperature, with Hot → No and Mild → Yes, also earns the marks if you say it is a tie.)
4. **Rainy** tests **Wind**: Strong → No, Weak → Yes.
5. Every branch is labelled with its value, and every leaf says Yes or No.

**Revise:** [[machine-learning/06-classical-ml/12-decision-trees-4|Decision Trees 4]] (building the tree with entropy), [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]] and [[machine-learning/06-classical-ml/14-decision-trees-6|Decision Trees 6]] (Gini).

</details>

## Question 3

### (a) Three regression metrics
<!-- q: open id="6bcaee27" marks="10" -->

**Section B, Question Two (a).** Given the table below, calculate the Mean Absolute Percentage Error (MAPE), the R-squared ($R^2$) score and the RMSE. (10 marks)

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

<details><summary>Solution</summary>

Call the actual value $A$, the predicted value $P$, the mean of the actual values $\bar{A}$ and the number of rows $N = 10$.

**Step 1: the mean of the actual values (1 mark).**

$$\begin{aligned}
\bar{A} &= \frac{\sum A}{N} &&\text{put the values in} \\
\bar{A} &= \frac{737}{10} &&\text{divide} \\
\bar{A} &= 73.7
\end{aligned}$$

**Step 2: one row of working for each index (3 marks: 1 for each of the last three columns).**

| Index | $A$ | $P$ | $A - P$ | $\lvert A - P \rvert / A$ | $(A - P)^2$ | $(A - \bar{A})^2$ |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 88 | 77.95 | 10.05 | 0.11420 | 101.0025 | 204.49 |
| 1 | 78 | 75.54 | 2.46 | 0.03154 | 6.0516 | 18.49 |
| 2 | 64 | 65.96 | −1.96 | 0.03063 | 3.8416 | 94.09 |
| 3 | 92 | 87.35 | 4.65 | 0.05054 | 21.6225 | 334.89 |
| 4 | 57 | 57.40 | −0.40 | 0.00702 | 0.1600 | 278.89 |
| 5 | 70 | 69.20 | 0.80 | 0.01143 | 0.6400 | 13.69 |
| 6 | 88 | 88.11 | −0.11 | 0.00125 | 0.0121 | 204.49 |
| 7 | 68 | 65.86 | 2.14 | 0.03147 | 4.5796 | 32.49 |
| 8 | 72 | 69.34 | 2.66 | 0.03694 | 7.0756 | 2.89 |
| 9 | 60 | 59.41 | 0.59 | 0.00983 | 0.3481 | 187.69 |
| **Total** | **737** | | | **0.32485** | **145.3336** | **1372.10** |

**Step 3: MAPE (2 marks).** The average miss, as a percentage of the actual value.

$$\begin{aligned}
\text{MAPE} &= \frac{1}{N}\sum \left\lvert \frac{A - P}{A} \right\rvert \times 100 &&\text{put the values in} \\
\text{MAPE} &= \frac{0.32485}{10} \times 100 &&\text{divide, then multiply by 100} \\
\text{MAPE} &\approx 3.25\%
\end{aligned}$$

**Step 4: $R^2$ (2 marks).** The share of the ups and downs in the actual values that the model explains.

$$\begin{aligned}
R^2 &= 1 - \frac{\sum (A - P)^2}{\sum (A - \bar{A})^2} &&\text{put the values in} \\
R^2 &= 1 - \frac{145.3336}{1372.10} &&\text{divide} \\
R^2 &= 1 - 0.1059 &&\text{subtract} \\
R^2 &= 0.8941
\end{aligned}$$

**Step 5: RMSE (2 marks).** The typical miss, in the same units as the data.

$$\begin{aligned}
\text{RMSE} &= \sqrt{\frac{\sum (A - P)^2}{N}} &&\text{put the values in} \\
\text{RMSE} &= \sqrt{\frac{145.3336}{10}} &&\text{divide} \\
\text{RMSE} &= \sqrt{14.53336} &&\text{take the square root} \\
\text{RMSE} &\approx 3.81
\end{aligned}$$

![Actual values as dots and predicted values as squares for indexes 0 to 9, joined by red lines that show each miss. The longest line is at index 0, where the actual value is 88 and the prediction is 77.95; most of the others are very short](../../machine-learning/images/ssg535-error-lines.svg)

**What the numbers say.** The predictions miss by about 3.25% on average, and the model explains about 89% of the variation. The one big miss is index 0, which is out by 10.05. It gives 101.0025 of the 145.3336 in the squared-error total, so it alone pulls the RMSE up and the $R^2$ down.

**Revise:** [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]].

</details>

### (b) Regression or classification
<!-- q: open id="422c48f6" marks="10" -->

**Section B, Question Two (b).** Give 2 use cases each in which you could apply a Regression Model and a Classification Model. (10 marks)

<details><summary>Solution</summary>

The test is what comes out of the model.

**A regression model predicts a number on a continuous scale (1 mark).** Two use cases:

1. **House prices (2 marks).** In: the size, number of bedrooms, location and age of a house. Out: its price in naira, for example ₦85 million.
2. **Daily sales at a food stall (2 marks).** In: the day of the week, the weather and whether it is payday week. Out: the number of plates that will sell tomorrow, for example 74. The seller uses it to decide how much to cook.

**A classification model predicts a class from a fixed list (1 mark).** Two use cases:

1. **Spam filtering (2 marks).** In: the words, sender and links of an email. Out: spam or not spam.
2. **Disease diagnosis (2 marks).** In: a patient's symptoms and test results. Out: has the disease or does not have it.

For each use case, one mark is for a sensible case and one is for saying what goes in and what comes out.

![Left, regression: a line through dots of house size against price, giving the price of a new house as a number. Right, classification: a boundary line between two groups of emails, spam and not spam, putting a new email in one of the two groups](../../machine-learning/images/ssg535-number-or-class.svg)

Other good answers are an exam score, rainfall or electricity demand (regression), and card fraud, customers who will leave or handwritten digits (classification).

**Revise:** [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]].

</details>

## Question 4

### (a) Define instance-based learning
<!-- q: open id="8410a385" marks="2" -->

**Section B, Question Three (a).** Define instance-based learning. (2 marks)

<details><summary>Solution</summary>

**Instance-based learning is a type of machine learning that stores the training examples and uses them directly to make predictions on new data, without building a model first (1 mark).** An instance is one stored example.

When a new example arrives, it finds the stored examples most like it, for example by Euclidean distance, and predicts from them: a vote for a class, or an average for a number (1 mark). It is also called lazy or memory-based learning, because all the work waits until a question comes. k-nearest neighbours is the best-known example.

**Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

</details>

### (b) Its advantages and disadvantages
<!-- q: open id="03d6884a" marks="6" -->

**Section B, Question Three (b).** Discuss the advantages and disadvantages of instance-based learning. (6 marks)

<details><summary>Solution</summary>

Instance-based learning keeps every training example and does its work when a new one arrives. Its good and bad sides both come from that.

**Advantages:**

1. **Almost no training (1 mark).** It only stores the data, so it is simple to understand and set up.
2. **It learns new data straight away (1 mark).** Add the new examples to the store, and there is nothing to retrain.
3. **It handles irregular patterns (1 mark).** It assumes no shape for the data, so it can follow a boundary that one straight line could not.

**Disadvantages:**

1. **It needs a lot of memory (1 mark).** Every training example must be kept.
2. **Predictions are slow on a large dataset (1 mark).** Each new example is compared with every stored one. With 1,000,000 stored customers, one prediction needs 1,000,000 distances.
3. **It is easily misled (1 mark).** Noisy examples and useless features change which neighbours are nearest. So does scale: income in thousands drowns age in years unless the features are scaled first.

![Two ways to learn. An eager learner, such as a line fitted to the data, does its work at training time: it squeezes the examples into a model, keeps the model and can throw the data away. An instance-based (lazy) learner does nothing at training time but store the examples; when a question arrives it finds the stored examples most like it and answers from them](../../machine-learning/images/sweep-instance-eager-lazy.svg)

**Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]].

</details>

### (c) Define inductive logic programming
<!-- q: open id="11eb07a0" marks="2" -->

**Section B, Question Three (c).** Define Inductive Logic Programming. (2 marks)

<details><summary>Solution</summary>

**Inductive Logic Programming (ILP) is a branch of machine learning that uses logic programming, based on first-order logic, to learn general rules from examples (1 mark).**

It is given background knowledge, positive examples and negative examples. It looks for a set of rules (the hypothesis) that, together with the background knowledge, covers every positive example and no negative one (1 mark). The rules are usually written in Prolog, and people can read them.

![The four parts of an ILP problem on a small family. Background knowledge B: parent facts, Ada is parent of Bola and Ngozi, Bola of Chidi, Ngozi of Emeka. Positive examples: Ada is grandparent of Chidi and of Emeka. Negative examples: Bola is not grandparent of Emeka, Chidi is not grandparent of Ada. The learned hypothesis H, grandparent(X, Y) if parent(X, Z) and parent(Z, Y), covers both positives and neither negative](../../machine-learning/images/sweep-ilp-family.svg)

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

### (d) Choosing a model by its metrics
<!-- q: open id="5bd01119" marks="10" -->

**Section B, Question Three (d).** A data scientist is evaluating different binary classification models. A false positive result is 10 times more expensive (from a business perspective) than a false negative result. The models should be evaluated based on the following criteria:

1. Must have a recall rate of at least 60%
2. Must have a false positive rate (FPR) of 20% or less
3. Must minimize business costs

After creating each binary classification model, the data scientist generates the corresponding confusion matrix. Assuming we have **10,000 total instances** in our dataset, calculate the precision, recall and F1 score. (10 marks)

*The real paper prints no confusion matrix: its sentence stops at "generates the corresponding". The numbers below are ours, so that the question can be worked. Use them to find the model that meets the criteria, then give its precision, recall and F1 score.*

| Model | True positives (TP) | False negatives (FN) | False positives (FP) | True negatives (TN) |
| --- | --- | --- | --- | --- |
| A | 2,750 | 2,250 | 100 | 4,900 |
| B | 4,500 | 500 | 900 | 4,100 |
| C | 3,600 | 1,400 | 400 | 4,600 |

<details><summary>Solution</summary>

In each model, 5,000 instances are really positive (TP + FN) and 5,000 are really negative (FP + TN), which makes 10,000.

**Step 1: recall, which must be at least 60% (3 marks).** Recall is the share of the real positives that the model finds.

Model A:

$$\begin{aligned}
\text{Recall} &= \frac{TP}{TP + FN} &&\text{put the values in} \\
\text{Recall} &= \frac{2750}{2750 + 2250} &&\text{add the bottom} \\
\text{Recall} &= \frac{2750}{5000} &&\text{divide} \\
\text{Recall} &= 0.55
\end{aligned}$$

55% is below 60%, so **model A is out**. Model B:

$$\begin{aligned}
\text{Recall} &= \frac{TP}{TP + FN} &&\text{put the values in} \\
\text{Recall} &= \frac{4500}{4500 + 500} &&\text{add the bottom} \\
\text{Recall} &= \frac{4500}{5000} &&\text{divide} \\
\text{Recall} &= 0.90
\end{aligned}$$

Model C:

$$\begin{aligned}
\text{Recall} &= \frac{TP}{TP + FN} &&\text{put the values in} \\
\text{Recall} &= \frac{3600}{3600 + 1400} &&\text{add the bottom} \\
\text{Recall} &= \frac{3600}{5000} &&\text{divide} \\
\text{Recall} &= 0.72
\end{aligned}$$

Models B and C both pass.

**Step 2: false positive rate, which must be 20% or less (2 marks).** It is the share of the real negatives that the model wrongly calls positive. Model B:

$$\begin{aligned}
\text{FPR} &= \frac{FP}{FP + TN} &&\text{put the values in} \\
\text{FPR} &= \frac{900}{900 + 4100} &&\text{add the bottom} \\
\text{FPR} &= \frac{900}{5000} &&\text{divide} \\
\text{FPR} &= 0.18
\end{aligned}$$

Model C:

$$\begin{aligned}
\text{FPR} &= \frac{FP}{FP + TN} &&\text{put the values in} \\
\text{FPR} &= \frac{400}{400 + 4600} &&\text{add the bottom} \\
\text{FPR} &= \frac{400}{5000} &&\text{divide} \\
\text{FPR} &= 0.08
\end{aligned}$$

Both are under 0.20, so both pass.

**Step 3: business cost, which must be as low as possible (2 marks).** Let one false negative cost 1 unit. Then one false positive costs 10 units. Model B:

$$\begin{aligned}
\text{Cost} &= 10 \times FP + 1 \times FN &&\text{put the values in} \\
\text{Cost} &= 10 \times 900 + 1 \times 500 &&\text{multiply} \\
\text{Cost} &= 9000 + 500 &&\text{add} \\
\text{Cost} &= 9500
\end{aligned}$$

Model C:

$$\begin{aligned}
\text{Cost} &= 10 \times FP + 1 \times FN &&\text{put the values in} \\
\text{Cost} &= 10 \times 400 + 1 \times 1400 &&\text{multiply} \\
\text{Cost} &= 4000 + 1400 &&\text{add} \\
\text{Cost} &= 5400
\end{aligned}$$

Model C costs less, so **model C is the one to choose**. Model A would cost even less (3,250), but it already failed on recall.

![Stacked bars of business cost. Model A: 1,000 from false positives and 2,250 from false negatives, 3,250 in all, but it fails because its recall is 55 percent. Model B: 9,000 and 500, 9,500 in all. Model C: 4,000 and 1,400, 5,400 in all, the cheapest of the two models that pass](../../machine-learning/images/ssg535-model-costs.svg)

**Step 4: the scores of model C (3 marks: 1 for precision, 2 for F1).** Its recall is 0.72, from Step 1. Precision is the share of its positive answers that are right:

$$\begin{aligned}
\text{Precision} &= \frac{TP}{TP + FP} &&\text{put the values in} \\
\text{Precision} &= \frac{3600}{3600 + 400} &&\text{add the bottom} \\
\text{Precision} &= \frac{3600}{4000} &&\text{divide} \\
\text{Precision} &= 0.90
\end{aligned}$$

The F1 score balances the two. Write $P$ for precision and $R$ for recall:

$$\begin{aligned}
F_1 &= 2 \times \frac{P \times R}{P + R} &&\text{put the values in} \\
F_1 &= 2 \times \frac{0.90 \times 0.72}{0.90 + 0.72} &&\text{multiply the top and add the bottom} \\
F_1 &= 2 \times \frac{0.648}{1.62} &&\text{divide} \\
F_1 &= 2 \times 0.4 &&\text{multiply} \\
F_1 &= 0.80
\end{aligned}$$

**Answer:** model C, with precision 90%, recall 72% and an F1 score of 0.80.

**F1 does not know about money.** Model B has a higher F1 score (about 0.87), but it costs 4,100 units more, because F1 treats both kinds of mistake as equally bad and this business does not. That is why the question gives the cost rule.

**If the exam gives no numbers,** as the real paper did, write down an assumption and work from it. With 5,000 positives and 5,000 negatives, a model that only just meets the limits has TP = 3,000, FN = 2,000, FP = 1,000 and TN = 4,000. That gives precision 0.75, recall 0.60 and an F1 score of about 0.667.

**Revise:** [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation Metrics 1]] and [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|Evaluation Metrics 4]].

</details>

## About this mock exam

These are the questions, wording and marks of the 2024/2025 SSG 535 paper. The paper prints no marks for Section A, so each question there is taken as 1 mark. Its Section B Questions One, Two and Three are Questions 2, 3 and 4 here. Question 4 (d) has no confusion matrix on the real paper, so the three models' numbers are ours. The questions are also in [[machine-learning/question-bank#SSG 535 past paper, 2024/25|the question bank]]. `scripts/diagrams/ssg535_mocks.py` works out every number again, checks Section A against the bank and draws the new pictures.
