---
id: f93eee00-e23d-44ea-8733-6ba8c17a5eb2
kind: guide
---

# SSG 535: Introduction to Machine Learning

**This page lists every topic in SSG 535's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Elective (Artificial Intelligence and Mechatronics, with SSG 518 as the alternative)

## Topics

1. [[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation]]
2. [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-based learning]]
3. [[machine-learning/06-classical-ml/09-decision-trees-1|Decision trees]]
4. [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian networks]]
5. [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel machines]]
6. [[machine-learning/06-classical-ml/27-clustering-1|Clustering]]
7. [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive logic programming]]
8. [[machine-learning/09-computer-vision/01-cnns|Examples from vision]]
9. [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|Examples from language understanding]]

## Evaluation

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/01-foundations-of-ml/04-types-of-learning-1#Seeing classification against regression|Regression or classification?]]** *(asked in past papers)*: Classification predicts a category, like spam or not spam; regression predicts a number, like a price.
- **[[machine-learning/05-model-evaluation/01-evaluation-metrics-1#Confusion Matrix|The confusion matrix]]** *(asked in past papers)*: The confusion matrix counts true positives, false positives, true negatives and false negatives.
- **[[machine-learning/05-model-evaluation/01-evaluation-metrics-1#1. Accuracy|Accuracy, precision, recall and F1]]** *(asked in past papers)*: These four scores come straight from the confusion matrix, each answering a different question about the mistakes.
- **[[machine-learning/05-model-evaluation/04-evaluation-metrics-4#The ROC curve and AUC values|ROC curve and AUC]]** *(asked in past papers)*: The ROC curve plots the true positive rate against the false positive rate at every threshold, and AUC is the area under it.
- **[[machine-learning/05-model-evaluation/03-evaluation-metrics-3#Logarithmic Loss (Log Loss)|Log loss]]**: Log loss punishes a model for being confident and wrong.
- **[[machine-learning/05-model-evaluation/05-evaluation-metrics-5#1. Mean Absolute Error (MAE)|MAE]]** *(asked in past papers)*: MAE is the average size of the errors, ignoring their sign.
- **[[machine-learning/05-model-evaluation/05-evaluation-metrics-5#3. Root Mean Squared Error (RMSE)|MSE and RMSE]]** *(asked in past papers)*: MSE averages the squared errors and RMSE is its square root, so big errors count much more.
- **[[machine-learning/05-model-evaluation/05-evaluation-metrics-5#4. R² (R-squared)|R²]]** *(asked in past papers)*: R² says what share of the spread in the actual values the model explains: 1 is perfect, 0 is no better than guessing the mean.
- **[[machine-learning/05-model-evaluation/05-evaluation-metrics-5#5. Mean Absolute Percentage Error (MAPE)|MAPE]]** *(asked in past papers)*: MAPE is the average error as a percentage of the actual value.
- **[[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1#Under-fitting vs over-fitting|Overfitting and underfitting]]** *(asked in past papers)*: An overfit model scores far higher on training data than test data; an underfit one scores low on both.
- **[[machine-learning/05-model-evaluation/08-validation-and-tuning-1#K-fold cross-validation step by step|Cross-validation]]**: K-fold cross-validation tests the model K times, each time holding out a different slice of the data.

Past questions, with worked answers:

- [[machine-learning/question-bank#Section B Question Two (b): regression and classification use cases (10 marks)|Section B Question Two (b): two regression and two classification use cases (year unknown)]]
- [[machine-learning/question-bank#Regression metrics: MAPE, R² and RMSE (SSG 535 practice question 1)|Practice question 1: MAPE, R² and RMSE]]
- [[machine-learning/question-bank#Choosing a model by its metrics (SSG 535 practice question 2)|Practice question 2: choosing a model by its metrics]]
- [[machine-learning/question-bank#Question 2: Sales forecast error metrics (SSG 535, 2025/26)|Question 2: sales forecast MSE, RMSE, MAE and R² (2025/26)]]
- [[machine-learning/question-bank#Question 3: Confusion matrix for 100 patients (SSG 535, 2025/26)|Question 3: confusion matrix for 100 patients (2025/26)]]
- [[machine-learning/question-bank#Question 6: Overfitting and a decision tree workflow (SSG 535, 2025/26)|Question 6(a): which model overfits (2025/26)]]

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#Metrics from counts|Metrics from counts]]
- [[machine-learning/question-bank#When accuracy lies|When accuracy lies]]
- [[machine-learning/question-bank#Five folds of 1,000 rows|Five folds of 1,000 rows]]

Quick checks at the end of each lesson: [[machine-learning/01-foundations-of-ml/04-types-of-learning-1#Check your understanding|Types of Learning 1: What ML Is, and Supervised Learning]], [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#Check your understanding|Evaluation Metrics 1: The Confusion Matrix and Four Metrics]], [[machine-learning/05-model-evaluation/04-evaluation-metrics-4#Check your understanding|Evaluation Metrics 4: ROC Curves and AUC]], [[machine-learning/05-model-evaluation/03-evaluation-metrics-3#Check your understanding|Evaluation Metrics 3: Log Loss]], [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#Check your understanding|Evaluation Metrics 5: Regression Metrics]], [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1#Check your understanding|Overfitting and Regularization 1: Over-fitting and Under-fitting]], [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#Check your understanding|Validation and Tuning 1: Cross-Validation]].

## Instance-based learning

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/01-instance-based-learning#What instance-based learning is|What instance-based learning is]]** *(asked in past papers)*: An instance-based learner keeps the training rows and compares each new case with them, instead of building a model first.
- **[[machine-learning/06-classical-ml/01-instance-based-learning#Seeing eager and lazy learning|Eager and lazy learning]]** *(asked in past papers)*: Eager learners do the work while training; lazy learners wait until a question comes.
- **[[machine-learning/06-classical-ml/01-instance-based-learning#Advantages of instance-based learning|Advantages]]** *(asked in past papers)*: It needs no training time and adapts as soon as you add new rows.
- **[[machine-learning/06-classical-ml/01-instance-based-learning#Disadvantages of instance-based learning|Disadvantages]]** *(asked in past papers)*: It stores all the data and is slow at prediction time, because every new case is compared with every row.
- **[[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#How KNN Works (step by step)|K-nearest neighbours]]**: KNN finds the K closest training rows and lets them vote on the answer.
- **[[machine-learning/06-classical-ml/06-distance-measures#The four distance measures|Distance measures]]**: Euclidean, Manhattan, Minkowski and Hamming distance are the ways of saying how close two rows are.

Past questions, with worked answers:

- [[machine-learning/question-bank#Question 4: Instance-based learning and kernel machines (SSG 535, 2025/26)|Question 4: instance-based learning and kernel machines (2025/26)]]
- [[machine-learning/question-bank#Section B Question Three (a)–(c): instance-based learning and ILP (10 marks)|Section B Question Three: define instance-based learning and ILP (year unknown)]]

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#KNN regression and Bayes on one word|KNN regression and Bayes on one word]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/01-instance-based-learning#Check your understanding|Instance-Based Learning]], [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#Check your understanding|K-Nearest Neighbours 1: Predicting from the Closest Points]], [[machine-learning/06-classical-ml/06-distance-measures#Check your understanding|Distance Measures]].

## Decision trees

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/09-decision-trees-1#Parts of a decision tree|What a decision tree is]]**: A decision tree asks one question about a feature at each node and follows the answer down to a leaf that gives the prediction.
- **[[machine-learning/06-classical-ml/09-decision-trees-1#Entropy|Entropy]]** *(asked in past papers)*: Entropy measures how mixed the labels in a group are: 0 when every row has the same label, and 1 bit when two labels are split half and half.
- **[[machine-learning/06-classical-ml/10-decision-trees-2#Information gain|Information gain]]** *(asked in past papers)*: Information gain is how much the entropy drops when you split the rows on one feature, and the tree splits on the feature with the biggest gain.
- **[[machine-learning/06-classical-ml/11-decision-trees-3#Step 1: Choose the root node|Choosing the root node by hand (Play Tennis)]]** *(asked in past papers)*: You work out the gain of every feature on the whole table, and the highest one becomes the root.
- **[[machine-learning/06-classical-ml/12-decision-trees-4#Step 2: Sunny branch|Growing the branches]]** *(asked in past papers)*: Each branch repeats the same calculation on only its own rows, until every leaf holds one label.
- **[[machine-learning/06-classical-ml/13-decision-trees-5#The Gini formula|Gini impurity]]** *(asked in past papers)*: Gini impurity is another way to measure how mixed a group is: 1 minus the sum of each label's share squared.
- **[[machine-learning/06-classical-ml/15-decision-trees-7#Seeing entropy and Gini side by side|Entropy against Gini]]** *(asked in past papers)*: The two measures usually pick the same split, and the lesson shows where they differ.
- **[[machine-learning/06-classical-ml/16-decision-trees-8#Pruning: Preventing Over-fitting in Decision Trees|Pruning and overfitting]]**: Pruning cuts back branches that only memorise the training rows, so the tree does better on new data.
- **[[machine-learning/06-classical-ml/16-decision-trees-8#Advantages and Disadvantages of Decision Trees|Advantages and disadvantages]]** *(asked in past papers)*: Trees are easy to read and need little data preparation, but a small change in the data can give a very different tree.
- **[[machine-learning/06-classical-ml/16-decision-trees-8#Random forests — many trees, averaged|Random forests]]**: A random forest trains many trees on random samples of the rows and lets them vote.

Past questions, with worked answers:

- [[machine-learning/question-bank#Question 1: Decision tree (SSG 535, 2025/26)|Question 1: decision tree on the Buy Laptop table (2025/26)]]
- [[machine-learning/question-bank#Section B Question One: a decision tree with entropy and Gini (20 marks)|Section B Question One: entropy and Gini on the Play table (year unknown)]]
- [[machine-learning/question-bank#Question 6: Overfitting and a decision tree workflow (SSG 535, 2025/26)|Question 6: overfitting and a decision tree workflow (2025/26)]]

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#Information gain of one split|Information gain of one split]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/09-decision-trees-1#Check your understanding|Decision Trees 1: The Tree and Entropy]], [[machine-learning/06-classical-ml/10-decision-trees-2#Check your understanding|Decision Trees 2: Information Gain]], [[machine-learning/06-classical-ml/11-decision-trees-3#Check your understanding|Decision Trees 3: Play Tennis, Choosing the Root Node]], [[machine-learning/06-classical-ml/12-decision-trees-4#Check your understanding|Decision Trees 4: Play Tennis, Growing the Branches]], [[machine-learning/06-classical-ml/13-decision-trees-5#Check your understanding|Decision Trees 5: Gini Impurity and the Weekend Root Node]], [[machine-learning/06-classical-ml/15-decision-trees-7#Check your understanding|Decision Trees 7: Entropy, Information Gain and Gini on the Same Data]], [[machine-learning/06-classical-ml/16-decision-trees-8#Check your understanding|Decision Trees 8: Pruning, Strengths and Ensembles]].

## Bayesian networks

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/21-bayesian-networks-1#Basic Structure of a Bayesian Network|What a Bayesian network is]]**: A Bayesian network is a graph of arrows showing which events cause which, with a probability table at each node.
- **[[machine-learning/06-classical-ml/21-bayesian-networks-1#Conditional Probability Tables (CPTs)|Conditional probability tables]]**: Each node's table gives its probability for every combination of its parents' values.
- **[[machine-learning/06-classical-ml/21-bayesian-networks-1#Bayes Theorem|Bayes' theorem]]**: Bayes' theorem turns the probability of the evidence given a cause into the probability of the cause given the evidence.
- **[[machine-learning/06-classical-ml/22-bayesian-networks-2#Worked example 1: a false alarm, and both call|The burglary alarm example]]**: You multiply the right row from each table to get the probability of one whole situation.

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#Mean, variance and Bayes' theorem|Mean, variance and Bayes' theorem]]
- [[machine-learning/question-bank#KNN regression and Bayes on one word|KNN regression and Bayes on one word]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/21-bayesian-networks-1#Check your understanding|Bayesian Networks 1: Nodes, Arcs and Bayes Theorem]], [[machine-learning/06-classical-ml/22-bayesian-networks-2#Check your understanding|Bayesian Networks 2: Working Out Probabilities]].

## Kernel machines

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/25-kernel-machines-1#What a kernel function computes|What a kernel computes]]**: A kernel gives the similarity of two points as if they had been lifted into more dimensions, without doing the lifting.
- **[[machine-learning/06-classical-ml/25-kernel-machines-1#Kernel Trick|The kernel trick]]** *(asked in past papers)*: The trick lets a straight-line method split data that is curved, by working in the lifted space.
- **[[machine-learning/06-classical-ml/26-kernel-machines-2#Kernel Methods in Support Vector Machine (SVM)|Support vector machines]]** *(asked in past papers)*: An SVM draws the boundary with the widest gap between the classes, and a kernel lets that boundary curve.
- **[[machine-learning/06-classical-ml/26-kernel-machines-2#Choosing between SVM, KNN and naive Bayes|Choosing between SVM, KNN and naive Bayes]]**: Each one suits different data sizes and shapes; the lesson gives the rules of thumb.

Past questions, with worked answers:

- [[machine-learning/question-bank#Question 4: Instance-based learning and kernel machines (SSG 535, 2025/26)|Question 4(b): linear classifier against a kernel SVM (2025/26)]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/25-kernel-machines-1#Check your understanding|Kernel Machines 1: Kernels and the Kernel Trick]], [[machine-learning/06-classical-ml/26-kernel-machines-2#Check your understanding|Kernel Machines 2: Support Vector Machines]].

## Clustering

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/27-clustering-1#What clustering does|What clustering is]]** *(asked in past papers)*: Clustering groups rows that are alike when there are no labels to learn from.
- **[[machine-learning/06-classical-ml/27-clustering-1#K-means step by step|K-means step by step]]**: K-means puts K centres down, gives each point to its nearest centre, moves each centre to its group's average, and repeats.
- **[[machine-learning/06-classical-ml/28-clustering-2#Clustering type 3: connectivity-based (hierarchical)|Hierarchical clustering]]** *(asked in past papers)*: Hierarchical clustering joins the closest groups one at a time, building a tree of clusters.
- **[[machine-learning/06-classical-ml/28-clustering-2#Clustering type 2: density-based (model-based methods)|Other kinds of clustering]]**: Density-based, distribution-based and fuzzy clustering find groups in other ways.
- **[[machine-learning/06-classical-ml/29-clustering-3#The elbow method (choosing k)|The elbow method]]** *(asked in past papers)*: The elbow method picks K where adding more clusters stops making the groups much tighter.
- **[[machine-learning/06-classical-ml/29-clustering-3#The silhouette score (checking quality)|The silhouette score]]** *(asked in past papers)*: The silhouette score checks that each point is closer to its own cluster than to the next one.

Past questions, with worked answers:

- [[machine-learning/question-bank#Question 5: Clustering and ILP (SSG 535, 2025/26)|Question 5(a): segmenting telecom customers (2025/26)]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/27-clustering-1#Check your understanding|Clustering 1: Grouping Data and K-Means]], [[machine-learning/06-classical-ml/28-clustering-2#Check your understanding|Clustering 2: Four More Kinds of Clustering]], [[machine-learning/06-classical-ml/29-clustering-3#Check your understanding|Clustering 3: Choosing k and Checking Cluster Quality]].

## Inductive logic programming

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/31-inductive-logic-programming#What ILP is|What ILP is]]** *(asked in past papers)*: ILP learns rules written in logic from examples and background facts.
- **[[machine-learning/06-classical-ml/31-inductive-logic-programming#Core Components|Core components]]** *(asked in past papers)*: Background knowledge, positive examples and negative examples go in, and a rule that fits them comes out.
- **[[machine-learning/06-classical-ml/31-inductive-logic-programming#Applications of ILP|Applications]]**: ILP is used where the answer must be a readable rule, such as in drug discovery.

Past questions, with worked answers:

- [[machine-learning/question-bank#Question 5: Clustering and ILP (SSG 535, 2025/26)|Question 5(b): learning the sibling rule (2025/26)]]
- [[machine-learning/question-bank#Section B Question Three (a)–(c): instance-based learning and ILP (10 marks)|Section B Question Three (c): define ILP (year unknown)]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/31-inductive-logic-programming#Check your understanding|Inductive Logic Programming (ILP)]].

## Examples from vision

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/09-computer-vision/01-cnns#The convolution operation|The convolution operation]]**: A convolution slides a small filter over the image to pick out edges and shapes.
- **[[machine-learning/09-computer-vision/01-cnns#Pooling — shrinking the representation|Pooling]]**: Pooling shrinks the image by keeping the strongest value in each small patch.

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#The size of a convolutional layer|The size of a convolutional layer]]

Quick checks at the end of each lesson: [[machine-learning/09-computer-vision/01-cnns#Check your understanding|Convolutional Neural Networks (CNNs)]].

## Examples from language understanding

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Text preprocessing|Text preprocessing]]**: Text is cleaned and cut into tokens before a model can use it.
- **[[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Embeddings — representing meaning|Embeddings]]**: An embedding turns a word into a list of numbers, so words with similar meanings sit close together.
- **[[machine-learning/06-classical-ml/18-naive-bayes-2#Bag of words: turning text into numbers|Bag of words]]**: A bag of words counts how often each word appears, ignoring the order.

Practice questions written from the lessons, with worked answers:

- [[machine-learning/question-bank#Cosine similarity and attention weights|Cosine similarity and attention weights]]

Quick checks at the end of each lesson: [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Check your understanding|NLP & Embeddings]], [[machine-learning/06-classical-ml/18-naive-bayes-2#Check your understanding|Naive Bayes 2: Multinomial Naive Bayes and the Bag of Words]].

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[machine-learning/mock-exam-1|Mock Exam 1: the real SSG 535 2025/26 paper]]
- [[machine-learning/question-bank#SSG 535 past paper (year unknown)|The SSG 535 past paper (year unknown): 30 multiple-choice questions and Section B]]
- [[machine-learning/mock-exam-2|Mock Exam 2]]
- [[machine-learning/mock-exam-3|Mock Exam 3]]
- [[machine-learning/mock-exam-4|Mock Exam 4]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
