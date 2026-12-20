---
id: f93eee00-e23d-44ea-8733-6ba8c17a5eb2
kind: guide
---

# SSG 535: Introduction to Machine Learning

**This page is the contents of SSG 535: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Elective (Artificial Intelligence and Mechatronics, with SSG 518 as the alternative)

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[machine-learning/05-model-evaluation/01-evaluation-metrics-1|Evaluation]]**
   - [[machine-learning/01-foundations-of-ml/04-types-of-learning-1#Seeing classification against regression|Regression or classification?]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#Confusion Matrix|The confusion matrix]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#The four cells of the matrix|The four cells of the matrix]]
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#1. Accuracy|Accuracy, precision, recall and F1]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#2. Precision|2. Precision]]
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#3. Recall|3. Recall]]
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#4. F1-Score|4. F1-Score]]
   - [[machine-learning/05-model-evaluation/01-evaluation-metrics-1#Worked example 1: all four metrics from one matrix|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/05-model-evaluation/04-evaluation-metrics-4#The ROC curve and AUC values|ROC curve and AUC]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/04-evaluation-metrics-4#Worked example 2: an ROC curve and its AUC, by hand|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/05-model-evaluation/04-evaluation-metrics-4#Why AUC and log loss don't depend on one threshold|Why AUC and log loss don't depend on one threshold]]
   - [[machine-learning/05-model-evaluation/03-evaluation-metrics-3#Logarithmic Loss (Log Loss)|Log loss]]
   - [[machine-learning/05-model-evaluation/03-evaluation-metrics-3#Worked example 1: log loss for three predictions|Worked examples]] (3): start at the first and work through all 3
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#1. Mean Absolute Error (MAE)|MAE]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#2. Mean Squared Error (MSE)|2. Mean Squared Error (MSE)]]
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#3. Root Mean Squared Error (RMSE)|MSE and RMSE]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#4. R² (R-squared)|R²]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#5. Mean Absolute Percentage Error (MAPE)|MAPE]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#Worked example 1: all five on one table|Worked examples]] (4): start at the first and work through all 4
   - [[machine-learning/05-model-evaluation/05-evaluation-metrics-5#Regression metrics in scikit-learn|Regression metrics in scikit-learn]]
   - [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1#Under-fitting vs over-fitting|Overfitting and underfitting]] *(asked in past papers)*
   - [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1#Recognizing it|Recognizing it]]
   - [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1#The opposite failure — underfitting|The opposite failure — underfitting]]
   - [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1#Worked example 1: diagnosing three models|Worked examples]] (3): start at the first and work through all 3
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#K-fold cross-validation step by step|Cross-validation]]
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#Benefits of Cross-Validation|Benefits of Cross-Validation]]
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#More benefits of cross-validation|More benefits of cross-validation]]
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#Disadvantage of Cross-Validation|Disadvantage of Cross-Validation]]
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#Worked example 1: fold sizes when the rows don't divide evenly|Worked example 1: fold sizes when the rows don't divide evenly]]
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#Techniques of Cross-Validation|Techniques of Cross-Validation]]
   - [[machine-learning/05-model-evaluation/08-validation-and-tuning-1#Worked example 2: why stratified folds matter|Worked example 2: why stratified folds matter]]
2. **[[machine-learning/06-classical-ml/01-instance-based-learning|Instance-based learning]]**
   - [[machine-learning/06-classical-ml/01-instance-based-learning#What instance-based learning is|What instance-based learning is]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/01-instance-based-learning#Instance-Based Learning|Instance-Based Learning]]
   - [[machine-learning/06-classical-ml/01-instance-based-learning#Key characteristics of instance-based learning|Key characteristics of instance-based learning]]
   - [[machine-learning/06-classical-ml/01-instance-based-learning#How instance-based learning works|How instance-based learning works]]
   - [[machine-learning/06-classical-ml/01-instance-based-learning#Seeing eager and lazy learning|Eager and lazy learning]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/01-instance-based-learning#Advantages of instance-based learning|Advantages]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/01-instance-based-learning#Disadvantages of instance-based learning|Disadvantages]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#How KNN Works (step by step)|K-nearest neighbours]]
   - [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#K-Neighbors Classification|K-Neighbors Classification]]
   - [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#Measuring "closest"|Measuring "closest"]]
   - [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#Worked example 1: K = 1|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#A shortcut: squared distances|A shortcut: squared distances]]
   - [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1#Worked example 3: three features|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/06-distance-measures#The four distance measures|Distance measures]]
   - [[machine-learning/06-classical-ml/06-distance-measures#Two more distance measures|Two more distance measures]]
   - [[machine-learning/06-classical-ml/06-distance-measures#Worked example 1: two features|Worked examples]] (6): start at the first and work through all 6
3. **[[machine-learning/06-classical-ml/09-decision-trees-1|Decision trees]]**
   - [[machine-learning/06-classical-ml/09-decision-trees-1#Parts of a decision tree|What a decision tree is]]
   - [[machine-learning/06-classical-ml/09-decision-trees-1#Types of Decision Trees|Types of Decision Trees]]
   - [[machine-learning/06-classical-ml/09-decision-trees-1#How to Choose the Best Attribute at Each Node|How to Choose the Best Attribute at Each Node]]
   - [[machine-learning/06-classical-ml/09-decision-trees-1#Entropy|Entropy]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/09-decision-trees-1#What entropy values mean|What entropy values mean]]
   - [[machine-learning/06-classical-ml/09-decision-trees-1#Worked example 1: a pure set|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/09-decision-trees-1#Logs in base 2 on a calculator|Logs in base 2 on a calculator]]
   - [[machine-learning/06-classical-ml/09-decision-trees-1#Worked example 3: an uneven set|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/10-decision-trees-2#Information gain|Information gain]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/10-decision-trees-2#The information gain formula|The information gain formula]]
   - [[machine-learning/06-classical-ml/10-decision-trees-2#Worked example 1: the gain of Windy|Worked examples]] (17): start at the first and work through all 17
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Step 1: Choose the root node|Choosing the root node by hand (Play Tennis)]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: Outlook|Root node: Outlook]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: Outlook's information gain|Root node: Outlook's information gain]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: Temperature|Root node: Temperature]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: Temperature's information gain|Root node: Temperature's information gain]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: Humidity|Root node: Humidity]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: Wind|Root node: Wind]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#Root node: picking the winner|Root node: picking the winner]]
   - [[machine-learning/06-classical-ml/11-decision-trees-3#The three branches of Outlook|The three branches of Outlook]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Step 2: Sunny branch|Growing the branches]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Sunny branch: Temp|Sunny branch: Temp]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Sunny branch: Humidity|Sunny branch: Humidity]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Sunny branch: Wind|Sunny branch: Wind]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Sunny branch: the winner|Sunny branch: the winner]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Step 3: Rain branch|Step 3: Rain branch]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Rain branch: Temperature|Rain branch: Temperature]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Rain branch: Humidity|Rain branch: Humidity]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Rain branch: Wind|Rain branch: Wind]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#Rain branch: the winner|Rain branch: the winner]]
   - [[machine-learning/06-classical-ml/12-decision-trees-4#The final decision tree|The final decision tree]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#The Gini formula|Gini impurity]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Gini worked example 1: a pure node and an even node|Worked examples]] (4): start at the first and work through all 4
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Step 1: Gini Index of the whole dataset|Step 1: Gini Index of the whole dataset]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Step 2: Choose the root node|Step 2: Choose the root node]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Root node: Weather|Root node: Weather]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Root node: Weather's weighted average|Root node: Weather's weighted average]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Root node: Parent|Root node: Parent]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Root node: Money|Root node: Money]]
   - [[machine-learning/06-classical-ml/13-decision-trees-5#Root node: picking the winner|Root node: picking the winner]]
   - [[machine-learning/06-classical-ml/15-decision-trees-7#Seeing entropy and Gini side by side|Entropy against Gini]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/15-decision-trees-7#Worked example 2: a three-way split|Worked examples]] (4): start at the first and work through all 4
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Pruning: Preventing Over-fitting in Decision Trees|Pruning and overfitting]]
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Advantages and Disadvantages of Decision Trees|Advantages and disadvantages]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Applications|Applications]]
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Decision trees in scikit-learn|Decision trees in scikit-learn]]
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Random forests — many trees, averaged|Random forests]]
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Worked example 1: a forest votes|Worked examples]] (3): start at the first and work through all 3
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Gradient boosting — the tabular-data champion|Gradient boosting — the tabular-data champion]]
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Worked example 4: two rounds of boosting|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Bagging vs boosting — the distinction|Bagging vs boosting — the distinction]]
   - [[machine-learning/06-classical-ml/16-decision-trees-8#Why this family matters so much|Why this family matters so much]]
4. **[[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian networks]]**
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Basic Structure of a Bayesian Network|What a Bayesian network is]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#A Simple Example (Directed Acyclic Graph with 4 nodes)|A Simple Example (Directed Acyclic Graph with 4 nodes)]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Conditional Probability Tables (CPTs)|Conditional probability tables]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#How many rows a table needs|How many rows a table needs]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#When a parent has more than two values|When a parent has more than two values]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#The Cloudy and Sprinkler tables|The Cloudy and Sprinkler tables]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#The Rain table|The Rain table]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#The WetGrass table|The WetGrass table]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Bayes Theorem|Bayes' theorem]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Where Bayes theorem comes from|Where Bayes theorem comes from]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Worked example 1: two nodes on one arrow|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Why we multiply each node given its parents, step 1|Why we multiply each node given its parents, step 1]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Why we multiply each node given its parents, step 2|Why we multiply each node given its parents, step 2]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Why we multiply each node given its parents, step 3|Why we multiply each node given its parents, step 3]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Above, beside and below|Above, beside and below]]
   - [[machine-learning/06-classical-ml/21-bayesian-networks-1#Worked example 2: a whole chain of four nodes|Worked examples]] (6): start at the first and work through all 6
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Worked example 1: a false alarm, and both call|Worked examples]] (2): start at the first and work through all 2
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Does the order matter?|Does the order matter?]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Worked example 2: will John call?|Worked examples]] (6): start at the first and work through all 6
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Conditional Independence|Conditional Independence]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Joint Probability Distribution|Joint Probability Distribution]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#The sprinkler network's joint distribution|The sprinkler network's joint distribution]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Inference in Bayesian Networks|Inference in Bayesian Networks]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Summing Out Variables (Marginalization)|Summing Out Variables (Marginalization)]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Worked example 4: P(WetGrass) by summing out|Worked examples]] (3): start at the first and work through all 3
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Learning Bayesian Networks|Learning Bayesian Networks]]
   - [[machine-learning/06-classical-ml/22-bayesian-networks-2#Applications of Bayesian Networks (Forecasting)|Applications of Bayesian Networks (Forecasting)]]
5. **[[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel machines]]**
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#What a kernel function computes|What a kernel computes]]
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#Kernel Trick|The kernel trick]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/25-kernel-machines-1#Worked example 1: lifting points so a line can split them|Worked examples]] (3): start at the first and work through all 3
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Kernel Methods in Support Vector Machine (SVM)|Support vector machines]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#A kernelized SVM in action|A kernelized SVM in action]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Kernel Ridge Regression: A Regularized Approach|Kernel Ridge Regression: A Regularized Approach]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Applications of Kernel Methods|Applications of Kernel Methods]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Support vector machines in scikit-learn|Support vector machines in scikit-learn]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Worked example 1: the SVM's rule in numbers|Worked example 1: the SVM's rule in numbers]]
   - [[machine-learning/06-classical-ml/26-kernel-machines-2#Choosing between SVM, KNN and naive Bayes|Choosing between SVM, KNN and naive Bayes]]
6. **[[machine-learning/06-classical-ml/27-clustering-1|Clustering]]**
   - [[machine-learning/06-classical-ml/27-clustering-1#What clustering does|What clustering is]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/27-clustering-1#Types of Clustering Methods|Types of Clustering Methods]]
   - [[machine-learning/06-classical-ml/27-clustering-1#Clustering type 1: centroid-based (partitioning methods)|Clustering type 1: centroid-based (partitioning methods)]]
   - [[machine-learning/06-classical-ml/27-clustering-1#Centroid-based algorithms: K-means and K-medoid|Centroid-based algorithms: K-means and K-medoid]]
   - [[machine-learning/06-classical-ml/27-clustering-1#K-means step by step|K-means step by step]]
   - [[machine-learning/06-classical-ml/27-clustering-1#Worked example 1: the first round|Worked examples]] (5): start at the first and work through all 5
   - [[machine-learning/06-classical-ml/28-clustering-2#Clustering type 2: density-based (model-based methods)|Other kinds of clustering]]
   - [[machine-learning/06-classical-ml/28-clustering-2#Clustering type 3: connectivity-based (hierarchical)|Hierarchical clustering]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/28-clustering-2#Clustering type 4: distribution-based|Clustering type 4: distribution-based]]
   - [[machine-learning/06-classical-ml/28-clustering-2#Clustering type 5: fuzzy|Clustering type 5: fuzzy]]
   - [[machine-learning/06-classical-ml/28-clustering-2#Applications of Clustering|Applications of Clustering]]
   - [[machine-learning/06-classical-ml/29-clustering-3#The elbow method (choosing k)|The elbow method]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/29-clustering-3#Worked example: WCSS by hand|Worked example: WCSS by hand]]
   - [[machine-learning/06-classical-ml/29-clustering-3#The silhouette score (checking quality)|The silhouette score]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/29-clustering-3#Silhouette score worked by hand|Silhouette score worked by hand]]
   - [[machine-learning/06-classical-ml/29-clustering-3#Silhouette from raw points|Silhouette from raw points]]
   - [[machine-learning/06-classical-ml/29-clustering-3#Other checks|Other checks]]
7. **[[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive logic programming]]**
   - [[machine-learning/06-classical-ml/31-inductive-logic-programming#What ILP is|What ILP is]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/31-inductive-logic-programming#How ILP is different|How ILP is different]]
   - [[machine-learning/06-classical-ml/31-inductive-logic-programming#Core Components|Core components]] *(asked in past papers)*
   - [[machine-learning/06-classical-ml/31-inductive-logic-programming#Popular Systems|Popular Systems]]
   - [[machine-learning/06-classical-ml/31-inductive-logic-programming#Characteristics|Characteristics]]
   - [[machine-learning/06-classical-ml/31-inductive-logic-programming#Applications of ILP|Applications]]
8. **[[machine-learning/09-computer-vision/01-cnns|Examples from vision]]**
   - [[machine-learning/09-computer-vision/01-cnns#The convolution operation|The convolution operation]]
   - [[machine-learning/09-computer-vision/01-cnns#Layers get more abstract with depth|Layers get more abstract with depth]]
   - [[machine-learning/09-computer-vision/01-cnns#Pooling — shrinking the representation|Pooling]]
   - [[machine-learning/09-computer-vision/01-cnns#Vision Transformers — the newer alternative|Vision Transformers — the newer alternative]]
   - [[machine-learning/09-computer-vision/01-cnns#Gotchas|Gotchas]]
9. **[[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings|Examples from language understanding]]**
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Text preprocessing|Text preprocessing]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Embeddings — representing meaning|Embeddings]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Why embeddings matter downstream|Why embeddings matter downstream]]
   - [[machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Modern NLP|Modern NLP]]
   - [[machine-learning/06-classical-ml/18-naive-bayes-2#Bag of words: turning text into numbers|Bag of words]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-1|Mock Exam 1: the real SSG 535 2025/26 paper]]
- [[machine-learning/question-bank#SSG 535 past paper (year unknown)|The SSG 535 past paper (year unknown): 30 multiple-choice questions and Section B]]
- [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-2|Mock Exam 2]]
- [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-3|Mock Exam 3]]
- [[old-unilag-systems-engineering/500l/ssg-535-mock-exam-4|Mock Exam 4]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
