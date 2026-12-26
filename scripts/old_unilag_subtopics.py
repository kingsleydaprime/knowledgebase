"""Sub-topics, past questions and practice questions for the old UNILAG course guide.

Imported by scripts/old-unilag-guide.py, which renders them; run that script, not this one.

How the guide uses this (his call, 2026-12-10; the per-topic sections were removed):
  - each sub-topic heading marks where a topic sits in a lesson, so the course page can list
    every part of the lesson from there to where the next topic starts;
  - the sub-topic name becomes the part's label, and asked=True shows "(asked in past papers)".
The one-line descriptions, past and practice questions are kept here as reference but are no
longer shown on the pages. PAPERS still gives each page its "Whole papers and mock exams".
"""

# SUBTOPICS[code][topic] = dict(subs=[...], past=[...]) gives a topic its own section on
# the course page, listing what the topic is made of so a student can jump straight there.
#   subs: (name, "lesson-path#Heading", "one plain sentence saying what it is", asked)
#         asked=True when a past or practice question in the bank asks about it.
#   past: (label, "bank-path#Heading") for past-paper questions on this topic.
#   practice: (label, "bank-path#Heading") for questions written from the lessons.
# Each topic section also links the "Check your understanding" quiz of every lesson its
# sub-topics come from, found automatically.
# Every "#Heading" is checked against the lesson, so a renamed heading fails the run.
# Pilot (2026-12-09): SSG 535 and SSG 518. Other courses get theirs later (BUILD-PLAN).
DT = "machine-learning/06-classical-ml/"
EV = "machine-learning/05-model-evaluation/"
MLB = "machine-learning/question-bank#"
AIB = "artificial-intelligence/question-bank#"
AM1 = "old-unilag-systems-engineering/500l/ssg-518-mock-exam-1#"
T26 = " (SSG 518 class test, 2026)"
AIS = "artificial-intelligence/02-uninformed-search/"
AIH = "artificial-intelligence/03-heuristic-search/"
AIA = "artificial-intelligence/04-adversarial-search/"
IT = "information-theory/"
OA = "machine-learning/11-other-architectures/"

SUBTOPICS = {
  "SSG 535": {
    "Decision trees": dict(subs=[
      ("What a decision tree is", DT + "09-decision-trees-1#Parts of a decision tree", "A decision tree asks one question about a feature at each node and follows the answer down to a leaf that gives the prediction.", False),
      ("Entropy", DT + "09-decision-trees-1#Entropy", "Entropy measures how mixed the labels in a group are: 0 when every row has the same label, and 1 bit when two labels are split half and half.", True),
      ("Information gain", DT + "10-decision-trees-2#Information gain", "Information gain is how much the entropy drops when you split the rows on one feature, and the tree splits on the feature with the biggest gain.", True),
      ("Choosing the root node by hand (Play Tennis)", DT + "11-decision-trees-3#Step 1: Choose the root node", "You work out the gain of every feature on the whole table, and the highest one becomes the root.", True),
      ("Growing the branches", DT + "12-decision-trees-4#Step 2: Sunny branch", "Each branch repeats the same calculation on only its own rows, until every leaf holds one label.", True),
      ("Gini impurity", DT + "13-decision-trees-5#The Gini formula", "Gini impurity is another way to measure how mixed a group is: 1 minus the sum of each label's share squared.", True),
      ("Entropy against Gini", DT + "15-decision-trees-7#Seeing entropy and Gini side by side", "The two measures usually pick the same split, and the lesson shows where they differ.", True),
      ("Pruning and overfitting", DT + "16-decision-trees-8#Pruning: Preventing Over-fitting in Decision Trees", "Pruning cuts back branches that only memorise the training rows, so the tree does better on new data.", False),
      ("Advantages and disadvantages", DT + "16-decision-trees-8#Advantages and Disadvantages of Decision Trees", "Trees are easy to read and need little data preparation, but a small change in the data can give a very different tree.", True),
      ("Random forests", DT + "16-decision-trees-8#Random forests — many trees, averaged", "A random forest trains many trees on random samples of the rows and lets them vote.", False),
    ], past=[
      ("Question 1: decision tree on the Buy Laptop table (2025/26)", MLB + "Question 1: Decision tree (SSG 535, 2025/26)"),
      ("Section B Question One: entropy and Gini on the Play table (2024/25)", MLB + "Section B Question One: a decision tree with entropy and Gini (20 marks)"),
      ("Question 6: overfitting and a decision tree workflow (2025/26)", MLB + "Question 6: Overfitting and a decision tree workflow (SSG 535, 2025/26)"),
    ], practice=[
      ("Information gain of one split", MLB + "Information gain of one split"),
    ]),
    "Bayesian networks": dict(subs=[
      ("What a Bayesian network is", DT + "21-bayesian-networks-1#Basic Structure of a Bayesian Network", "A Bayesian network is a graph of arrows showing which events cause which, with a probability table at each node.", False),
      ("Conditional probability tables", DT + "21-bayesian-networks-1#Conditional Probability Tables (CPTs)", "Each node's table gives its probability for every combination of its parents' values.", False),
      ("Bayes' theorem", DT + "21-bayesian-networks-1#Bayes Theorem", "Bayes' theorem turns the probability of the evidence given a cause into the probability of the cause given the evidence.", False),
      ("The burglary alarm example", DT + "22-bayesian-networks-2#Worked example 1: a false alarm, and both call", "You multiply the right row from each table to get the probability of one whole situation.", False),
    ], practice=[
      ("Mean, variance and Bayes' theorem", MLB + "Mean, variance and Bayes' theorem"),
      ("KNN regression and Bayes on one word", MLB + "KNN regression and Bayes on one word"),
    ]),
    "Instance-based learning": dict(subs=[
      ("What instance-based learning is", DT + "01-instance-based-learning#What instance-based learning is", "An instance-based learner keeps the training rows and compares each new case with them, instead of building a model first.", True),
      ("Eager and lazy learning", DT + "01-instance-based-learning#Seeing eager and lazy learning", "Eager learners do the work while training; lazy learners wait until a question comes.", True),
      ("Advantages", DT + "01-instance-based-learning#Advantages of instance-based learning", "It needs no training time and adapts as soon as you add new rows.", True),
      ("Disadvantages", DT + "01-instance-based-learning#Disadvantages of instance-based learning", "It stores all the data and is slow at prediction time, because every new case is compared with every row.", True),
      ("K-nearest neighbours", "machine-learning/06-classical-ml/02-k-nearest-neighbours-1#How KNN Works (step by step)", "KNN finds the K closest training rows and lets them vote on the answer.", False),
      ("Distance measures", DT + "06-distance-measures#The four distance measures", "Euclidean, Manhattan, Minkowski and Hamming distance are the ways of saying how close two rows are.", False),
    ], past=[
      ("Question 4: instance-based learning and kernel machines (2025/26)", MLB + "Question 4: Instance-based learning and kernel machines (SSG 535, 2025/26)"),
      ("Section B Question Three: define instance-based learning and ILP (2024/25)", MLB + "Section B Question Three (a)–(c): instance-based learning and ILP (10 marks)"),
    ], practice=[
      ("KNN regression and Bayes on one word", MLB + "KNN regression and Bayes on one word"),
    ]),
    "Kernel machines": dict(subs=[
      ("What a kernel computes", DT + "25-kernel-machines-1#What a kernel function computes", "A kernel gives the similarity of two points as if they had been lifted into more dimensions, without doing the lifting.", False),
      ("The kernel trick", DT + "25-kernel-machines-1#Kernel Trick", "The trick lets a straight-line method split data that is curved, by working in the lifted space.", True),
      ("Support vector machines", DT + "26-kernel-machines-2#Kernel Methods in Support Vector Machine (SVM)", "An SVM draws the boundary with the widest gap between the classes, and a kernel lets that boundary curve.", True),
      ("Choosing between SVM, KNN and naive Bayes", DT + "26-kernel-machines-2#Choosing between SVM, KNN and naive Bayes", "Each one suits different data sizes and shapes; the lesson gives the rules of thumb.", False),
    ], past=[
      ("Question 4(b): linear classifier against a kernel SVM (2025/26)", MLB + "Question 4: Instance-based learning and kernel machines (SSG 535, 2025/26)"),
    ]),
    "Clustering": dict(subs=[
      ("What clustering is", DT + "27-clustering-1#What clustering does", "Clustering groups rows that are alike when there are no labels to learn from.", True),
      ("K-means step by step", DT + "27-clustering-1#K-means step by step", "K-means puts K centres down, gives each point to its nearest centre, moves each centre to its group's average, and repeats.", False),
      ("Hierarchical clustering", DT + "28-clustering-2#Clustering type 3: connectivity-based (hierarchical)", "Hierarchical clustering joins the closest groups one at a time, building a tree of clusters.", True),
      ("Other kinds of clustering", DT + "28-clustering-2#Clustering type 2: density-based (model-based methods)", "Density-based, distribution-based and fuzzy clustering find groups in other ways.", False),
      ("The elbow method", DT + "29-clustering-3#The elbow method (choosing k)", "The elbow method picks K where adding more clusters stops making the groups much tighter.", True),
      ("The silhouette score", DT + "29-clustering-3#The silhouette score (checking quality)", "The silhouette score checks that each point is closer to its own cluster than to the next one.", True),
    ], past=[
      ("Question 5(a): segmenting telecom customers (2025/26)", MLB + "Question 5: Clustering and ILP (SSG 535, 2025/26)"),
    ]),
    "Inductive logic programming": dict(subs=[
      ("What ILP is", DT + "31-inductive-logic-programming#What ILP is", "ILP learns rules written in logic from examples and background facts.", True),
      ("Core components", DT + "31-inductive-logic-programming#Core Components", "Background knowledge, positive examples and negative examples go in, and a rule that fits them comes out.", True),
      ("Applications", DT + "31-inductive-logic-programming#Applications of ILP", "ILP is used where the answer must be a readable rule, such as in drug discovery.", False),
    ], past=[
      ("Question 5(b): learning the sibling rule (2025/26)", MLB + "Question 5: Clustering and ILP (SSG 535, 2025/26)"),
      ("Section B Question Three (c): define ILP (2024/25)", MLB + "Section B Question Three (a)–(c): instance-based learning and ILP (10 marks)"),
    ]),
    "Evaluation": dict(subs=[
      ("Regression or classification?", "machine-learning/01-foundations-of-ml/04-types-of-learning-1#Seeing classification against regression", "Classification predicts a category, like spam or not spam; regression predicts a number, like a price.", True),
      ("The confusion matrix", EV + "01-evaluation-metrics-1#Confusion Matrix", "The confusion matrix counts true positives, false positives, true negatives and false negatives.", True),
      ("Accuracy, precision, recall and F1", EV + "01-evaluation-metrics-1#1. Accuracy", "These four scores come straight from the confusion matrix, each answering a different question about the mistakes.", True),
      ("ROC curve and AUC", EV + "04-evaluation-metrics-4#The ROC curve and AUC values", "The ROC curve plots the true positive rate against the false positive rate at every threshold, and AUC is the area under it.", True),
      ("Log loss", EV + "03-evaluation-metrics-3#Logarithmic Loss (Log Loss)", "Log loss punishes a model for being confident and wrong.", False),
      ("MAE", EV + "05-evaluation-metrics-5#1. Mean Absolute Error (MAE)", "MAE is the average size of the errors, ignoring their sign.", True),
      ("MSE and RMSE", EV + "05-evaluation-metrics-5#3. Root Mean Squared Error (RMSE)", "MSE averages the squared errors and RMSE is its square root, so big errors count much more.", True),
      ("R²", EV + "05-evaluation-metrics-5#4. R² (R-squared)", "R² says what share of the spread in the actual values the model explains: 1 is perfect, 0 is no better than guessing the mean.", True),
      ("MAPE", EV + "05-evaluation-metrics-5#5. Mean Absolute Percentage Error (MAPE)", "MAPE is the average error as a percentage of the actual value.", True),
      ("Overfitting and underfitting", EV + "06-overfitting-and-regularization-1#Under-fitting vs over-fitting", "An overfit model scores far higher on training data than test data; an underfit one scores low on both.", True),
      ("Cross-validation", EV + "08-validation-and-tuning-1#K-fold cross-validation step by step", "K-fold cross-validation tests the model K times, each time holding out a different slice of the data.", False),
    ], past=[
      ("Section B Question Two (b): two regression and two classification use cases (2024/25)", MLB + "Section B Question Two (b): regression and classification use cases (10 marks)"),
      ("Section B Question Two (a): MAPE, R² and RMSE (2024/25, also practice question 1)", MLB + "Regression metrics: MAPE, R² and RMSE (SSG 535 practice question 1)"),
      ("Section B Question Three (d): choosing a model by its metrics (2024/25, also practice question 2)", MLB + "Choosing a model by its metrics (SSG 535 practice question 2)"),
      ("Question 2: sales forecast MSE, RMSE, MAE and R² (2025/26)", MLB + "Question 2: Sales forecast error metrics (SSG 535, 2025/26)"),
      ("Question 3: confusion matrix for 100 patients (2025/26)", MLB + "Question 3: Confusion matrix for 100 patients (SSG 535, 2025/26)"),
      ("Question 6(a): which model overfits (2025/26)", MLB + "Question 6: Overfitting and a decision tree workflow (SSG 535, 2025/26)"),
    ], practice=[
      ("Metrics from counts", MLB + "Metrics from counts"),
      ("When accuracy lies", MLB + "When accuracy lies"),
      ("Five folds of 1,000 rows", MLB + "Five folds of 1,000 rows"),
    ]),
    "Examples from language understanding": dict(subs=[
      ("Text preprocessing", "machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Text preprocessing", "Text is cleaned and cut into tokens before a model can use it.", False),
      ("Embeddings", "machine-learning/10-sequence-models-and-nlp/01-nlp-and-embeddings#Embeddings — representing meaning", "An embedding turns a word into a list of numbers, so words with similar meanings sit close together.", False),
      ("Bag of words", DT + "18-naive-bayes-2#Bag of words: turning text into numbers", "A bag of words counts how often each word appears, ignoring the order.", False),
    ], practice=[
      ("Cosine similarity and attention weights", MLB + "Cosine similarity and attention weights"),
    ]),
    "Examples from vision": dict(subs=[
      ("The convolution operation", "machine-learning/09-computer-vision/01-cnns#The convolution operation", "A convolution slides a small filter over the image to pick out edges and shapes.", False),
      ("Pooling", "machine-learning/09-computer-vision/01-cnns#Pooling — shrinking the representation", "Pooling shrinks the image by keeping the strongest value in each small patch.", False),
    ], practice=[
      ("The size of a convolutional layer", MLB + "The size of a convolutional layer"),
    ]),
  },
  "SSG 518": {
    "Search methods in AI problems": dict(subs=[
      ("State space and search tree", AIS + "01-what-search-is#State space versus search tree", "The state space is every situation the problem can be in; the search tree is the part of it a method actually explores.", False),
      ("Data-driven and goal-driven search", AIS + "01-what-search-is#Data-driven search", "Data-driven search works forward from the start; goal-driven search works backward from the goal.", False),
      ("Measuring a search method", AIS + "02-measuring-a-search-method#The four criteria", "Methods are judged on completeness, optimality, time and space.", True),
      ("Breadth-first and depth-first search", AIS + "03-breadth-first-search#What breadth-first search is", "BFS explores level by level with a queue; DFS goes deep first with a stack.", True),
      ("Iterative deepening", AIS + "06-iterative-deepening-search#What iterative deepening search is", "Iterative deepening runs depth-limited search with limits 0, 1, 2 and so on.", True),
      ("Uniform-cost search", AIS + "07-uniform-cost-search-1#What uniform-cost search is", "Uniform-cost search always expands the cheapest path found so far.", True),
      ("Comparing the methods", AIS + "10-comparing-uninformed-search#The comparison table", "One table sets the uninformed methods side by side.", True),
      ("Missionaries and cannibals", AIS + "11-river-crossing-puzzles#Missionaries and cannibals: the puzzle", "A classic puzzle you formulate as states and moves and then search.", True),
    ], past=[
      ("Brute-force search algorithms", AIB + "Brute-force search algorithms (SSG 503, 2012/13, 2014/15, 2015/16, 2016/17)"),
      ("Search orders on a tree with arc lengths (2015/16)", AIB + "Search orders on a tree with arc lengths (SSG 503, 2015/16)"),
      ("Backtracking depth-first search space (2015/16)", AIB + "Backtracking depth-first search space (SSG 503, 2015/16)"),
      ("Missionaries and cannibals (2019/20)", AIB + "Missionaries and cannibals (SSG 503, 2019/20)"),
      ("2025/26 exam Q3(a): state-space terms", AM1 + "(a) State-space terms"),
      ("2025/26 exam Q3(b): search strategies on the 8-puzzle or TSP", AM1 + "(b) Search strategies on the 8-puzzle or TSP"),
      ("2025/26 exam Q3(c): uninformed against informed search", AM1 + "(c) Uninformed versus informed search"),
      ("2025/26 exam Q4(b): the goat, the yam and the lion", AM1 + "(b) The goat, the yam and the lion"),
    ], practice=[
      ("Iterative deepening against breadth-first: how much repeated work?", AIB + "Iterative deepening against breadth-first: how much repeated work? (from the lessons)"),
      ("Choosing an uninformed method", AIB + "Choosing an uninformed method (from the lessons)"),
    ]),
    "Self-organising systems": dict(subs=[
      ("What a self-organising system is", OA + "04-self-organising-systems-1#What a self-organising system is", "A self-organising system is one where order appears from the parts acting on local rules, with no one in charge.", True),
      ("The three components", OA + "04-self-organising-systems-1#How it works: the three components", "Local interactions and feedback loops are how it happens, and emergence, order across the whole system, is the result.", True),
      ("Examples from nature and people", OA + "04-self-organising-systems-1#Examples from nature and people", "Birds in flight, magnetism, cellular automata, herds and groupthink are the examples to give, each with why it counts.", True),
      ("The self-organising map", OA + "05-self-organising-systems-2#The self-organising map, in words", "A self-organising map is a network whose nodes move toward the inputs they win, so similar inputs end up side by side.", False),
      ("Swarm intelligence", OA + "06-self-organising-systems-3#Swarm intelligence", "Swarm intelligence copies ants and birds to solve problems with many simple agents.", False),
    ], past=[
      ("Self-organising systems: three examples and why (2016/17, 2017/18, 2019/20)", AIB + "Self-organising systems (SSG 503, 2016/17, 2017/18, 2019/20)"),
      ("Class test 2026 Q1(c): three self-organising systems", AIB + "Question 1(c): three self-organising systems" + T26),
    ]),
    "Information theory": dict(subs=[
      ("Self-information", IT + "01-what-information-is#Self-information", "The information in one outcome is how surprising it is: rarer outcomes carry more bits.", False),
      ("Entropy", IT + "01-what-information-is#Entropy", "Entropy is the average surprise of a random variable. It is the same formula as decision-tree entropy, applied to any variable, not only to class labels.", True),
      ("The binary entropy function (a loaded coin)", IT + "01-what-information-is#The binary entropy function", "A fair coin has 1 bit of entropy, and the more loaded it is, the lower its entropy.", True),
      ("Joint entropy", IT + "02-entropy-joint-conditional-and-mutual#Joint entropy", "Joint entropy is the entropy of two variables taken together, worked straight from the joint probability table.", True),
      ("Conditional entropy", IT + "02-entropy-joint-conditional-and-mutual#Conditional entropy", "Conditional entropy is how uncertain one variable still is once you know the other.", False),
      ("Mutual information", IT + "02-entropy-joint-conditional-and-mutual#Mutual information", "Mutual information is how much knowing one variable tells you about the other; information gain in decision trees is this same idea.", True),
    ], past=[
      ("Find the entropy of a joint table (2019/20)", AIB + "Entropy from a joint table (SSG 503, 2019/20)"),
      ("Why a loaded coin has lower entropy (2016/17, 2017/18)", AIB + "Why a loaded coin has lower entropy (SSG 503, 2016/17, 2017/18)"),
      ("Class test 2026 Q1(a): what entropy is in information theory", AIB + "Question 1(a): entropy in information theory" + T26),
      ("Class test 2026 Q1(b): entropy of a joint table", AIB + "Question 1(b): entropy of a joint table" + T26),
      ("2025/26 exam Q5(a): entropy", AM1 + "(a) Entropy"),
      ("2025/26 exam Q5(b): mutual information", AM1 + "(b) Mutual information"),
    ]),
    "Rational decision making": dict(subs=[
      ("What decision making is", OA + "07-rational-decision-making-1#What decision making is", "Decision making is choosing a course of action out of several alternatives, with the goal of getting the most benefit.", True),
      ("What rational decision making is", OA + "07-rational-decision-making-1#What rational decision making is", "A rational decision compares the costs and benefits of every option with logic and a set process, not feeling.", True),
      ("Two types of decision", OA + "07-rational-decision-making-1#Two types of decision", "Deciding \"which one\" picks one option from a list; deciding \"how many\" picks an amount.", True),
      ("Marginal benefit and marginal cost", OA + "07-rational-decision-making-1#Terms used in rational decision making", "Marginal benefit is the extra benefit of one more step, and marginal cost is the extra cost of that same step.", True),
      ("The net benefit rule", OA + "07-rational-decision-making-1#The net benefit rule", "For a \"which one\" choice, never pick a negative net benefit, and pick the highest positive one.", True),
      ("The marginal rule", OA + "07-rational-decision-making-1#The marginal rule", "For a \"how many\" choice, take one more step only while its marginal benefit is bigger than its marginal cost.", True),
      ("The six-step model and weighted ranks", OA + "08-rational-decision-making-2#Step 5: evaluate the alternatives", "Rank each option on each criterion, multiply by the weights and add; with rank 1 as best, the lowest total wins.", True),
    ], past=[
      ("Class test 2026 Q2(a): define decision making and its goals", AIB + "Question 2(a): decision making and its goal" + T26),
      ("Class test 2026 Q2(b): two types of decision", AIB + "Question 2(b): the two types of decision" + T26),
      ("Class test 2026 Q2(c): the housing decision with weights 0.9, 0.6, 0.3", AIB + "Question 2(c): the housing decision with new weights" + T26),
      ("Class test 2026 Q2(d): marginal benefit against marginal cost", AIB + "Question 2(d): marginal benefit and marginal cost" + T26),
      ("Class test 2026 Q2(e): the option each type of decision chooses", AIB + "Question 2(e): the option each type of decision chooses" + T26),
    ]),
    "Pattern recognition": dict(subs=[
      ("What pattern recognition is", DT + "32-pattern-recognition-1#What pattern recognition is", "Pattern recognition is sorting inputs into classes by the features they show.", True),
      ("The steps of pattern recognition", DT + "32-pattern-recognition-1#The steps of pattern recognition", "Collect the data, choose the features, choose the model, train the classifier, then evaluate it.", True),
      ("Statistical models and the nearest mean", DT + "33-pattern-recognition-2#Worked example 1: a nearest-mean model", "A new point goes to the class whose average point is closest.", True),
      ("Structural and neural models", DT + "34-pattern-recognition-3#Model 2: structural models", "Structural models describe a pattern by its parts and how they join; neural models learn the features themselves.", False),
      ("The perceptron and its line", "machine-learning/08-deep-learning/01-the-perceptron-1#Deriving the slope and intercept", "A perceptron is one neuron that splits two classes with a straight line; its weights give the slope and intercept.", True),
      ("How a perceptron learns", "machine-learning/08-deep-learning/02-the-perceptron-2#The learning rule", "After each mistake, every weight moves by the learning rate times the error times its input.", False),
      ("Linear separability and XOR", "machine-learning/08-deep-learning/03-the-perceptron-3#What linear separability is", "Two classes are linearly separable if one straight line can split them; XOR is not.", True),
    ], past=[
      ("2016/17 exam Q5: the perceptron, linear separability and its line", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-3#Question 5"),
      ("Classifying leaves by nearest neighbour and centroid", AIB + "Classifying leaves by nearest neighbour and centroid (SSG 503, 2012/13, 2014/15)"),
      ("2025/26 exam Q1(a): the pattern recognition system and its steps", AM1 + "(a) The pattern recognition system and its steps"),
      ("2025/26 exam Q1(b): design a plant disease detection system", AM1 + "(b) Design a plant disease detection system"),
    ]),
    "Parametric and non-parametric training of pattern classifiers": dict(subs=[
      ("Parametric and non-parametric", DT + "35-parametric-and-non-parametric-classifiers-1#The standard definition", "A parametric classifier assumes a fixed shape with a few numbers to learn; a non-parametric one lets the data decide the shape.", True),
      ("A Gaussian against a Parzen window", DT + "36-parametric-and-non-parametric-classifiers-2#Parametric in action: fit a Gaussian", "The same data classified both ways, showing when they disagree.", False),
      ("The four test options", DT + "37-parametric-and-non-parametric-classifiers-3#The four test options", "A classifier can be tested on its training set, a supplied test set, cross-validation or a percentage split.", True),
      ("Cohen's kappa", DT + "37-parametric-and-non-parametric-classifiers-3#Measure 1: Cohen's kappa", "Kappa measures how much better a classifier does than chance agreement.", True),
      ("MAE, RMSE and ROC area", DT + "38-parametric-and-non-parametric-classifiers-4#Measures 2 and 3: MAE and RMSE", "The other measures used to compare classifiers in the course's paper.", True),
    ], past=[
      ("Class test 2026 Q2(f): parametric against non-parametric models", AIB + "Question 2(f): parametric and non-parametric models" + T26),
      ("2025/26 exam Q2(a): parametric against non-parametric classifiers", AM1 + "(a) Parametric versus non-parametric classifiers"),
      ("2025/26 exam Q2(b)(i): training set against 10-fold cross-validation", AM1 + "(b)(i) Use Training Set versus 10-fold cross-validation"),
      ("2025/26 exam Q2(b)(ii): reading the metrics", AM1 + "(b)(ii) Reading the metrics"),
    ]),
    "Problem solving": dict(subs=[
      ("The five steps of problem solving", "artificial-intelligence/01-foundations/08-problem-solving-in-ai#The five steps of problem solving", "Identify the problem, formulate it, formulate a strategy, execute and monitor, then learn and adapt.", False),
      ("The five parts of a problem", "artificial-intelligence/01-foundations/08-problem-solving-in-ai#The five parts of a problem", "Initial state, actions, transition model, goal test and path cost.", False),
      ("The state space", "artificial-intelligence/01-foundations/08-problem-solving-in-ai#The state space", "Every state the problem can reach, joined by the actions between them.", True),
    ], past=[
      ("2025/26 exam Q3(a): state-space terms", AM1 + "(a) State-space terms"),
    ]),
    "The minimax algorithm": dict(subs=[
      ("MAX, MIN and the game tree", AIA + "01-games-as-search#MAX and MIN", "MAX picks the move with the highest value, MIN the lowest, taking turns down the game tree.", True),
      ("The four steps of minimax", AIA + "02-minimax-1#The four steps", "Build the tree, score the end states, back the values up, then pick the best move at the top.", True),
      ("Nim", AIA + "03-nim#The game tree", "A small game worked fully with minimax, showing who wins with perfect play.", True),
      ("Evaluation functions", AIA + "04-minimax-2#Evaluation functions", "When the tree is too big, the search is cut off and the positions are scored with an estimate.", False),
    ], past=[
      ("Nim with 7 tokens (2019/20)", AIB + "Nim with 7 tokens (SSG 503, 2019/20)"),
      ("2025/26 exam Q6(a): minimax and alpha-beta", AM1 + "(a) Minimax and alpha-beta"),
    ], practice=[
      ("Minimax and alpha-beta on a three-way choice", AIB + "Minimax and alpha-beta on a three-way choice (from the lessons)"),
    ]),
    "Alpha-beta pruning": dict(subs=[
      ("Alpha and beta", AIA + "05-alpha-beta-pruning-1#Alpha and beta", "Alpha is the best score MAX is sure of so far, and beta is the best MIN is sure of.", True),
      ("Tracing alpha-beta on a tree", AIA + "05-alpha-beta-pruning-1#Tracing the left side", "Walking the tree left to right, a branch is cut as soon as alpha meets or passes beta.", True),
      ("Why move order matters", AIA + "06-alpha-beta-pruning-2#Changing the order", "Looking at the best moves first lets alpha-beta cut far more branches.", False),
    ], past=[
      ("Alpha-beta on the A–O tree (2019/20)", AIB + "Alpha-beta on the A–O tree (SSG 503, 2019/20)"),
      ("2025/26 exam Q6(b): alpha-beta on a game tree", AM1 + "(b) Alpha-beta on a game tree"),
    ], practice=[
      ("Minimax and alpha-beta on a three-way choice", AIB + "Minimax and alpha-beta on a three-way choice (from the lessons)"),
    ]),
    "Heuristic approaches to state space search": dict(subs=[
      ("The heuristic function h(n)", AIH + "01-heuristics-and-heuristic-search#The heuristic function h(n)", "A heuristic guesses how far a state is from the goal, so the search can try the promising states first.", True),
      ("Greedy best-first search", AIH + "03-greedy-best-first-search#What greedy best-first search is", "Greedy search always expands the state the heuristic says is closest to the goal.", True),
      ("A* search", AIH + "04-a-star-search-1#What A* is", "A* adds the cost so far to the heuristic guess, and finds the cheapest path when the heuristic never overestimates.", False),
      ("Hill climbing and its traps", AIH + "07-hill-climbing-1#The three traps", "Hill climbing can get stuck on foothills (local maxima), plateaus and ridges.", True),
      ("Beam search", AIH + "09-beam-search#What beam search is", "Beam search keeps only the best few states at each level.", True),
      ("Simulated annealing", AIH + "10-simulated-annealing#What simulated annealing is", "Simulated annealing sometimes takes a worse move on purpose, less often as it cools, to escape local maxima.", True),
    ], past=[
      ("Heuristic search as a quintuple", AIB + "Heuristic search as a quintuple (SSG 503, 2016/17, 2017/18)"),
      ("Hill climbing, foothills, plateaus, ridges, beam and best-first search", AIB + "Hill climbing, foothills, plateaus, ridges, beam search and best-first search (SSG 503, 2012/13, 2014/15)"),
      ("Stochastic search (2015/16)", AIB + "Stochastic search (SSG 503, 2015/16)"),
      ("Greedy search and local optima (2015/16)", AIB + "Greedy search and local optima (SSG 503, 2015/16)"),
      ("2025/26 exam Q4(a): the 8-puzzle by heuristic search", AM1 + "(a) The 8-puzzle by heuristic search"),
    ], practice=[
      ("Simulated annealing: will it take the worse move?", AIB + "Simulated annealing: will it take the worse move? (from the lessons)"),
      ("Two heuristics for one 8-puzzle state", AIB + "Two heuristics for one 8-puzzle state (from the lessons)"),
    ]),
  },
}

PAPERS = {
  "BUS 430": [
    ("Mock Exam 1: a clinic, blocks of concrete, and stalls in the way", "old-unilag-systems-engineering/500l/bus-430-mock-exam-1"),
    ("Mock Exam 2: street lights, poles for three towns, and a festival", "old-unilag-systems-engineering/500l/bus-430-mock-exam-2"),
    ("Mock Exam 3: a school library, two lorries, and a false fire alarm", "old-unilag-systems-engineering/500l/bus-430-mock-exam-3"),
  ],
  "SSG 535": [
    ("Mock Exam 1: the real SSG 535 2025/26 paper", "old-unilag-systems-engineering/500l/ssg-535-mock-exam-1"),
    ("Mock Exam 2: the real SSG 535 2024/25 paper", "old-unilag-systems-engineering/500l/ssg-535-mock-exam-2"),
    ("Mock Exam 3: Gini trees, naive Bayes, KNN and clustering", "old-unilag-systems-engineering/500l/ssg-535-mock-exam-3"),
    ("Mock Exam 4: Bayesian networks, kernels, LVQ and PCA", "old-unilag-systems-engineering/500l/ssg-535-mock-exam-4"),
    ("Mock Exam 5: the whole course, mixed", "old-unilag-systems-engineering/500l/ssg-535-mock-exam-5"),
    ("The SSG 535 question bank", "machine-learning/question-bank"),
  ],
  "SSG 518": [
    ("Mock Exam 1: the real SSG 518 2025/26 paper", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-1"),
    ("Mock Exam 2: the real 2019/2020 paper (set as SSG 503)", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-2"),
    ("Mock Exam 3: the real 2016/2017 paper (set as SSG 503)", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-3"),
    ("Mock Exam 4: the real 2015/2016 paper (set as SSG 503)", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-4"),
    ("Mock Exam 5: the real 2014/2015 paper (set as SSG 503)", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-5"),
    ("Mock Exam 6: classifiers, A*, mutual information and alpha-beta", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-6"),
    ("Mock Exam 7: drawing questions, Gaussian and Parzen classifiers, hill climbing", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-7"),
    ("Mock Exam 8: ROC curves, search trees, water jugs and Nim", "old-unilag-systems-engineering/500l/ssg-518-mock-exam-8"),
    ("The 2026 SSG 518 class test", AIB + "SSG 518 class test (2026)"),
  ],
}



# ---------------- 500L rollout (2026-12-09) ----------------
def S(name, target, what, asked=False):
    return (name, target, what, asked)

CG = "computer-graphics/"
CGB = "computer-graphics/question-bank#"
CGM = "old-unilag-systems-engineering/500l/ssg-511-mock-exam-1#"
ED = "engineering-design-and-prototyping/"
CM = "continuum-mechanics/"

_solid = [
  S("Parametric, feature-based modelling", ED + "20-cad-and-simulation#Parametric, feature-based modelling", "A part is built from features such as extrudes and holes, each driven by dimensions you can change later."),
  S("Assemblies and outputs", ED + "20-cad-and-simulation#Assemblies and outputs", "Parts are joined into assemblies, and the model gives drawings, files for making the part and inputs for simulation."),
]
_sim = [
  S("Which simulation tool for which question", ED + "20-cad-and-simulation#Simulation: which tool for which question", "Stress, heat, flow and motion each need a different kind of simulation."),
  S("How finite element analysis works", ED + "20-cad-and-simulation#How finite element analysis works", "FEA cuts the part into small elements, solves simple equations on each and joins the answers."),
  S("From stress to a factor of safety", ED + "20-cad-and-simulation#From stress to a factor of safety", "The factor of safety is the material's strength divided by the highest stress the simulation finds."),
  S("Trusting a simulation", ED + "20-cad-and-simulation#Trusting a simulation", "A simulation is only believed after its mesh, loads and results are checked against hand calculations or tests."),
]
_comsol = [
  S("What the ink-jet model is", CG + "38-comsol-ink-jet-breakup#What this model is", "A COMSOL model of a liquid jet breaking into droplets, the worked example for multiphysics software.", True),
  S("The step-by-step model build", CG + "38-comsol-ink-jet-breakup#2. The step-by-step model build (the answer to write)", "Geometry, physics, equations, materials, boundary and initial conditions, mesh, study, then checking the results.", True),
  S("The governing equations", CG + "38-comsol-ink-jet-breakup#The model build, step 4: the governing equations", "The flow is described by the Navier–Stokes equations plus an equation that tracks where the liquid ends and the air begins.", True),
  S("Mesh, study and validation", CG + "38-comsol-ink-jet-breakup#The model build, steps 10–12: calibrate, post-process and validate", "The model is calibrated, its results plotted, and then compared with real measurements.", True),
]
_comsol_past = [("2025/26 exam Q3: numerical modelling of ink-jet printing", CGM + "Question 3")]

SUBTOPICS.update({
  "SSG 511": {
    "The graphics process": dict(subs=[
      S("What computer graphics is", CG + "01-introduction-to-computer-graphics#What computer graphics is", "Computer graphics is making and changing pictures with a computer, and working with the computer through those pictures.", True),
      S("Command-based and interactive computing", CG + "01-introduction-to-computer-graphics#Command based computing and interactive computing", "In command-based computing you type instructions; in interactive computing you act on pictures and see the result straight away."),
      S("The GUI and where it can improve", CG + "01-introduction-to-computer-graphics#Five areas of improvement in GUI operations", "A graphical user interface lets you work through windows, icons and pointing, and the notes list five ways it can still get better."),
      S("Applications", CG + "01-introduction-to-computer-graphics#Applications", "Graphics is used in design, films and games, medicine, science and training.", True),
      S("Display hardware: raster and random scan", CG + "02-graphics-systems-and-display-hardware#Raster scan vs random scan", "A raster screen draws every pixel row by row; a random-scan screen draws only the lines of the picture."),
      S("Refresh rate and double buffering", CG + "02-graphics-systems-and-display-hardware#Double buffering and tearing", "The screen redraws many times a second, and drawing into a hidden second buffer stops a half-drawn picture from showing."),
    ], past=[
      ("Assignment B-11(a): computer graphics and its applications", CGB + "Computer graphics and its applications (SSG 511 Assignment B-11(a))"),
    ], practice=[
      ("A frame buffer at full HD", CGB + "A frame buffer at full HD"),
    ]),
    "Projective geometry": dict(subs=[
      S("The 2D transformation matrices", CG + "14-2d-and-3d-transformations-1#2. The 2D matrices (column-vector convention)", "Translation, scaling, rotation, shear and reflection are each one 3 × 3 matrix.", True),
      S("Row-vector and column-vector forms", CG + "14-2d-and-3d-transformations-1#Shear, reflection and the row-vector form", "The same transformation is written transposed when points are rows instead of columns, so decide the convention first.", True),
      S("Recognising a matrix by its pattern", CG + "14-2d-and-3d-transformations-1#3. Recognising a matrix by its pattern", "Where the numbers sit in a matrix tells you whether it rotates, scales, shears or translates.", True),
      S("Composing transformations", CG + "14-2d-and-3d-transformations-1#4. Composing transformations", "Several transformations are joined by multiplying their matrices, and the order matters.", True),
      S("3D transformations", CG + "17-2d-and-3d-transformations-2#1. Translation and scaling in 3D (4 × 4)", "In 3D every transformation is a 4 × 4 matrix.", True),
      S("Rotation about an arbitrary axis", CG + "17-2d-and-3d-transformations-2#4. Rotation about an axis that misses the origin", "Move the axis to the origin, line it up with a main axis, rotate, then undo the first moves."),
      S("Making features end up where you want", CG + "17-2d-and-3d-transformations-2#5. The \"make these features end up there\" method", "To move a shape so given points land in given places, build the matrix from where each feature must go.", True),
    ], past=[
      ("2025/26 exam Q2(a): the first matrix", CGM + "(a) The first matrix"),
      ("2025/26 exam Q2(b): the second matrix", CGM + "(b) The second matrix"),
      ("2025/26 exam Q2(c): the third matrix", CGM + "(c) The third matrix"),
      ("2025/26 exam Q4: moving and resizing a cone", CGM + "Question 4"),
      ("Assignment B-1: a square under two matrices", CGB + "A square under two matrices (SSG 511 Assignment B-1)"),
      ("Assignment B-3: a triangle under column-vector matrices", CGB + "A triangle under column-vector matrices (SSG 511 Assignment B-3)"),
    ]),
    "Homogeneous coordinates": dict(subs=[
      S("Why homogeneous coordinates", CG + "14-2d-and-3d-transformations-1#1. Why homogeneous coordinates", "Adding one extra coordinate lets translation be a matrix multiplication like the others.", True),
      S("Points and directions: w", CG + "11-vectors-in-graphics-1#Points and directions in the computer: w", "A point has w = 1 and moves when translated; a direction has w = 0 and does not.", True),
      S("Homogeneous coordinates in 3D", CG + "17-2d-and-3d-transformations-2#3. Homogeneous coordinates in 3D", "A 3D point (x, y, z) becomes (x, y, z, 1), so 4 × 4 matrices can move it.", True),
      S("Lerp and rays", CG + "12-vectors-in-graphics-2#Rays: the line formula, aimed", "A ray is a start point plus a direction times t, the same line formula used for blending."),
      S("Normals, lighting and back-face culling", CG + "13-vectors-in-graphics-3#Back-face culling", "The cross product gives a surface's normal, which says how lit it is and whether it faces the camera."),
    ], past=[
      ("Assignment B-4: homogeneous coordinates in 3D", CGB + "Homogeneous coordinates in 3D (SSG 511 Assignment B-4, parts (i) and (ii))"),
    ], practice=[
      ("A triangle's normal and its lighting", CGB + "A triangle's normal and its lighting"),
    ]),
    "Projective transformations": dict(subs=[
      S("The transform chain", CG + "28-the-transform-pipeline#The chain", "A vertex goes from model space to world, camera, clip space and finally screen pixels, one matrix at a time."),
      S("Projection", CG + "28-the-transform-pipeline#Projection", "Perspective projection makes far things smaller by dividing by depth; orthographic projection does not."),
      S("Clip space and NDC", CG + "28-the-transform-pipeline#Clip space and NDC", "After projection, points inside the view sit in a fixed box, and anything outside it is clipped."),
      S("Depth precision", CG + "28-the-transform-pipeline#Depth precision", "Depth values are packed close together far from the camera, which causes flickering surfaces."),
      S("Normals need a different matrix", CG + "28-the-transform-pipeline#Normals need a different matrix", "Normals are transformed by the inverse transpose of the model matrix, or they stop being perpendicular."),
    ], practice=[
      ("A point outside the view volume", CGB + "A point outside the view volume"),
    ]),
    "Line drawing": dict(subs=[
      S("Why line algorithms matter", CG + "03-line-drawing-and-antialiasing-1#Why line and curve algorithms matter", "Every shape on a screen is drawn from lines and curves, so they must be fast and accurate.", True),
      S("The three types of slope", CG + "03-line-drawing-and-antialiasing-1#Three types of slope", "Gentle ($|m| < 1$), steep ($|m| > 1$) and exactly 45° lines are stepped differently.", True),
      S("DDA", CG + "03-line-drawing-and-antialiasing-1#DDA: the basis is approximation", "DDA steps along the longer direction and adds the slope each step, rounding to the nearest pixel.", True),
      S("DDA's disadvantages", CG + "04-line-drawing-and-antialiasing-2#Disadvantage 1: cumulative rounding error", "DDA uses floating point, so rounding errors add up and it is slower than an integer method.", True),
      S("Bresenham for 0 < m < 1", CG + "05-line-drawing-and-antialiasing-3#Deriving Bresenham for 0 < m < 1: step by step", "Bresenham picks between two pixels using an integer decision parameter, with no rounding.", True),
      S("Bresenham for m > 1", CG + "06-line-drawing-and-antialiasing-4#Deriving Bresenham for m > 1: step by step", "For steep lines x and y swap roles: step in y and decide in x.", True),
      S("Writing Bresenham in the exam", CG + "06-line-drawing-and-antialiasing-4#Writing it in the exam", "How to lay out the derivation and the table so every mark is visible.", True),
      S("DDA, Bresenham and midpoint compared", CG + "07-line-drawing-and-antialiasing-5#DDA vs Bresenham vs midpoint", "The midpoint method gives the same pixels as Bresenham; DDA needs floating point.", True),
      S("Dashed lines", CG + "07-line-drawing-and-antialiasing-5#Dashed (styled) lines", "A dash pattern is a mask that turns pixels on and off as the line is stepped.", True),
      S("Antialiasing", CG + "08-line-drawing-and-antialiasing-6#Antialiasing", "Antialiasing shades edge pixels partly, so lines look smooth instead of jagged.", True),
      S("Circle drawing", CG + "09-circle-drawing#3. The midpoint circle algorithm", "The midpoint circle algorithm draws one eighth of the circle and mirrors it eight ways.", True),
      S("Polygon filling", CG + "10-polygon-filling#2. The scan-line algorithm", "Scan-line fill colours between edge crossings row by row; flood and boundary fill spread from a seed pixel.", True),
      S("Clipping: Cohen–Sutherland", CG + "15-clipping-1#3. Cohen–Sutherland", "Each end point gets a four-bit region code; the codes accept or reject most lines before any intersection is worked out.", True),
      S("Clipping: Liang–Barsky", CG + "16-clipping-2#2. Liang–Barsky", "Liang–Barsky clips using the line's parametric form, finding where it enters and leaves the window.", True),
    ], past=[
      ("2025/26 exam Q1(a): why line algorithms matter, and why Bresenham", CGM + "(a) Why line algorithms matter, and why Bresenham"),
      ("2025/26 exam Q1(b): Bresenham for slopes greater than one", CGM + "(b) Bresenham for slopes greater than one"),
      ("2025/26 exam Q5(a): Cohen–Sutherland", CGM + "(a) Cohen–Sutherland"),
      ("2025/26 exam Q5(b): five lines against a window", CGM + "(b) Five lines against a window"),
      ("2025/26 exam Q6: a Bresenham program", CGM + "Question 6"),
      ("Assignment A-1 to A-5: programming tasks", CGB + "Programming tasks (SSG 511 Assignment A-1 to A-5)"),
      ("Assignment A-6: DDA and Bresenham by hand", CGB + "DDA and Bresenham by hand, (20,10) to (30,18) (SSG 511 Assignment A-6)"),
      ("Assignment A-7: the cross", CGB + "The cross (SSG 511 Assignment A-7)"),
      ("Assignment A-8: a hexagon", CGB + "A hexagon (SSG 511 Assignment A-8)"),
      ("Assignment A-9: a dashed rectangle", CGB + "A dashed rectangle (SSG 511 Assignment A-9)"),
      ("Assignment B-11(b): the two axes swapped", CGB + "The two axes swapped (SSG 511 Assignment B-11(b))"),
      ("Assignment B-7: clipping algorithms", CGB + "Clipping algorithms (SSG 511 Assignment B-7, parts 1 to 4)"),
      ("Assignment B-7 part 5: two lines against a window", CGB + "Two lines against a window (SSG 511 Assignment B-7, part 5)"),
      ("Supplementary 1: antialiasing", CGB + "Antialiasing (SSG 511 Supplementary 1)"),
      ("Supplementary 3: how much work DDA and Bresenham do", CGB + "How much work DDA and Bresenham do (SSG 511 Supplementary 3)"),
    ], practice=[
      ("A midpoint circle of radius 7", CGB + "A midpoint circle of radius 7"),
      ("Flood fill and boundary fill", CGB + "Flood fill and boundary fill"),
    ]),
    "Surface modelling": dict(subs=[
      S("Bézier curves", CG + "19-curves-1#What Bézier curves are", "A Bézier curve is pulled toward its control points and built from repeated straight-line blends.", True),
      S("The Bézier formula", CG + "20-curves-2#4. Bézier curves", "The weights on the control points come from Pascal's triangle and always add up to 1.", True),
      S("The cubic Bézier and its velocity", CG + "21-curves-3#The cubic Bézier in detail", "A cubic Bézier has four control points, and its end slopes are set by the inner two.", True),
      S("de Casteljau and splitting a curve", CG + "22-curves-4#Splitting a Bézier curve with de Casteljau", "de Casteljau finds a point on the curve by repeated blending, and the same steps split it into two halves.", True),
      S("Drawing a curve with straight lines", CG + "22-curves-4#8. Drawing a curve with straight lines", "A curve is drawn as many short lines, more of them where it bends.", True),
      S("B-splines and NURBS", CG + "23-curves-5#6. B-spline curves", "B-splines join many low-degree pieces smoothly; NURBS add a weight to each control point.", False),
      S("Surfaces from curves", CG + "26-geometry-and-meshes#Curves and surfaces", "Surfaces are built the same way as curves, with a grid of control points instead of a row."),
      S("NURBS and subdivision surfaces", CG + "26-geometry-and-meshes#NURBS and subdivision surfaces", "Design tools use NURBS surfaces; films and games use subdivision, which smooths a mesh by cutting it repeatedly."),
      S("Implicit surfaces", CG + "26-geometry-and-meshes#Implicit surfaces", "An implicit surface is every point where a function equals zero, such as a sphere's equation."),
    ], past=[
      ("2025/26 exam Q1(c)(i): the particle, its equations and control points", CGM + "(c)(i) The particle: equations and control points"),
      ("2025/26 exam Q1(c)(ii): the position at t = ½", CGM + "(c)(ii) The position at t = ½"),
      ("2025/26 exam Q1(c)(iii): the first half as a Bézier curve", CGM + "(c)(iii) The first half as a Bézier curve"),
      ("Assignment B-8: a particle in 3D", CGB + "A particle in 3D (SSG 511 Assignment B-8)"),
      ("Assignment B-9: de Casteljau by hand", CGB + "de Casteljau by hand (SSG 511 Assignment B-9)"),
      ("Assignment B-10: a particle that turns back", CGB + "A particle that turns back (SSG 511 Assignment B-10)"),
      ("Supplementary 6: a curve through two points with given slopes", CGB + "A curve through two points with given slopes (SSG 511 Supplementary 6)"),
      ("Supplementary 4 and 5: distance to a segment, drawing a curve with lines", CGB + "Distance from a point to a segment, and drawing a curve with lines (SSG 511 Supplementary 4 and 5)"),
    ]),
    "Object modelling": dict(subs=[
      S("Meshes", CG + "26-geometry-and-meshes#Meshes", "Most 3D objects are stored as a mesh: vertices joined into triangles."),
      S("A vertex is a bundle of attributes", CG + "26-geometry-and-meshes#A vertex is a bundle of attributes", "Each vertex carries its position plus a normal, texture coordinates and sometimes a colour."),
      S("Point clouds and volumes", CG + "26-geometry-and-meshes#Point clouds and volumes", "Scanned objects often come as loose points or as a 3D grid of values instead of a mesh."),
      S("Level of detail", CG + "26-geometry-and-meshes#Level of detail and simplification", "Far-away objects are drawn with simpler meshes to save work."),
    ]),
    "Reflectance models": dict(subs=[
      S("The classical models", CG + "30-shading-and-lighting#The classical models", "Ambient, diffuse and specular light added together give a surface's brightness."),
      S("Blinn–Phong", CG + "30-shading-and-lighting#Blinn–Phong", "Blinn–Phong works out the shiny highlight from the halfway vector between the light and the eye."),
      S("Physically based rendering", CG + "30-shading-and-lighting#Physically based rendering", "PBR models how real materials reflect light, so they look right under any lighting."),
      S("The Cook–Torrance BRDF", CG + "30-shading-and-lighting#The Cook–Torrance BRDF", "Cook–Torrance treats a surface as tiny mirrors facing different ways."),
      S("Shadows", CG + "30-shading-and-lighting#Shadows", "Shadow maps record what the light can see, and anything hidden from it is in shadow."),
    ], practice=[
      ("A triangle's normal and its lighting", CGB + "A triangle's normal and its lighting"),
    ]),
    "Rendering": dict(subs=[
      S("Rasterisation", CG + "25-how-rendering-works#Rasterisation — loop over geometry", "Rasterisation goes through each triangle and fills the pixels it covers."),
      S("Ray tracing", CG + "25-how-rendering-works#Ray tracing — loop over pixels", "Ray tracing sends a ray through each pixel and finds what it hits."),
      S("The rendering equation", CG + "25-how-rendering-works#The rendering equation", "The light leaving a point is the light it gives off plus all the light it reflects from every direction."),
      S("The real-time pipeline", CG + "25-how-rendering-works#The real-time pipeline", "Games run vertex processing, rasterisation and pixel shading on the GPU many times a second."),
      S("The depth buffer (z-buffer)", CG + "24-visible-surface-detection#2. The depth-buffer (z-buffer) method", "The depth buffer keeps the nearest depth at each pixel, so only the closest surface is drawn.", True),
      S("Back-face detection", CG + "24-visible-surface-detection#3. Back-face detection", "Faces pointing away from the camera are skipped before drawing."),
    ], practice=[
      ("A depth buffer in the OpenGL convention", CGB + "A depth buffer in the OpenGL convention"),
    ]),
    "Texture mapping": dict(subs=[
      S("Texture mapping", CG + "31-textures-and-sampling#Texture mapping", "Texture coordinates on each vertex say which part of an image is painted onto the surface."),
      S("Sampling and aliasing", CG + "31-textures-and-sampling#Sampling and aliasing", "When a texture has more detail than the pixels can show, it shimmers unless it is filtered."),
      S("Texture filtering", CG + "31-textures-and-sampling#Texture filtering options", "Nearest, bilinear and trilinear filtering blend nearby texels in different amounts."),
      S("Mipmaps", CG + "31-textures-and-sampling#Mipmaps", "A mipmap stores the texture at half, quarter and smaller sizes, and the right size is picked by distance."),
      S("Procedural texturing", CG + "31-textures-and-sampling#Procedural texturing", "A procedural texture is worked out by a formula instead of being stored as an image."),
    ], practice=[
      ("Mipmap levels", CGB + "Mipmap levels"),
    ]),
    "Polyhedral representations": dict(subs=[
      S("Polygon meshes", CG + "26-geometry-and-meshes#Meshes", "A polyhedron is stored as vertices, edges and faces."),
      S("Half-edge structures", CG + "26-geometry-and-meshes#Querying topology: half-edge structures", "A half-edge structure stores each edge twice, once per face, so neighbours can be found quickly."),
      S("Mesh processing", CG + "26-geometry-and-meshes#Mesh processing", "Meshes are smoothed, simplified and repaired before use."),
    ]),
    "3D solid modelling and design": dict(subs=_solid),
    "Numerical simulation in engineering design": dict(subs=_sim),
    "Visualisation and simulation of engineering systems": dict(subs=_comsol, past=_comsol_past),
    "COMSOL Multiphysics": dict(subs=_comsol, past=_comsol_past),
  },
  "SSG 523": {
    "Solid modelling": dict(subs=_solid),
    "Finite element analysis of 1D, 2D and 3D structures": dict(subs=[
      S("Why numerical methods", CM + "19-computational-methods-and-fem#Why numerical methods", "Real shapes and loads are too complicated to solve by hand, so the equations are solved approximately on a computer."),
      S("The finite element method", CM + "19-computational-methods-and-fem#The finite element method", "FEM splits a body into small elements, writes simple equations for each and solves them all together."),
      S("Elements", CM + "19-computational-methods-and-fem#Elements", "Bars, beams, shells and solids are element types, each suited to a different shape."),
      S("Verification and validation", CM + "19-computational-methods-and-fem#Verification and validation", "Verification checks the equations are solved right; validation checks they are the right equations."),
      S("Where results go wrong", CM + "19-computational-methods-and-fem#Where results go wrong", "Bad meshes, wrong boundary conditions and singular corners are the usual causes of wrong answers."),
    ]),
    "Finite element analysis of fluids": dict(subs=[
      S("The Navier–Stokes equations", CM + "17-viscous-fluids-and-navier-stokes#The Navier–Stokes equations", "The Navier–Stokes equations are Newton's second law for a flowing fluid."),
      S("The Reynolds number", CM + "17-viscous-fluids-and-navier-stokes#The Reynolds number", "The Reynolds number compares inertia with viscosity and tells you whether flow is smooth or turbulent."),
      S("Boundary layers", CM + "17-viscous-fluids-and-navier-stokes#Boundary layers", "Near a wall the fluid slows to zero, in a thin layer where most of the friction happens."),
      S("Computational fluid dynamics", CM + "17-viscous-fluids-and-navier-stokes#Computational fluid dynamics", "CFD solves the flow equations on a mesh, the fluid version of finite element analysis."),
    ]),
    "Using finite element software": dict(subs=_comsol, past=_comsol_past),
  },
  "SSG 529": {
    "Animation": dict(subs=[
      S("Keyframe animation", CG + "34-animation-and-simulation#Keyframe animation", "The animator sets key poses and the computer fills in the frames between them."),
      S("Skeletal animation", CG + "34-animation-and-simulation#Skeletal animation", "A character's mesh is attached to a skeleton of bones, and moving the bones moves the skin."),
      S("Blend trees, state machines and IK", CG + "34-animation-and-simulation#Blend trees, state machines and IK", "Games mix animations and use inverse kinematics to place hands and feet exactly."),
      S("Rigid body physics", CG + "34-animation-and-simulation#Rigid body physics", "Objects that don't bend are moved by forces each frame, using Newton's laws."),
      S("Collision detection", CG + "34-animation-and-simulation#Collision detection", "The simulation finds which objects touch, quickly ruling out pairs that are far apart."),
      S("Particles", CG + "34-animation-and-simulation#Particles", "Smoke, fire and sparks are many small points moved by simple rules."),
    ]),
  },
})

PAPERS.update({
  "SSG 511": [
    ("Mock Exam 1: the real 2025/26 paper", "old-unilag-systems-engineering/500l/ssg-511-mock-exam-1"),
    ("Mock Exam 2: the real 2024/25 paper", "old-unilag-systems-engineering/500l/ssg-511-mock-exam-2"),
    ("Mock Exam 3: the real 2023/24 paper", "old-unilag-systems-engineering/500l/ssg-511-mock-exam-3"),
    ("Mock Exam 4", "old-unilag-systems-engineering/500l/ssg-511-mock-exam-4"), ("Mock Exam 5", "old-unilag-systems-engineering/500l/ssg-511-mock-exam-5"),
    ("The SSG 511 question bank: exam, assignments and supplementary questions", "computer-graphics/37-ssg-511-question-bank"),
    ("Checkpoint 1: screens and lines", "computer-graphics/checkpoint-1"),
    ("Checkpoint 2: circles, clipping, vectors and transformations", "computer-graphics/checkpoint-2"),
    ("Checkpoint 3: curves and visible surfaces", "computer-graphics/checkpoint-3"),
  ],
})


PS = "planning-and-scheduling/"
PSB = "planning-and-scheduling/ssg-513-question-bank#"
MX = "mechatronics/"
SIM = "systems-simulation/"
SIB = "systems-simulation/ssg-517-question-bank#"

_network = [
  S("Activity on node and activity on arrow", PS + "09-network-diagrams-2#AOA and AON side by side", "AON draws each activity as a box; AOA draws it as an arrow between two events.", True),
  S("Dummy activities", PS + "10-network-diagrams-3#What a dummy activity is", "A dummy is a zero-time arrow in an AOA diagram, used to keep activities apart or to show a dependency.", False),
]
_charts = [
  S("The bar (Gantt) chart", PS + "35-bar-charts-line-of-balance-and-time-location-charts#The bar chart (Gantt chart)", "A bar chart draws each activity as a bar along a time line."),
  S("What a bar chart is good and bad at", PS + "35-bar-charts-line-of-balance-and-time-location-charts#What a bar chart is good and bad at", "It is easy to read, but it hides which activities depend on which."),
  S("Line of balance", PS + "35-bar-charts-line-of-balance-and-time-location-charts#Line of balance", "Line of balance plots repeated units, such as floors of a building, against time, one line per crew."),
  S("Time-location charts", PS + "35-bar-charts-line-of-balance-and-time-location-charts#Time-location charts", "A time-location chart plots where along a road or pipeline the work is, against time."),
  S("Which chart for which project", PS + "35-bar-charts-line-of-balance-and-time-location-charts#Which chart for which project?", "Bar charts suit most projects, line of balance repeated units, and time-location charts long linear jobs."),
]
_ev = [
  S("The three measures", PS + "39-earned-value#The three measures", "Planned value, earned value and actual cost say what should be done, what is done, and what it cost."),
  S("The two variances", PS + "39-earned-value#The two variances", "Schedule variance is $SV = EV - PV$ and cost variance is $CV = EV - AC$; a negative one means behind or over budget."),
  S("The two indices", PS + "39-earned-value#The two indices", "$SPI = \\dfrac{EV}{PV}$ and $CPI = \\dfrac{EV}{AC}$; below 1 means behind schedule or over budget."),
  S("Reading all four together", PS + "39-earned-value#Reading all four together", "The variances and indices together tell you how a project is really doing."),
]
_ms = [
  S("The master schedule", PS + "36-the-master-schedule#What the master schedule is", "The master schedule is the main plan every other schedule and report is drawn from."),
  S("The schedules that come out of it", PS + "36-the-master-schedule#The schedules that come out of it", "Resource, cost and procurement schedules are all produced from the master schedule."),
  S("Scheduling software", PS + "36-the-master-schedule#Scheduling software", "Tools like MS Project draw the network, compute the critical path and print the reports."),
]
_p = lambda yr, what: (f"{yr} {what}", PSB + (f"{yr} paper" if yr != "2020/21" else "2020/21 marking scheme"))

SUBTOPICS.update({
  "SSG 513": {
    "Project definition": dict(subs=[
      S("What a project is", PS + "01-what-a-project-is#What a project is", "A project is temporary work with a start and an end, done to create something unique.", True),
      S("The characteristics of a project", PS + "01-what-a-project-is#The nine characteristics of a project", "A project has a clear goal, a set time, limited resources and a unique result, among others.", True),
      S("The triple constraint", PS + "03-the-triple-constraint#What the triple constraint is", "Scope, time and cost are tied together: change one and another has to move.", True),
      S("The five process groups", PS + "04-pmbok-1#The five process groups", "Initiating, planning, executing, monitoring and controlling, and closing.", True),
      S("The ten knowledge areas", PS + "05-pmbok-2#The ten knowledge areas, 1 to 5", "PMBOK splits project management into ten areas, such as scope, schedule, cost and risk.", True),
      S("Rolling wave planning and reserves", PS + "07-rolling-wave-planning-and-reserves#What rolling wave planning is", "Plan the near work in detail and the far work roughly; keep contingency and management reserves for surprises.", True),
    ], past=[
      _p("2019/20", "Q4: ten knowledge areas, five characteristics of a project"),
      _p("2023/24", "Q3: rolling wave planning and reserves; Q4: process groups, characteristics"),
      _p("2024/25", "Q1(a): the triple constraint; Q2: characteristics and process groups"),
    ]),
    "Work breakdown structure": dict(subs=[
      S("What a WBS is", PS + "06-work-breakdown-structure#What a work breakdown structure is", "A work breakdown structure splits the whole project into smaller and smaller pieces of work.", True),
      S("What each level does", PS + "06-work-breakdown-structure#What each level of the tree does", "The top is the project, the middle levels group the work, and the bottom holds work packages.", True),
      S("The WBS dictionary", PS + "06-work-breakdown-structure#The WBS dictionary", "The dictionary describes each work package: what it is, who does it and what it costs."),
      S("Why estimating at the bottom works", PS + "06-work-breakdown-structure#Why estimating at the bottom works", "Small pieces are easier to estimate, and their totals add up to the project."),
    ], past=[_p("2019/20", "Q3(a): explain the WBS"), _p("2024/25", "Q3(a): network terms and the WBS")]),
    "Scheduling and control models": dict(subs=_network + [
      S("Types of dependency", PS + "11-types-of-dependency#The four side by side", "Mandatory, discretionary, external and internal dependencies say why one activity must wait for another.", True),
      S("Precedence relationships", PS + "12-precedence-relationships-1#The four relationships", "Finish-to-start, start-to-start, finish-to-finish and start-to-finish, with leads and lags.", True),
      S("CPM: the forward pass", PS + "14-critical-path-method-1#The two earliest times", "The forward pass works out each activity's earliest start and finish.", True),
      S("CPM: the backward pass, float and the critical path", PS + "15-critical-path-method-2#The critical path", "The backward pass gives the latest times; activities with zero float form the critical path.", True),
      S("Laying out a CPM exam answer", PS + "18-critical-path-method-5#CPM on one page", "Draw the network, list the paths, do both passes in one table, then state and check the answer.", True),
      S("PERT: the three-point estimate", PS + "19-pert-1#The three estimates", "Optimistic, most likely and pessimistic times give the expected time $\\dfrac{a + 4m + b}{6}$.", True),
      S("PERT: probability of finishing", PS + "20-pert-2#PERT on one page", "Add the critical path's variances, then use the normal table to find the chance of meeting a deadline.", True),
      S("PERT when several paths matter", PS + "21-pert-3#Every path on its own", "Near-critical paths can also run late, so each path's chance is worked out and multiplied.", True),
      S("CPM and PERT compared", PS + "23-cpm-and-pert-compared#The five differences", "CPM uses one fixed time per activity; PERT uses three estimates and probabilities.", True),
    ], past=[
      ("2020/21 Q1: CPM and crashing", PSB + "Question 1: CPM and crashing"),
      ("2020/21 Q2: PERT, power plant", PSB + "Question 2: PERT, power plant"),
      ("2020/21 Q3: precedence relationships", PSB + "Question 3: precedence relationships"),
      _p("2019/20", "Q2(b): types of dependency; Q3(b): the Laralek network; Q5: three-point estimate and PERT"),
      _p("2023/24", "Q2(b): types of dependency; Q5: three-point estimate and cost PERT"),
      _p("2024/25", "Q1(b): CPM against PERT; Q3(b): e-library PERT; Q4: three-point estimate and a software CPM"),
    ]),
    "Activity on arrow (AOA)": dict(subs=_network + [
      S("CPM on an arrow diagram", PS + "16-critical-path-method-3#CPM on arrow diagrams, on one page", "On an arrow diagram the passes are done on events, and the activities' times are read off them.", True),
    ]),
    "Activity on node (AON)": dict(subs=_network + [
      S("CPM on a node diagram", PS + "14-critical-path-method-1#The forward pass on the diagram", "On a node diagram each box carries its own earliest and latest times.", True),
    ], past=[_p("2019/20", "Q3(b): the Laralek project as AON")]),
    "Bar charts": dict(subs=_charts),
    "Line of balance": dict(subs=_charts),
    "Time and location charts": dict(subs=_charts),
    "Allocation of resources": dict(subs=[
      S("Resource allocation, loading and scheduling", PS + "27-resources-1#Four short notes", "Short notes on the resource terms the papers ask for again and again.", True),
      S("Workload", PS + "27-resources-1#Workload: a worked example", "Workload is the hours each person or machine is busy, added up day by day.", True),
      S("Time-constrained or resource-constrained", PS + "28-resources-2#Time-constrained or resource-constrained?", "Either the finish date is fixed and resources flex, or the resources are fixed and the finish date moves.", True),
      S("Smoothing and levelling", PS + "29-smoothing-and-levelling#What smoothing and levelling are", "Smoothing evens out resource use within the float; levelling delays work when there isn't enough."),
      S("Priority rules: RAF and SAF", PS + "30-priority-rules-1#RAF: the resource allocation factor", "Priority rules decide which waiting activity gets scarce resources first.", True),
      S("Scaled factors and CAF", PS + "31-priority-rules-2#Priority rules on one page", "Scaling puts RAF and SAF on the same range so they can be combined into CAF.", True),
      S("Brooks' algorithm", PS + "32-brooks-algorithm-1#Brooks' algorithm on one page", "Brooks' algorithm schedules day by day, starting the highest-priority activities that resources allow.", True),
    ], past=[
      ("2019/20 Q1: resource-constrained scheduling", PSB + "Question 1 (40 marks): resource-constrained scheduling"),
      ("2020/21 Q4: resource-constrained scheduling", PSB + "Question 4: resource-constrained scheduling"),
      _p("2019/20", "Q2(a): resource short notes"),
      _p("2023/24", "Q1(a): resource-constraining; Q2(a): resource short notes"),
      _p("2024/25", "Q5: resource short notes and workload"),
    ]),
    "Optimal schedules": dict(subs=[
      S("What crashing is", PS + "24-crashing-1#What crashing is", "Crashing spends extra money to shorten activities so the project finishes sooner.", True),
      S("The cost slope", PS + "24-crashing-1#The cost slope", "The cost slope is the extra cost per day saved: crash cost minus normal cost, over time saved.", True),
      S("Why total cost is U-shaped", PS + "24-crashing-1#Why total cost is U-shaped", "Direct costs rise as you crash while indirect costs fall, so there is a cheapest duration.", True),
      S("The crashing steps", PS + "25-crashing-2#Crashing on one page", "Crash the cheapest critical activity one day at a time, checking the critical path after each day.", True),
    ], past=[("2020/21 Q1: CPM and crashing", PSB + "Question 1: CPM and crashing"), _p("2023/24", "Q1(b): crashing a software project")]),
    "Documentation and reporting": dict(subs=_ms),
    "Time and cost control": dict(subs=_ev),
    "Progress monitoring and evaluation": dict(subs=_ev),
    "Computer applications": dict(subs=_ms),
  },
  "SSG 515": {
    "Numerical methods for inverse kinematics of manipulators": dict(subs=[
      S("The Jacobian", MX + "31-numerical-inverse-kinematics#The Jacobian", "The Jacobian links small joint movements to small movements of the hand.", True),
      S("When the Jacobian is singular", MX + "31-numerical-inverse-kinematics#When the Jacobian is singular", "At some poses the Jacobian can't be inverted and the arm loses a direction of movement.", True),
      S("Newton–Raphson", MX + "31-numerical-inverse-kinematics#Method 1: Newton–Raphson", "Newton–Raphson corrects the joint angles with the inverse Jacobian until the hand reaches the target.", True),
      S("Jacobian transpose, pseudoinverse and damped least squares", MX + "31-numerical-inverse-kinematics#The four methods side by side", "Three other ways to make each correction, safer near singular poses.", True),
      S("Check reachability first", MX + "31-numerical-inverse-kinematics#Exam Q5: check reachability first", "Before iterating, check the target is within the arm's reach.", True),
    ], past=[
      ("Exam Q5, iteration 1 (worked in the lesson)", MX + "31-numerical-inverse-kinematics#Exam Q5: iteration 1"),
    ]),
    "Handling redundancy": dict(subs=[
      S("Redundancy and its degree", MX + "32-redundancy-and-singularities#Redundancy and its degree", "A redundant arm has more joints than the task needs, so it can reach a point in many ways."),
      S("The benefits of redundancy", MX + "32-redundancy-and-singularities#The six benefits of redundancy", "Spare joints let the arm avoid obstacles, limits and singular poses."),
      S("Null-space projection", MX + "32-redundancy-and-singularities#Strategy 2: null-space projection", "Extra joint motion that doesn't move the hand is used for a second goal."),
    ], past=[("The tutorial questions (worked in the lesson)", MX + "32-redundancy-and-singularities#The tutorial questions")]),
    "Handling singularities": dict(subs=[
      S("The singularity condition", MX + "32-redundancy-and-singularities#The singularity condition", "A pose is singular when the Jacobian's determinant is zero."),
      S("The four types of singularity", MX + "32-redundancy-and-singularities#The four types of singularity", "Wrist, arm, base and elbow singularities each remove a direction the hand can move in."),
      S("Manipulability", MX + "32-redundancy-and-singularities#Measuring how close you are: manipulability", "Manipulability is a number that shrinks to zero as the arm nears a singular pose."),
      S("Singularity avoidance", MX + "32-redundancy-and-singularities#Strategy 3: singularity avoidance", "Plan the motion to keep manipulability above a safe level."),
    ], past=[("The tutorial questions (worked in the lesson)", MX + "32-redundancy-and-singularities#The tutorial questions")]),
    "Kinematics of parallel manipulators": dict(subs=[
      S("Serial against parallel", MX + "34-parallel-manipulators#What changes from serial to parallel", "A parallel robot holds its platform with several legs at once, so it is stiffer but has a smaller workspace."),
      S("Forward and inverse kinematics, leg by leg", MX + "34-parallel-manipulators#Inverse kinematics, leg by leg", "For a parallel robot, inverse kinematics is the easy direction: each leg is worked out on its own.", True),
      S("The Jacobian of the legs", MX + "34-parallel-manipulators#The Jacobian of the legs", "Each column says how fast a leg tip moves when only that leg's joint turns.", True),
      S("Joint velocities", MX + "34-parallel-manipulators#Joint velocities: the minimum-norm solution", "The joint speeds for a wanted platform velocity, using the smallest-size solution.", True),
    ], past=[
      ("Exam Q4: the Jacobian and its health (worked in the lesson)", MX + "34-parallel-manipulators#Exam Q4: the Jacobian and its health"),
      ("Exam Q4: the joint velocities (worked in the lesson)", MX + "34-parallel-manipulators#Exam Q4: the joint velocities"),
    ]),
    "Dynamics of parallel manipulators": dict(subs=[
      S("The Newton–Euler method", MX + "35-robot-dynamics#The Newton–Euler method", "Newton–Euler writes force and torque balances link by link."),
      S("The Lagrangian method", MX + "35-robot-dynamics#The Lagrangian method", "Lagrange gets the equations of motion from the kinetic and potential energy."),
      S("The state-space form", MX + "35-robot-dynamics#The state-space form", "The equations are rewritten as first-order ones so they can be simulated and controlled."),
      S("Torques to hold a load", MX + "35-robot-dynamics#Torques to hold a load: τ = JᵀF", "The joint torques needed to hold a force at the hand are the Jacobian transpose times that force."),
    ]),
    "Manipulator performance evaluation": dict(subs=[
      S("Workspace bounds", MX + "33-manipulator-performance-evaluation#Workspace bounds", "The workspace is every point the hand can reach."),
      S("Joint performance index", MX + "33-manipulator-performance-evaluation#Joint performance index", "A number that says how far the joints are from their limits."),
      S("Manipulability at a pose", MX + "33-manipulator-performance-evaluation#Manipulability at a pose", "How freely the hand can move in every direction at one pose."),
    ]),
    "Manipulator optimisation": dict(subs=[
      S("Using the indices to improve a design", MX + "33-manipulator-performance-evaluation#Using the indices to improve a design", "Link lengths and joint limits are changed to raise the performance indices."),
      S("A task-based index", MX + "33-manipulator-performance-evaluation#A task-based index and error propagation", "Scoring a design on the poses a real task needs, and how joint errors spread to the hand."),
    ]),
    "Multi-fingered hand grasping": dict(subs=[
      S("Friction", MX + "36-multi-fingered-grasping#Friction: why squeezing holds things up", "Squeezing creates friction, which is what stops a held object from sliding out."),
      S("Equilibrium of the grasped object", MX + "36-multi-fingered-grasping#Equilibrium of the grasped object", "The finger forces and the object's weight must balance."),
      S("Force closure and form closure", MX + "36-multi-fingered-grasping#Force closure and form closure", "Form closure traps the object by shape; force closure holds it by friction and squeezing."),
    ], past=[("Tutorial Q1: three fingers, torque test (worked in the lesson)", MX + "36-multi-fingered-grasping#Tutorial Q1: three fingers, torque test")]),
    "Multi-fingered manipulation": dict(subs=[
      S("Grasp quality", MX + "36-multi-fingered-grasping#Tutorials Q4 and Q5: grasp quality", "Simple measures of how secure a grasp is."),
      S("Dexterity", MX + "36-multi-fingered-grasping#Dexterity: finger placement and force distribution", "Where the fingers go and how the force is shared decide how well the hand can move the object."),
    ]),
    "Robot compliant motion": dict(subs=[
      S("Compliance", MX + "37-compliant-motion-and-obstacle-avoidance#Compliance: a robot that gives", "A compliant robot gives a little when it touches something, instead of pushing at full force."),
    ]),
    "Robot constrained motion": dict(subs=[
      S("Check the reach first", MX + "37-compliant-motion-and-obstacle-avoidance#Constrained motion: check the reach first", "Before planning, check the target is reachable within the joint limits."),
      S("Constrained optimisation", MX + "37-compliant-motion-and-obstacle-avoidance#Constrained optimisation for joint and workspace limits", "The motion is chosen as the best one that keeps every joint and position within its limits."),
    ]),
    "Obstacle avoidance": dict(subs=[
      S("Potential fields", MX + "37-compliant-motion-and-obstacle-avoidance#Step 2: potential fields", "The goal pulls the robot and obstacles push it away, like charges."),
      S("The local-minimum trap", MX + "37-compliant-motion-and-obstacle-avoidance#The local-minimum trap", "The pulls and pushes can cancel out and leave the robot stuck short of the goal."),
    ], past=[("Tutorial 6 Q3: a robot inside the obstacle zone (worked in the lesson)", MX + "37-compliant-motion-and-obstacle-avoidance#T_6 Q3: a robot inside the obstacle zone")]),
  },
  "SSG 517": {
    "Discrete event simulation": dict(subs=[
      S("The four building blocks", SIM + "11-discrete-event-simulation#What discrete-event simulation is", "Events, state variables, the clock and the event list make up a discrete-event model."),
      S("How the clock moves", SIM + "11-discrete-event-simulation#How the clock moves", "The clock jumps straight from one event to the next, skipping the time in between."),
      S("A one-teller bank by hand", SIM + "11-discrete-event-simulation#Worked example 1: a one-teller bank, by hand", "Arrivals and service times stepped through in a table, event by event."),
    ]),
    "Simulating production systems": dict(subs=[
      S("The eight steps of model building", SIM + "27-model-building-1#The eight steps", "From defining the problem through building, checking and using the model.", True),
      S("The production control case", SIM + "28-model-building-2#What the production control case is", "A worked factory model: its data, logic and the questions it answers.", True),
      S("Collecting data well", SIM + "28-model-building-2#Collecting data well", "Data for the model comes from records, timing studies and the people who do the work.", True),
    ], past=[
      ("2025/26 Q1: a manufacturing system", SIB + "Question 1: a manufacturing system"),
      ("2025/26 Q5: developing a smart microgrid model", SIB + "Question 5: developing a smart microgrid model"),
      ("2024/25 Q5: a fleet of warehouse robots", SIB + "2024/25 Question 5: a fleet of warehouse robots"),
    ], practice=[
      ("SSG 418 Q1: a car assembly line", SIB + "Q1 (repeated as Q8): a car assembly line"),
    ]),
    "Simulating service systems": dict(subs=[
      S("What a queueing system is", SIM + "12-queueing-systems-1#What a queueing system is", "Customers arrive, wait in a line and are served, and the model tracks the waiting.", True),
      S("The seven characteristics", SIM + "12-queueing-systems-1#The seven characteristics: timing and the line", "Calling population, capacity, arrivals, service time, inter-arrival time, queue behaviour and queue discipline describe any queue."),
      S("Queue discipline", SIM + "13-queueing-systems-2#Queue discipline", "The rule for who is served next: first come first served, last in first out, or priority."),
      S("Kendall's notation", SIM + "13-queueing-systems-2#Kendall's notation", "A short code such as M/M/1 says how arrivals and service behave and how many servers there are.", True),
    ], practice=[
      ("SSG 418 Q2: a bank branch with long queues", SIB + "Q2: a bank branch with long queues"),
      ("SSG 418 Q3: a traffic intersection with lights", SIB + "Q3: a traffic intersection with lights"),
      ("SSG 418 Q5: hospital ICU beds", SIB + "Q5: hospital ICU beds"),
    ]),
    "Principles of simulation languages": dict(subs=[
      S("What GPSS/H is", SIM + "25-gpss-1#What GPSS/H is", "GPSS/H is a simulation language where transactions flow through blocks."),
      S("Facility and storage", SIM + "25-gpss-1#Facility and storage", "A facility serves one at a time; a storage holds several at once."),
      S("The main blocks", SIM + "25-gpss-1#The main blocks", "GENERATE, QUEUE, SEIZE, ADVANCE, RELEASE and TERMINATE build most models."),
    ]),
    "GPSS/H": dict(subs=[
      S("The heart of a single-server queue", SIM + "25-gpss-1#Worked example 2: one casting through the heart of the queue", "The block sequence every single-server queue in GPSS/H is built on."),
      S("The castings and drill model", SIM + "26-gpss-2#Worked example 1: the castings and the drill", "A first full GPSS/H model and how to read its report."),
      S("A telephone system model", SIM + "26-gpss-2#Worked example 2: a simple telephone system", "A second model with calls that can be blocked."),
    ]),
    "Arena": dict(subs=[
      S("Flowchart and data modules", SIM + "37-arena-1#The main modules", "Arena models are drawn from flowchart modules and filled in with data modules."),
      S("The event calendar and entity states", SIM + "38-arena-2#The five entity states", "Arena tracks each entity as active, ready, time-delayed, condition-delayed or dormant."),
      S("The bank model", SIM + "39-arena-3#Worked example 1: building the bank in seven steps", "A bank queue built in Arena, then checked against queueing theory.", True),
      S("Branching and balking", SIM + "40-arena-4#Modelling balking", "Customers who see a long queue and leave are modelled with a decide module."),
    ], past=[("2025/26 Q6: a bank queue in Arena", SIB + "Question 6: a bank queue in Arena")]),
    "Model validation": dict(subs=[
      S("Verification and validation", SIM + "33-verification-and-validation-1#Verification and validation compared", "Verification asks if the model was built right; validation asks if the right model was built.", True),
      S("Verification techniques", SIM + "33-verification-and-validation-1#Verification techniques", "Tracing, stepping through and checking against hand calculations.", True),
      S("The validation methods", SIM + "34-verification-and-validation-2#The validation methods", "Face validity, testing assumptions and comparing outputs with the real system.", True),
      S("Calibration", SIM + "34-verification-and-validation-2#Calibration", "Adjusting the model until its outputs match the real system's.", True),
      S("The limits of validation", SIM + "35-verification-and-validation-3#Credibility costs money", "No model is fully valid; more confidence costs more time and money.", True),
    ], past=[
      ("2025/26 Q2: credibility of a logistics model", SIB + "Question 2: credibility of a logistics model"),
      ("2024/25 Q4: credibility of a supply chain model", SIB + "2024/25 Question 4: credibility of a supply chain model"),
    ]),
    "Analysis of simulation input data": dict(subs=[
      S("The four steps of input analysis", SIM + "29-input-analysis-1#The four steps", "Collect the data, pick a distribution, estimate its parameters and test the fit.", True),
      S("Choosing a distribution", SIM + "30-input-analysis-2#Worked example 2: matching data to a distribution", "The shape of the data and how it arises suggest which distribution to try.", True),
      S("The four challenges", SIM + "31-input-analysis-3#What the four challenges are", "Little data, odd distributions, data that changes over time, and correlated data.", True),
      S("Collecting and preparing data", SIM + "32-collecting-and-preparing-data#The preprocessing framework", "Where data comes from, what goes wrong with it, and how to clean it before use.", True),
    ], past=[
      ("2025/26 Q3: input modelling for urban traffic", SIB + "Question 3: input modelling for urban traffic"),
      ("2025/26 Q4: data challenges in a hospital model", SIB + "Question 4: data challenges in a hospital model"),
      ("2024/25 Q1: data for an emergency department", SIB + "2024/25 Question 1: data for an emergency department"),
      ("2024/25 Q2: customer arrivals at a bank", SIB + "2024/25 Question 2: customer arrivals at a bank"),
      ("2024/25 Q3: fitting distributions for a call center", SIB + "2024/25 Question 3: fitting distributions for a call center"),
    ], practice=[("SSG 418 Q4: delivery times under uncertain weather", SIB + "Q4: delivery times under uncertain weather")]),
    "Analysis of simulation output data": dict(subs=[
      S("Replications", SIM + "36-output-analysis#Replications", "A model is run many times with different random numbers, because one run proves little."),
      S("Confidence intervals", SIM + "36-output-analysis#Worked example 2: a confidence interval from ten replications", "A range that very likely holds the true average, worked from the replications."),
      S("How long to run", SIM + "36-output-analysis#How long to run", "Warm-up is thrown away and the run made long enough for steady results."),
    ], practice=[("SSG 418 Q6: core concepts", SIB + "Q6: core concepts")]),
  },
})

PAPERS.update({
  "SSG 513": [("2019/20 paper", PSB + "2019/20 paper"), ("2020/21 marking scheme", PSB + "2020/21 marking scheme"),
              ("2023/24 paper", PSB + "2023/24 paper"), ("2024/25 paper", PSB + "2024/25 paper"), ("2025/26 paper", PSB + "2025/26 paper"),
              ("Class exercises and assignments", PSB + "Class exercises and assignments")],
  "SSG 517": [("The SSG 517 2025/26 paper", SIB + "SSG 517, 2025/26 paper"), ("The 2024/25 paper", SIB + "SSG 517, 2024/25 paper"),
              ("SSG 418 practice questions", SIB + "SSG 418 practice questions"), ("Likely questions beyond these papers", SIB + "Likely questions beyond these papers")],
})


CT = "control-theory/"
EDB = "engineering-design-and-prototyping/ssg-532-question-bank#"
EE = "engineering-economics/"
_lin = [
  S("Linearising around an equilibrium", CT + "91-phase-plane-5#What linearising around an equilibrium means", "Near an equilibrium a non-linear system behaves almost like a linear one, found from the Jacobian."),
  S("The Jacobian", CT + "91-phase-plane-5#The Jacobian", "The Jacobian is the matrix of partial derivatives, evaluated at the equilibrium."),
  S("The pendulum's two equilibria", CT + "91-phase-plane-5#The pendulum's two equilibria", "Hanging down is a stable centre or focus; standing up is a saddle."),
  S("When linearisation fails", CT + "91-phase-plane-5#When linearisation fails: the centre", "If the linear part is a centre, the non-linear terms decide, so Lyapunov's first method gives no answer."),
]
_513 = lambda t: SUBTOPICS["SSG 513"][t]["subs"]

SUBTOPICS.update({
  "SSG 531": {
    "The phase plane portrait": dict(subs=[
      S("Why use the phase plane", CT + "87-phase-plane-1#Why use the phase plane", "Plotting position against velocity shows every possible motion of a second-order system in one picture."),
      S("The vector field", CT + "87-phase-plane-1#The vector field", "An arrow at each point shows which way the state moves from there."),
      S("The isocline method", CT + "87-phase-plane-1#The isocline method", "Isoclines are curves where the trajectories all have the same slope, used to sketch the portrait by hand."),
      S("The six linear portraits", CT + "89-phase-plane-3#The six portraits", "The eigenvalues decide whether an equilibrium is a node, saddle, focus or centre, stable or unstable."),
    ] + _lin),
    "Linearisation of non-linear second-order systems (Lyapunov's first method)": dict(subs=_lin + [
      S("The indirect method in full", CT + "105-lyapunov-stability-7#What the indirect method says, in full", "Lyapunov's first method: the linearised system's eigenvalues decide local stability, unless one has zero real part."),
    ]),
    "Limit cycles": dict(subs=[
      S("What a limit cycle is", CT + "93-limit-cycles-1#What a limit cycle is", "A limit cycle is an isolated closed path that nearby trajectories spiral toward or away from."),
      S("The three types", CT + "93-limit-cycles-1#Limit cycles and their three types", "Stable, unstable and semi-stable limit cycles."),
      S("Divergence", CT + "95-limit-cycles-3#Divergence: is the flow spreading or squeezing?", "A number at each point that says whether the flow spreads out or squeezes together."),
      S("Bendixson's criterion", CT + "95-limit-cycles-3#Bendixson's criterion: no limit cycles", "If the divergence keeps one sign in a region, there is no limit cycle there."),
      S("Poincaré–Bendixson", CT + "95-limit-cycles-3#Poincaré–Bendixson: a limit cycle exists", "A region that trajectories can't leave and that has no equilibrium must hold a limit cycle."),
      S("The index theorem", CT + "95-limit-cycles-3#The index theorem", "Any limit cycle must circle equilibria whose indices add up to +1."),
    ]),
    "Gradient system decomposition": dict(subs=[
      S("What it is", CT + "107-gradient-system-decomposition#What gradient system decomposition is", "Splitting a system into a part that runs downhill on a potential and a remainder."),
      S("The Lyapunov equation", CT + "105-lyapunov-stability-7#What the Lyapunov equation is", "$A^T P + P A = -Q$ gives a Lyapunov function for a linear system."),
      S("Gradient systems", CT + "105-lyapunov-stability-7#Gradient systems and gradient descent", "A gradient system always moves downhill on a function, which then serves as its Lyapunov function."),
    ]),
  },
  "SSG 532": {
    "A holistic view of engineering design": dict(subs=[
      S("What design and prototyping are", ED + "01-introduction-to-engineering-design-and-prototyping#What engineering design and prototyping are", "Design decides what to build and how; prototyping builds early versions to test the ideas.", True),
      S("Importance", ED + "01-introduction-to-engineering-design-and-prototyping#Importance", "Good design and prototyping catch problems early, when they are cheap to fix.", True),
      S("Challenges", ED + "01-introduction-to-engineering-design-and-prototyping#Challenges", "Unclear needs, cost, time and changing requirements make design hard.", True),
      S("Why design is complex", ED + "01-introduction-to-engineering-design-and-prototyping#Why design and prototyping are complex", "Many people, many constraints and many trade-offs pull the design in different directions.", True),
    ], past=[("Question 2(a): importance and challenges", EDB + "Question 2"), ("Question 3(a): why design is complex", EDB + "Question 3")]),
    "Conceiving a design": dict(subs=[
      S("Brainstorming and morphological analysis", ED + "08-concept-generation-1#2. Morphological analysis", "Brainstorming produces many ideas fast; a morphological chart combines options for each function."),
      S("TRIZ", ED + "08-concept-generation-1#3. TRIZ", "TRIZ solves design contradictions with 40 standard inventive principles."),
      S("Solving a contradiction with TRIZ", ED + "08-concept-generation-1#Solving a contradiction from start to finish", "Four steps from a contradiction to a design that is good on both sides.", True),
      S("SCAMPER", ED + "09-concept-generation-2#What SCAMPER is", "Substitute, Combine, Adapt, Modify, Put to another use, Eliminate, Reverse: seven prompts for improving a design.", True),
      S("Applying SCAMPER step by step", ED + "09-concept-generation-2#Applying SCAMPER: the systematic steps", "How to run SCAMPER on a real product, shown on a backpack.", True),
      S("Biomimicry, analogy and collective intelligence", ED + "10-concept-generation-3#What these three techniques are", "Borrowing from nature, from other fields, and from many people at once."),
    ], past=[("Question 1: problem definition and SCAMPER", EDB + "Question 1"), ("Question 2(b): a guide to applying SCAMPER", EDB + "Question 2")]),
    "Designing a system component": dict(subs=[
      S("The seven phases", ED + "02-the-design-process#The seven phases", "Problem definition, concept generation, concept selection, concept refinement, detailed design, prototyping, and testing and evaluation.", True),
      S("Inputs, outputs and decisions", ED + "02-the-design-process#Inputs, outputs and decisions: phases 1 to 4", "What goes into each phase, what comes out, and what is decided there.", True),
      S("The process is a loop", ED + "02-the-design-process#The process is a loop, not a line", "Designers go back to earlier phases whenever a test or a review shows a problem."),
    ], past=[("Question 4(a): the phases of the design process", EDB + "Question 4")]),
    "Manufacturing": dict(subs=[
      S("Tooling cost and cost per part", ED + "34-manufacturing-processes#Tooling cost and cost per part", "Some processes need expensive tools but make each part cheaply; others are the reverse.", True),
      S("The main processes", ED + "34-manufacturing-processes#Comparing the processes", "Injection moulding, casting, forging, extrusion and sheet metal forming compared.", True),
      S("The break-even quantity", ED + "34-manufacturing-processes#The break-even quantity", "The number of parts at which two processes cost the same in total."),
    ], past=[("Question 6: materials, DFMA and a bicycle frame", EDB + "Question 6")]),
    "Testing": dict(subs=[
      S("Low- and high-fidelity prototypes", ED + "27-prototyping-and-testing-protocols#Low-fidelity and high-fidelity prototypes", "Rough prototypes test ideas cheaply; close-to-real ones test how the product will actually work."),
      S("What a testing protocol is", ED + "27-prototyping-and-testing-protocols#What a testing protocol is", "A protocol says which tests to run, what data to collect and what counts as a pass.", True),
      S("Performance and usability tests", ED + "27-prototyping-and-testing-protocols#Example protocol: usability tests", "Worked protocols for testing how well a product works and how easy it is to use.", True),
    ], past=[("Question 5: a testing protocol, FMEA and drawings", EDB + "Question 5")]),
    "Rapid prototyping": dict(subs=[
      S("Additive and subtractive manufacturing", ED + "28-rapid-prototyping#Additive versus subtractive", "Additive methods build a part layer by layer; subtractive methods cut it from a block."),
      S("Three 3D printing methods", ED + "28-rapid-prototyping#Three 3D printing methods", "FDM, SLA and SLS print with melted plastic, cured resin and fused powder."),
      S("Choosing a method", ED + "28-rapid-prototyping#Choosing a method", "Material, accuracy, speed and cost decide which method suits a prototype."),
    ]),
    "Hand sketching": dict(subs=[
      S("Sketching with SCAMPER", ED + "09-concept-generation-2#Example: improving an ordinary backpack", "Quick sketches of each SCAMPER idea, shown on a backpack."),
    ]),
    "CAD modelling": dict(subs=_solid),
    "CAE analysis": dict(subs=_sim),
    "Multi-objective design optimisation": dict(subs=[
      S("Which design beats which", ED + "22-multi-objective-design-optimisation#Which design beats which", "A design is dominated when another is at least as good on every goal and better on at least one."),
      S("The Pareto front", ED + "22-multi-objective-design-optimisation#Worked example 2: the front of six shelves", "The designs that no other design dominates, found by hand from a table."),
      S("Choosing with weights or limits", ED + "22-multi-objective-design-optimisation#Choosing one design, on one page", "Pick one design from the front by weighing the goals or by turning all but one into limits."),
    ]),
    "CAM programming": dict(subs=[
      S("From CAD model to finished part", ED + "29-cam-programming#From CAD model to finished part", "Set up the job, choose the tool and operations, simulate, post-process and cut."),
      S("Speeds, feeds and time", ED + "29-cam-programming#The cutting numbers, on one page", "Spindle speed, feed rate, number of passes and cutting time."),
      S("Reading G-code", ED + "29-cam-programming#Reading G-code", "What the common G and M commands tell the machine."),
      S("A whole program", ED + "29-cam-programming#Worked example 4: the whole program", "A complete program for a plate with one hole."),
    ]),
    "CNC machining": dict(subs=[
      S("CNC machining and laser cutting", ED + "28-rapid-prototyping#CNC machining and laser cutting", "A CNC machine cuts a part from a block by following a programmed tool path."),
      S("Prototypes versus production", ED + "28-rapid-prototyping#Prototypes versus production", "A method that is right for one prototype may be wrong for making thousands."),
    ]),
    "Design requirements and constraints": dict(subs=[
      S("Types of requirements", ED + "06-requirements-and-requirement-writing#Types of requirements: what it does and for whom", "Functional, performance, user or stakeholder requirements, and constraints, each shaping the design differently.", True),
      S("Why well-defined requirements matter", ED + "06-requirements-and-requirement-writing#Why well-defined requirements matter", "Clear requirements guide the design, reduce risk and make testing possible.", True),
      S("What makes a good requirement", ED + "06-requirements-and-requirement-writing#What makes a good requirement", "A good requirement is clear, measurable, testable and needed."),
      S("Fixing a bad list of requirements", ED + "06-requirements-and-requirement-writing#A bad list of requirements", "Find the faults, sort the list, rewrite it, and check that the numbers agree.", True),
    ], past=[("Question 3(b): the importance of requirement writing", EDB + "Question 3"), ("Question 4(b): types of requirements", EDB + "Question 4")]),
    "Verifying requirements by structural testing": dict(subs=[
      S("The four ways to verify", ED + "33-verification-validation-and-testing#The four ways to verify", "Inspection, analysis, demonstration and test."),
      S("The V-model", ED + "33-verification-validation-and-testing#The V-model", "Each design level on the way down is matched by a test level on the way up."),
      S("The four levels of testing", ED + "33-verification-validation-and-testing#The four levels of testing", "Component (unit), integration, system and acceptance testing."),
    ]),
    "Design iteration": dict(subs=[
      S("Functional decomposition", ED + "14-concept-refinement#1. Functional decomposition of the bottle", "Breaking the product's main function into smaller functions."),
      S("Design structure matrix", ED + "14-concept-refinement#2. Design structure matrix of the bottle", "A grid showing which parts depend on which."),
      S("QFD", ED + "14-concept-refinement#3. QFD for the bottle", "Quality function deployment links what customers want to what engineers can measure."),
    ]),
    "Human creativity in design": dict(subs=[
      S("The five stages of design thinking", ED + "40-design-thinking#The five stages", "Empathise, define, ideate, prototype and test."),
      S("How it maps onto the design process", ED + "40-design-thinking#How it maps onto the seven phases", "Design thinking's stages line up with the seven phases of the design process."),
      S("User-centred design", ED + "43-user-centred-design#What user-centred design is", "Study the users first, let them try each version, and change the design because of what you learn.", True),
      S("AI, big data and 3D printing in design", ED + "44-emerging-technologies-in-design#What emerging technologies are", "What three growing technologies change in the design process, and their limits.", True),
    ]),
  },
  "SSG 533": {
    "The finite element method": SUBTOPICS["SSG 523"]["Finite element analysis of 1D, 2D and 3D structures"],
  },
  "SSG 521": {
    "Introduction to project management": dict(subs=_513("Project definition")[:2] + [
      S("Project or operation?", PS + "01-what-a-project-is#Project or operation?", "A project ends; an operation goes on repeating the same work."),
    ]),
    "Organisation strategy": dict(subs=[
      S("The project environment", PS + "02-the-project-environment#What the project environment is", "Everything inside and outside the organisation that affects the project."),
      S("Inside and outside the organisation", PS + "02-the-project-environment#Outside the organisation", "Culture, structure and strategy inside; laws, markets and the economy outside."),
    ]),
    "Project selection": dict(subs=[
      S("Scoring models", PS + "34-project-scoring-models#What a scoring model is", "A scoring model rates each candidate project on weighted criteria and picks the highest.", True),
      S("A worked example", PS + "34-project-scoring-models#A worked example", "Projects scored and ranked with the formula from the paper.", True),
    ], past=[("The 2024/25 answer (worked in the lesson)", PS + "34-project-scoring-models#The 2024/25 answer")]),
    "Project management organisation": dict(subs=[
      S("Project management and the project manager", PS + "02-the-project-environment#Project management and the project manager", "What project management covers and what the project manager is responsible for."),
    ]),
    "Project definition": dict(subs=_513("Project definition")),
    "Project time estimation": dict(subs=[s for s in _513("Scheduling and control models") if "PERT" in s[0]] + [
      S("PERT on costs", PS + "22-pert-4#What PERT on costs is", "The same three-estimate method, used to find the chance the total cost lands in a range.", True),
    ]),
    "Project cost estimation": dict(subs=[
      S("Expert judgement and analogy", EE + "19-cost-estimation-1#A2. Analogy (comparative) estimation", "Estimating from experience, or from the cost of a similar past project."),
      S("Parametric estimation", EE + "20-cost-estimation-2#Parametric estimation", "Cost worked out from a formula in measurable features, such as cost per square metre."),
      S("Capacity factoring", EE + "20-cost-estimation-2#Capacity factoring", "Scaling a known plant's cost to a new size with an exponent, usually about 0.6."),
      S("Cost indexes", EE + "20-cost-estimation-2#Old prices, new prices", "Bringing an old cost up to today's prices with a ratio of cost indexes."),
      S("The learning curve", EE + "21-cost-estimation-3#The easy way: count the doublings", "Each time output doubles, the time per unit falls to a fixed percentage, such as 80%."),
    ]),
    "Developing a project plan": dict(subs=[s for s in _513("Project definition") if "process groups" in s[0] or "knowledge areas" in s[0]]),
    "Risk management": dict(subs=[
      S("What reserves are", PS + "07-rolling-wave-planning-and-reserves#What reserves are", "Contingency reserve covers known risks; management reserve covers the unknown.", True),
      S("The three differences", PS + "07-rolling-wave-planning-and-reserves#The three differences", "Who controls each reserve, what it covers and whether it is in the baseline.", True),
    ]),
    "Resource scheduling": dict(subs=_513("Allocation of resources")),
    "Reducing project lead time": dict(subs=_513("Optimal schedules")),
    "Monitoring progress": dict(subs=_ev),
  },
})

PAPERS.update({
  "SSG 532": [
    ("Mock Exam 1: the real 2025/26 paper", "old-unilag-systems-engineering/500l/ssg-532-mock-exam-1"),
    ("Mock Exam 2: the real 2024/25 paper", "old-unilag-systems-engineering/500l/ssg-532-mock-exam-2"),
    ("Mock Exam 3: the real 2023/24 paper", "old-unilag-systems-engineering/500l/ssg-532-mock-exam-3"),
    ("Mock Exam 4: needs, requirements, selection and refinement", "old-unilag-systems-engineering/500l/ssg-532-mock-exam-4"),
    ("Mock Exam 5: the calculation topics", "old-unilag-systems-engineering/500l/ssg-532-mock-exam-5"),
    ("The SSG 532 question bank: the 2025/26, 2024/25 and 2023/24 papers", "engineering-design-and-prototyping/ssg-532-question-bank"),
  ],
  "SSG 521": [("Mock Exam 1: a borehole for a school", "old-unilag-systems-engineering/500l/ssg-521-mock-exam-1"),
              ("Mock Exam 2: a bus shelter, solar street lights and a clinic", "old-unilag-systems-engineering/500l/ssg-521-mock-exam-2"),
              ("Mock Exam 3: a hostel, a footbridge and a poultry house", "old-unilag-systems-engineering/500l/ssg-521-mock-exam-3"),
              ("SSG 513 papers on the same planning lessons", "planning-and-scheduling/ssg-513-question-bank")],
})


RB = "robotics/"
IT_ = "information-theory/"
_resp = [
  S("First-order systems", CT + "19-time-response-1#First-order systems", "A first-order system rises toward its final value with one time constant."),
  S("Forced and natural response", CT + "19-time-response-1#Forced and natural response", "The natural response comes from the system itself and dies away; the forced response follows the input."),
  S("Second-order systems", CT + "20-time-response-2#Second-order systems: the two numbers", "Damping ratio and natural frequency decide whether the response is slow, smooth or oscillating."),
  S("Step response specifications", CT + "20-time-response-2#Step response specifications", "Rise time, peak time, overshoot and settling time describe a step response."),
  S("Dominant poles", CT + "21-time-response-3#Dominant poles", "The poles closest to the imaginary axis decide how the system mostly behaves."),
]
_robdyn = [
  S("The equation of motion", RB + "09-dynamics#The equation of motion", "Joint torques equal the mass matrix times acceleration plus Coriolis, gravity and friction terms."),
  S("Identification", RB + "09-dynamics#Identification", "Masses, inertias and friction are estimated from measured motion and torques."),
  S("Model-based control", RB + "09-dynamics#Model-based control", "The controller uses the dynamic model to work out the torques a motion needs."),
  S("Force and impedance control", RB + "09-dynamics#Force and impedance control", "Controlling the force the robot presses with, or how stiff it feels, instead of only its position."),
]
_rel = [
  S("The key measures", ED + "31-reliability#The key measures", "Failure rate, MTBF, MTTF, MTTR and availability are the basic reliability quantities."),
  S("Reliability over time", ED + "31-reliability#Reliability over time", "With a constant failure rate $\\lambda$, reliability falls as $R(t) = e^{-\\lambda t}$."),
  S("The bathtub curve", ED + "31-reliability#The bathtub curve", "Failure rate is high early on, low and steady in mid-life, and rises again as parts wear out."),
  S("Parts in series", ED + "31-reliability#Parts in series", "A chain of parts works only if every part works, so their reliabilities multiply."),
  S("Parts in parallel", ED + "31-reliability#Parts in parallel: redundancy", "Spare parts in parallel keep the system working until all of them fail."),
]
_dist = [
  S("Continuous distributions", SIM + "30-input-analysis-2#Continuous distributions", "Exponential for times between failures, normal for averages, and gamma, Weibull and lognormal for reliability data and repair times."),
  S("The Poisson–exponential link", SIM + "30-input-analysis-2#Worked example 1 continued: the Poisson-exponential link", "If events arrive as a Poisson process, the times between them are exponential."),
  S("Matching data to a distribution", SIM + "30-input-analysis-2#Worked example 2: matching data to a distribution", "The data's shape and how it arises point to the right distribution."),
]

SUBTOPICS.update({
  "SSG 522": {
    "Dynamic system variables": dict(subs=[
      S("What a model is", CT + "03-modelling-1#What a model is", "A model is the set of equations that says how a system's variables change."),
      S("The transfer function", CT + "03-modelling-1#The transfer function of the car", "The transfer function is the output over the input in the Laplace domain."),
      S("Poles and stability", CT + "04-modelling-2#Poles: the stability rule", "A system is stable when every pole is in the left half of the s-plane."),
      S("Electrical models", CT + "05-modelling-3#The RLC circuit", "Resistors, inductors and capacitors give the equations of a circuit."),
      S("Mechanical models", CT + "07-modelling-5#The three elements", "Masses, springs and dampers give the equations of a mechanical system."),
      S("Rotational models and the DC motor", CT + "08-modelling-6#The DC motor's equations", "Inertias, torsional springs and gears, and the DC motor's electrical and mechanical equations."),
      S("Linearisation", CT + "10-modelling-8#Linearisation", "A non-linear model is replaced by a straight-line approximation around its operating point."),
    ]),
    "Information": dict(subs=[
      S("Self-information", IT_ + "01-what-information-is#Self-information", "The information in one outcome is how surprising it is: rarer outcomes carry more bits."),
      S("Entropy", IT_ + "01-what-information-is#Entropy", "Entropy is the average information in a random variable's outcome."),
      S("The binary entropy function", IT_ + "01-what-information-is#The binary entropy function", "A fair coin has 1 bit of entropy, and the more loaded it is, the lower its entropy."),
    ]),
    "Signals": dict(subs=[
      S("What a signal is", "digital-signal-processing/01-signals-and-systems#What a signal is, precisely", "A signal is a quantity that changes over time, such as a voltage or a sound."),
      S("The building-block signals", "digital-signal-processing/01-signals-and-systems#The building-block signals", "Impulses, steps, sinusoids and exponentials, from which other signals are built."),
      S("Linear time-invariant systems", "digital-signal-processing/01-signals-and-systems#LTI — the abstraction that makes DSP tractable", "An LTI system responds to a sum of inputs with the sum of its responses, the same way at any time."),
    ]),
    "Feedback": dict(subs=[
      S("Open loop and closed loop", CT + "01-what-control-theory-is-1#Closed loop: measure, compare, correct", "Open loop acts without checking; closed loop measures the output and corrects the error."),
      S("What feedback buys you", CT + "01-what-control-theory-is-1#What feedback buys you: disturbances and a wrong model", "Feedback rejects disturbances and copes with a model that isn't quite right."),
      S("What feedback costs", CT + "02-what-control-theory-is-2#What feedback costs", "Feedback needs a sensor, can make a system unstable, and feeds sensor noise in."),
      S("Feedforward", CT + "02-what-control-theory-is-2#Feedforward: acting before the error", "Feedforward acts on a disturbance you can measure before it causes an error."),
    ]),
    "Representing a system model": dict(subs=[
      S("Block diagram elements", CT + "13-block-diagrams-1#The elements of a block diagram", "Blocks, summing points and take-off points."),
      S("Series, parallel and feedback", CT + "13-block-diagrams-1#The feedback rule", "Blocks in series multiply, in parallel add, and a feedback loop gives $\\dfrac{G}{1 + GH}$."),
      S("Block diagram reduction", CT + "14-block-diagrams-2#The reduction procedure", "Move summing and take-off points until the diagram collapses to one block."),
      S("Disturbances and superposition", CT + "15-block-diagrams-3#Superposition: the procedure", "Find the output for each input on its own, then add them."),
    ]),
    "Relationships between a model's variables": dict(subs=[
      S("The mass", MX + "13-mechanical-system-elements#The mass, M", "A mass's force is mass times acceleration."),
      S("The spring", MX + "13-mechanical-system-elements#The spring, K", "A spring's force is stiffness times how far it is stretched."),
      S("The damper", MX + "13-mechanical-system-elements#The damper, f", "A damper's force is its coefficient times the speed difference across it."),
      S("Rotational elements", MX + "13-mechanical-system-elements#Here are the three rotational elements", "Inertia, torsional spring and rotational damper do the same jobs for turning motion."),
      S("The D operator", MX + "13-mechanical-system-elements#The D operator: a shorthand", "D stands for d/dt, so equations can be written and combined like algebra."),
    ]),
    "Writing the equations of a dynamic model network": dict(subs=[
      S("The free-body diagram", MX + "14-translational-systems#Step 1: the free-body diagram", "Draw every force on each mass."),
      S("The mechanical network", MX + "14-translational-systems#Step 3: the mechanical network", "A network diagram of the masses, springs and dampers, from which equations are read off."),
      S("A three-mass system", MX + "14-translational-systems#The three-mass equations", "One equation per mass, read straight from the network."),
    ]),
    "Solving system equations analytically": dict(subs=_resp),
    "Free response of linear systems": dict(subs=_resp),
    "Forced response of linear systems": dict(subs=_resp),
  },
  "SSG 524": {
    "Expert systems": dict(subs=[
      S("The 1980s expert system boom", "artificial-intelligence/01-foundations/06-history-of-ai-2#The 1980s boom", "Expert systems captured specialists' rules as if-then rules a computer could follow."),
      S("Why expert systems failed", "artificial-intelligence/01-foundations/06-history-of-ai-2#The wall: why expert systems failed", "The rules were costly to write, hard to keep up to date, and broke on cases nobody foresaw."),
    ]),
    "Natural language processing": SUBTOPICS["SSG 535"]["Examples from language understanding"],
    "Machine learning": dict(subs=[
      S("What machine learning is", "machine-learning/01-foundations-of-ml/01-what-is-ai#What machine learning is", "Machine learning is a computer learning rules from examples instead of being given them."),
      S("AI, ML and deep learning", "machine-learning/01-foundations-of-ml/01-what-is-ai#How the three sit together", "Deep learning is a kind of machine learning, which is one way of doing AI."),
      S("Narrow and general AI", "machine-learning/01-foundations-of-ml/01-what-is-ai#Narrow vs general AI", "Today's AI does one task well; general AI that does any task is still not here."),
    ]),
  },
  "SSG 525": {
    "Facility location": dict(subs=[
      S("Binary variables", "operations-research/07-integer-programming#3. Modelling with binary variables", "A 0 or 1 variable says whether a facility is opened at a site."),
      S("Branch and bound", "operations-research/07-integer-programming#4. Branch and bound", "The solver splits the problem on fractional variables and drops branches that can't beat the best answer."),
      S("Why not just round?", "operations-research/07-integer-programming#2. Why not just round?", "Rounding a fractional answer can break constraints or miss the best answer."),
    ]),
  },
  "SSG 526": {
    "Tensors in different coordinate systems": dict(subs=[
      S("The summation convention", CM + "02-index-notation-and-tensors-1#The summation convention", "A repeated index means add over it, so long sums are written short."),
      S("The Kronecker delta and Levi-Civita symbol", CM + "02-index-notation-and-tensors-1#The Levi-Civita (alternating) symbol", "Two symbols that write dot products, cross products and determinants in index form."),
      S("Changing basis", CM + "02-index-notation-and-tensors-2#Changing basis: coordinate transformations", "When the axes rotate, a tensor's components change by a fixed rule."),
      S("What a tensor actually is", CM + "02-index-notation-and-tensors-3#What a tensor actually is", "A tensor is a quantity whose components transform by that rule, so it means the same thing in any axes."),
      S("Principal values and invariants", CM + "02-index-notation-and-tensors-3#Eigenvalues, principal values, invariants", "Every symmetric tensor has three principal values and directions, and invariants that no rotation changes."),
    ]),
    "Analysis of stress": dict(subs=[
      S("Traction and Cauchy's theorem", CM + "11-stress#Cauchy's theorem", "The force per area on any surface is the stress tensor times the surface's normal."),
      S("Principal stresses", CM + "11-stress#Principal stresses", "On some planes the stress is purely normal; those values are the principal stresses."),
      S("Volumetric and deviatoric parts", CM + "11-stress#The volumetric/deviatoric split", "Stress splits into a part that changes volume and a part that changes shape."),
      S("Equilibrium", CM + "11-stress#Equilibrium", "Inside a body at rest, the stress changes balance the body forces."),
    ]),
    "Analysis of deformation": dict(subs=[
      S("The deformation gradient", CM + "08-kinematics-of-deformation#The deformation gradient", "F maps small lines in the original body to where they end up."),
      S("Polar decomposition", CM + "08-kinematics-of-deformation#Polar decomposition", "Any deformation splits into a stretch and a rotation."),
      S("Small strain", CM + "08-kinematics-of-deformation#The small-strain simplification", "For small deformations the strain is the symmetric part of the displacement gradient."),
      S("Compatibility", CM + "08-kinematics-of-deformation#Compatibility", "Strains must fit together so the body stays in one piece."),
    ]),
    "Eulerian and Lagrangian descriptions": dict(subs=[
      S("The two configurations", CM + "08-kinematics-of-deformation#The two configurations", "The body before and after it deforms."),
      S("Lagrangian and Eulerian", CM + "08-kinematics-of-deformation#Lagrangian vs Eulerian", "Lagrangian follows each particle; Eulerian watches fixed points in space."),
      S("The material derivative", CM + "08-kinematics-of-deformation#The material derivative", "The rate of change seen by a moving particle: the local change plus the change from moving."),
    ]),
    "The basic physical laws of a moving continuum": dict(subs=[
      S("Conservation of mass", CM + "12-conservation-laws#1. Conservation of mass", "Mass is neither made nor lost, giving the continuity equation."),
      S("Balance of linear momentum", CM + "12-conservation-laws#2. Balance of linear momentum", "Newton's second law for a continuum: Cauchy's equation of motion."),
      S("Balance of angular momentum", CM + "12-conservation-laws#3. Balance of angular momentum", "Without body couples, it makes the stress tensor symmetric."),
      S("Conservation of energy", CM + "12-conservation-laws#4. Conservation of energy", "The first law: the change in energy equals the work done plus the heat added."),
      S("The second law", CM + "12-conservation-laws#The second law", "Entropy can't decrease, which limits the material models allowed."),
    ]),
  },
  "SSG 527": {
    "Robot actuation": dict(subs=[
      S("Brushed and brushless DC motors", RB + "03-actuators-and-motion#Brushless", "Brushed motors are simple and cheap; brushless ones last longer and give more power for their size."),
      S("Steppers and servos", RB + "03-actuators-and-motion#Servos", "Steppers move in fixed steps without feedback; servos use feedback to hold a commanded position."),
      S("Gearing", RB + "03-actuators-and-motion#Gearing", "Gears trade speed for torque."),
      S("From command to motion", RB + "03-actuators-and-motion#From command to motion", "A command goes through the driver and power supply to the motor and out to the joint."),
    ]),
    "Robot arm design": dict(subs=[
      S("Serial manipulators", MX + "29-serial-and-parallel-manipulators#Serial manipulators: strengths", "Joints in a chain give a large workspace, but errors add up along the chain."),
      S("Parallel manipulators", MX + "29-serial-and-parallel-manipulators#Parallel manipulators: strengths", "Several legs hold the platform, making it stiff and precise but with a small workspace."),
      S("Choosing between them", MX + "29-serial-and-parallel-manipulators#Choosing between them", "The task's reach, load and accuracy decide which build fits."),
    ]),
    "Identifying actuator dynamics": dict(subs=_robdyn),
    "Identifying joint dynamics": dict(subs=_robdyn),
    "Inertial parameter estimation": dict(subs=_robdyn),
    "Model-based position control": dict(subs=_robdyn),
    "Model-based force control": dict(subs=_robdyn),
    "Teleoperation": dict(subs=[
      S("The control cascade", RB + "11-robot-control#The cascade", "Position, velocity and current loops nest inside each other."),
      S("Joint space and Cartesian space", RB + "11-robot-control#Joint space vs Cartesian space", "Control the joint angles directly, or the hand's position and orientation."),
      S("Compliance and interaction", RB + "11-robot-control#Compliance and interaction", "A robot touching things must give a little, or it pushes too hard."),
    ]),
  },
  "SSG 528": {
    "Computer numerical control (CNC)": dict(subs=[
      S("CNC machining", ED + "28-rapid-prototyping#CNC machining and laser cutting", "A CNC machine cuts a part from a block by following a programmed tool path."),
      S("Additive and subtractive manufacturing", ED + "28-rapid-prototyping#Additive versus subtractive", "Building a part up in layers against cutting it down from a block."),
    ]),
    "Robotics in manufacturing": dict(subs=[
      S("The sense–think–act loop", RB + "01-what-robotics-actually-is#The loop", "A robot senses, decides and acts, over and over."),
      S("Kinds of robot", RB + "01-what-robotics-actually-is#Kinds of robot", "Manipulators, mobile robots, mobile manipulators, drones and legged robots."),
      S("Degrees of freedom", RB + "01-what-robotics-actually-is#Degrees of freedom", "The number of independent ways a robot can move."),
    ]),
  },
  "SSG 542": {
    "Sampling images": dict(subs=[
      S("Sampling", "digital-signal-processing/02-sampling-and-aliasing#Sampling", "Sampling records a signal's value at regular steps; for an image, at each pixel."),
      S("The Nyquist–Shannon theorem", "digital-signal-processing/02-sampling-and-aliasing#The Nyquist–Shannon sampling theorem", "Sample at more than twice the highest frequency, or detail is lost."),
      S("Aliasing", "digital-signal-processing/02-sampling-and-aliasing#Aliasing — what goes wrong", "Sampling too coarsely turns fine detail into false patterns."),
      S("Quantisation", "digital-signal-processing/02-sampling-and-aliasing#Quantisation — the other approximation", "Each sample is rounded to one of a fixed number of levels, such as 256 grey levels."),
    ]),
    "Displaying images": dict(subs=[
      S("Raster scan", CG + "02-graphics-systems-and-display-hardware#Ways of drawing a picture: raster scan", "The screen draws the image row by row, pixel by pixel."),
      S("Bitmap and vector graphics", CG + "02-graphics-systems-and-display-hardware#Bitmap vs vector", "A bitmap stores every pixel; vector graphics store shapes and redraw them at any size."),
      S("Refresh rate", CG + "02-graphics-systems-and-display-hardware#Refresh rate", "How many times a second the screen redraws the picture."),
    ]),
    "Image coding": dict(subs=[
      S("The source coding theorem", IT_ + "03-source-coding-and-compression#Shannon's source coding theorem", "Data can't be compressed below its entropy without losing information."),
      S("Huffman coding", IT_ + "03-source-coding-and-compression#Huffman coding", "Common symbols get short codes and rare ones long codes."),
      S("Lossy compression", IT_ + "03-source-coding-and-compression#Lossy compression", "Throwing away detail the eye barely notices, as JPEG does."),
    ]),
    "Image transmission": dict(subs=[
      S("Channel capacity", IT_ + "05-channel-capacity-and-noise#Capacity", "The highest rate a channel can carry data with as few errors as you like."),
      S("Shannon–Hartley", IT_ + "05-channel-capacity-and-noise#Shannon–Hartley", "Capacity is $C = B \\log_2(1 + S/N)$, where $B$ is the bandwidth and $S/N$ the signal-to-noise ratio."),
      S("Noise", IT_ + "05-channel-capacity-and-noise#What noise actually is", "Random disturbance added to the signal on the way."),
    ]),
    "Applications": SUBTOPICS["SSG 535"]["Examples from vision"],
  },
  "SSG 549": {
    "Failure mechanisms": dict(subs=[
      S("Ductile and brittle failure", CM + "18-failure-and-yield#Ductile vs brittle", "Ductile materials stretch and yield before breaking; brittle ones crack suddenly."),
      S("Von Mises and Tresca", CM + "18-failure-and-yield#Von Mises — for ductile materials", "Yield criteria that predict when a ductile material starts to yield under combined stress."),
      S("Fatigue", CM + "18-failure-and-yield#Fatigue", "Repeated loads well below the strength grow cracks until the part breaks."),
      S("Fracture mechanics", CM + "18-failure-and-yield#Fracture mechanics", "How a crack's size and the stress decide whether it grows."),
    ]),
    "Statistical reliability": dict(subs=_rel),
    "Operational reliability": dict(subs=_rel[2:] + [
      S("Designing reliability in", ED + "31-reliability#Designing reliability in", "Derating, redundancy and simpler designs make products more reliable."),
    ]),
    "Reliability quantities and derived quantities": dict(subs=_rel[:2]),
    "The negative exponential distribution": dict(subs=_dist),
    "The normal distribution": dict(subs=_dist[::2]),
    "The lognormal distribution": dict(subs=_dist[::2]),
    "The Weibull distribution": dict(subs=_dist[::2]),
    "The gamma distribution": dict(subs=_dist[::2]),
    "Reliability models": dict(subs=_rel[3:]),
  },
})


# ---------------- course mocks moved into the guide (2026-12-20) ----------------
# Exam-format mocks belong to the course they copy; subject mocks test the subject.
_G = "old-unilag-systems-engineering/500l/"
PAPERS.update({
  "SSG 513": [
    ("Mock Exam 1: the real 2025/26 paper", _G + "ssg-513-mock-exam-1"),
    ("Mock Exam 2: the real 2024/25 paper", _G + "ssg-513-mock-exam-2"),
    ("Mock Exam 3: the real 2023/24 paper", _G + "ssg-513-mock-exam-3"),
    ("Mock Exam 4", _G + "ssg-513-mock-exam-4"), ("Mock Exam 5", _G + "ssg-513-mock-exam-5"),
    ("The SSG 513 question bank: the 2019/20 to 2025/26 papers and practice questions", "planning-and-scheduling/ssg-513-question-bank"),
    ("Checkpoint 1: projects, breakdown and networks", "planning-and-scheduling/checkpoint-1"),
    ("Checkpoint 2: networks, CPM and PERT", "planning-and-scheduling/checkpoint-2"),
    ("Checkpoint 3: crashing, resources and priority rules", "planning-and-scheduling/checkpoint-3"),
  ],
  "SSG 517": [
    ("Mock Exam 1: the real 2025/26 paper", _G + "ssg-517-mock-exam-1"),
    ("Mock Exam 2: the real 2024/25 paper", _G + "ssg-517-mock-exam-2"),
    ("Mock Exam 3: queues, GPSS and random numbers", _G + "ssg-517-mock-exam-3"),
    ("Mock Exam 4: output, data and continuous systems", _G + "ssg-517-mock-exam-4"),
    ("The SSG 418 and SSG 517 question bank", "systems-simulation/ssg-517-question-bank"),
  ],
  "ECN 451": [
    ("Mock Exam 1: the real 2025/2026 paper (set as GEG 501)", _G + "ecn-451-mock-exam-1"),
    ("Mock Exam 2: the real 2024/2025 paper (set as GEG 501)", _G + "ecn-451-mock-exam-2"),
    ("Mock Exam 3: comparing projects, depreciation and break-even", _G + "ecn-451-mock-exam-3"),
    ("Mock Exam 4: comparing projects, risk, equilibrium and elasticity", _G + "ecn-451-mock-exam-4"),
    ("The GEG 501 question bank: the 2025/2026, 2024/2025 and 2017/2018 papers and the practice booklet", "engineering-economics/geg-501-question-bank"),
  ],
})


PAPERS.update({
  "SSG 515": [("Mock Exam 1", _G + "ssg-515-mock-exam-1"), ("Mock Exam 2", _G + "ssg-515-mock-exam-2"),
              ("Mock Exam 3", _G + "ssg-515-mock-exam-3")],
})


PAPERS.update({
  "SSG 524": [("Mock Exam 1: a generator doctor, a family tree and two blocks", "old-unilag-systems-engineering/500l/ssg-524-mock-exam-1"),
              ("Mock Exam 2: a loan office, a cook in a sentence and an okada", "old-unilag-systems-engineering/500l/ssg-524-mock-exam-2"),
              ("Mock Exam 3: a market as a net, a list as boxes and a drill to borrow", "old-unilag-systems-engineering/500l/ssg-524-mock-exam-3")],
  "SSG 525": [("Mock Exam 1: a depot for three towns, a paint room and sheets for a hospital", "old-unilag-systems-engineering/500l/ssg-525-mock-exam-1"),
              ("Mock Exam 2: fire stations, soap on pallets and a restaurant built room by room", "old-unilag-systems-engineering/500l/ssg-525-mock-exam-2"),
              ("Mock Exam 3: a line for lamps, one forklift or two, and a cold store for fish", "old-unilag-systems-engineering/500l/ssg-525-mock-exam-3")],
  "SSG 533": [("Mock Exam 1: springs side by side, a hoist on a wall and a generator that must stand level", "old-unilag-systems-engineering/500l/ssg-533-mock-exam-1"),
              ("Mock Exam 2: a water tank in the wind, a boy on a barrier and a house with three floors", "old-unilag-systems-engineering/500l/ssg-533-mock-exam-2"),
              ("Mock Exam 3: a roof on a roller, a spanner on a beam and a machine with its control box", "old-unilag-systems-engineering/500l/ssg-533-mock-exam-3")],
  "SSG 526": [("Mock Exam 1: a thermometer in a river, a block of rubber and a borehole", "old-unilag-systems-engineering/500l/ssg-526-mock-exam-1"),
              ("Mock Exam 2: a nozzle, a wire that gets thinner and a stick of chalk", "old-unilag-systems-engineering/500l/ssg-526-mock-exam-2"),
              ("Mock Exam 3: a strip of rubber, a turning wheel and oil that heats itself", "old-unilag-systems-engineering/500l/ssg-526-mock-exam-3")],
  "SSG 527": [("Mock Exam 1: holes in a board, a crane on a screen and a tray", "old-unilag-systems-engineering/500l/ssg-527-mock-exam-1"),
              ("Mock Exam 2: errors at the tip, a surgeon's hand and a robot in a mine", "old-unilag-systems-engineering/500l/ssg-527-mock-exam-2"),
              ("Mock Exam 3: weighing a link, an underwater robot and a polishing pad", "old-unilag-systems-engineering/500l/ssg-527-mock-exam-3")],
  "SSG 529": [("Mock Exam 1: bumpy ground, a sliding door and a barber", "old-unilag-systems-engineering/500l/ssg-529-mock-exam-1"),
              ("Mock Exam 2: a ridge of hills, a turntable and a dropped ball", "old-unilag-systems-engineering/500l/ssg-529-mock-exam-2"),
              ("Mock Exam 3: a string that draws, a walk and a run, and a clinic", "old-unilag-systems-engineering/500l/ssg-529-mock-exam-3")],
  "SSG 531": [("Mock Exam 1", _G + "ssg-531-mock-exam-1"), ("Mock Exam 2", _G + "ssg-531-mock-exam-2"),
              ("Mock Exam 3", _G + "ssg-531-mock-exam-3")],
})


_M418 = "old-unilag-systems-engineering/400l/ssg-418-mock-exam-"
PAPERS.update({
  "SSG 418": [("Mock Exam 1: the real 2023/24 paper", _M418 + "1"),
              ("Mock Exam 2: models, the pendulum, circuits and a repair shop in GPSS/H", _M418 + "2"),
              ("Mock Exam 3: a queue by hand, random numbers, Monte Carlo and continuous systems", _M418 + "3"),
              ("SSG 418, 2023/24 paper", SIB + "SSG 418, 2023/24 paper"), ("SSG 418, 2021/22 paper", SIB + "SSG 418, 2021/22 paper"),
              ("SSG 418 practice questions", SIB + "SSG 418 practice questions")],
})


_M415 = "old-unilag-systems-engineering/400l/ssg-415-mock-exam-"
PAPERS.update({
  "SSG 415": [("Mock Exam 1: the real 2025/26 paper", _M415 + "1"), ("Mock Exam 2: the real 2024/25 paper", _M415 + "2"),
              ("Mock Exam 3: the real 2023/24 paper", _M415 + "3"),
              ("Mock Exam 4: open and closed loop, sensors, amplifiers, sampling and block diagrams", _M415 + "4"),
              ("Mock Exam 5: counters, relays, hydraulics, motors, sequential control and robots", _M415 + "5"),
              ("The SSG 415 question bank: the four past papers, two quizzes and a tutorial, with short answers", "mechatronics/ssg-415-question-bank"),
              ("Checkpoint 1: fundamentals and sensors", "mechatronics/checkpoint-1"),
              ("Checkpoint 2: sensors, modelling and analogies", "mechatronics/checkpoint-2"),
              ("Checkpoint 3: signals, actuators and control", "mechatronics/checkpoint-3")],
})


BIB = "bio-inspired-computing/ssg-438-question-bank#"
PAPERS.update({
  "SSG 438": [("2020/21 paper", BIB + "2020/21 paper"), ("Class exercises", BIB + "Class exercises")],
})


ECB = "emerging-concepts-and-technologies/ssg-437-question-bank#"
PAPERS.update({
  "SSG 437": [("2020/21 paper", ECB + "2020/21 paper"), ("2023/24 paper", ECB + "2023/24 paper")],
})


_M439 = "old-unilag-systems-engineering/400l/ssg-439-mock-exam-"
PAPERS.update({
  "SSG 439": [("Mock Exam 1: the real 2025/26 paper", _M439 + "1"), ("Mock Exam 2: the real 2024/25 paper", _M439 + "2"),
              ("Mock Exam 3: the real 2023/24 paper", _M439 + "3"),
              ("Mock Exam 4: aggregate planning, stock levels, ABC analysis, Johnson's rule and MRP", _M439 + "4"),
              ("Mock Exam 5: line balancing, capacity, quantity discounts, distribution planning and kanban", _M439 + "5"),
              ("The SSG 439 question bank: the three past papers and the class test, with short answers", "production-planning-and-inventory-control/ssg-439-question-bank")],
})


TCB = "research/geg-411-question-bank#"
PAPERS.update({
  "GEG 411": [("Mock Exam 1: the real 2025/26 paper", "old-unilag-systems-engineering/400l/geg-411-mock-exam-1"),
              ("Mock Exam 2: the real 2024/25 paper", "old-unilag-systems-engineering/400l/geg-411-mock-exam-2"),
              ("Mock Exam 3: the real 2023/24 paper", "old-unilag-systems-engineering/400l/geg-411-mock-exam-3"),
              ("Mock Exam 4: the real 2021/22 paper", "old-unilag-systems-engineering/400l/geg-411-mock-exam-4"),
              ("Mock Exam 5", "old-unilag-systems-engineering/400l/geg-411-mock-exam-5"), ("Mock Exam 6", "old-unilag-systems-engineering/400l/geg-411-mock-exam-6")],
})


NMB = "mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank#"
PAPERS.update({
  "GEG 412": [("Mock Exam 1: the real GEG 412 2025/26 paper", "old-unilag-systems-engineering/400l/geg-412-mock-exam-1"),
              ("Mock Exam 2: the real 2023/24 paper (GEG 402)", "old-unilag-systems-engineering/400l/geg-412-mock-exam-2"),
              ("Mock Exam 3", "old-unilag-systems-engineering/400l/geg-412-mock-exam-3"), ("Mock Exam 4", "old-unilag-systems-engineering/400l/geg-412-mock-exam-4"),
              ("Earlier papers, by topic", NMB + "Earlier papers, by topic")],
})


_M413 = "old-unilag-systems-engineering/400l/geg-413-mock-exam-"
PAPERS.update({
  "GEG 413": [("Mock Exam 1: the real 2025/26 paper", _M413 + "1"), ("Mock Exam 2: the real 2024/25 paper", _M413 + "2"),
              ("Mock Exam 3: the real 2019/20 paper", _M413 + "3"), ("Mock Exam 4: a real older paper, year not known", _M413 + "4"),
              ("Mock Exam 5: grouped data, multinomial, gamma, confidence intervals and joint distributions", _M413 + "5"),
              ("Mock Exam 6: skewness, networks, regression, tests and payoff tables", _M413 + "6"),
              ("The GEG 413 question bank: the four past papers with short answers", "mathematics/05-probability-statistics/geg-413-question-bank")],
})


SPB = "mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank#"
PAPERS.update({
  "SSG 411": [("2025/26 paper", SPB + "2025/26 paper"), ("2024/25 paper", SPB + "2024/25 paper"),
              ("2023/24 paper", SPB + "2023/24 paper"), ("2021/22 paper", SPB + "2021/22 paper")],
})


# ---------------- SSG 431 past papers (2026-12-20) ----------------
CMB = "continuum-mechanics/ssg-431-question-bank#"
PAPERS.update({
  "SSG 431": [("2025/26 exam", CMB + "2025/26 exam"), ("Class Assignment 2", CMB + "Class Assignment 2")],
})


QCB = "statistical-quality-control/ssg-432-question-bank#"
PAPERS.update({
  "SSG 432": [("2021/22 paper", QCB + "2021/22 paper"), ("2023/24 paper", QCB + "2023/24 paper"),
              ("Practice set", QCB + "Practice set")],
})


# ---------------- SSG 433 past papers (2026-12-20) ----------------
CXB = "mathematics/06-calculus/09-complex-analysis/ssg-433-question-bank#"
PAPERS.update({
  "SSG 433": [("2025/26 exam", CXB + "2025/26 exam")],
})


ESB = "embedded/ssg-434-question-bank#"
PAPERS.update({
  "SSG 434": [("2023/24 exam", ESB + "2023/24 exam"), ("2023/24 test", ESB + "2023/24 test"),
              ("2020/21 paper", ESB + "2020/21 paper")],
})


_M435 = "old-unilag-systems-engineering/400l/ssg-435-mock-exam-"
PAPERS.update({
  "SSG 435": [("Mock Exam 1: the real 2024/25 paper", _M435 + "1"),
              ("Mock Exam 2: modelling, signal flow graphs, stability, PID, optimal and adaptive control", _M435 + "2"),
              ("Mock Exam 3: Bode and Nyquist plots, state space, analogue computers, lag design and LQR", _M435 + "3"),
              ("The SSG 435 question bank: the 2024/25 paper and what we hold of 2023/24 and 2021/22, with final figures", "control-theory/ssg-435-question-bank")],
})


_M126 = "old-unilag-systems-engineering/100l/geg-126-mock-exam-"
PAPERS.update({
  "GEG 126": [("Mock Exam 1: the whole course, with the standard methods", _M126 + "1"),
              ("Mock Exam 2: the whole course, with more proofs", _M126 + "2"),
              ("Mock Exam 3: the whole course, with more real-life questions", _M126 + "3")],
})
_M141 = "old-unilag-systems-engineering/100l/ssg-141-mock-exam-"
PAPERS.update({
  "SSG 141": [("Mock Exam 1: the snack seller, two shops, and a wooden beam", _M141 + "1"),
              ("Mock Exam 2: the cheapest feed, tickets at the gate, and a round pole", _M141 + "2"),
              ("Mock Exam 3: the carpenter, a secret code, and a T-shape", _M141 + "3")],
})
_M117 = "old-unilag-systems-engineering/100l/geg-117-mock-exam-"
_M115 = "old-unilag-systems-engineering/100l/geg-115-mock-exam-"
PAPERS.update({
  "GEG 117": [("Mock Exam 1: filling a funnel, the cheapest tank, and two bus stops", _M117 + "1"),
              ("Mock Exam 2: a balloon, a curve with a slanted guide, and a piston", _M117 + "2"),
              ("Mock Exam 3: a growing shadow, the price of a plate, and a chase", _M117 + "3")],
  "GEG 115": [("Mock Exam 1: getting to school, a borehole, and a sequence built from itself", _M115 + "1"),
              ("Mock Exam 2: more proofs, three judges, and shoppers at the market", _M115 + "2"),
              ("Mock Exam 3: sixty farmers, a staircase light, and a fish pond", _M115 + "3")],
})
_M128 = "old-unilag-systems-engineering/100l/geg-128-mock-exam-"
PAPERS.update({
  "GEG 128": [("Mock Exam 1: filling a tank, the keke's journey, and a hollow steel tube", _M128 + "1"),
              ("Mock Exam 2: a hanging rope, two leaves, and a triangular roof end", _M128 + "2"),
              ("Mock Exam 3: too big and too small, the endless trumpet, and a gutter", _M128 + "3")],
})
_M123 = "old-unilag-systems-engineering/100l/phs-123-mock-exam-"
PAPERS.update({
  "PHS 123": [("Mock Exam 1: a metal cylinder, squeezed air, and a ball in oil", _M123 + "1"),
              ("Mock Exam 2: the wall of a pipe, water from a tap, and heating oil", _M123 + "2"),
              ("Mock Exam 3: fifty swings, an echo on the screen, and five tuning forks", _M123 + "3")],
})
_M121 = "old-unilag-systems-engineering/100l/meg-121-mock-exam-"
PAPERS.update({
  "MEG 121": [("Mock Exam 1: a V groove, a steel bracket, and seven mistakes", _M121 + "1"),
              ("Mock Exam 2: three flames, a threaded hole, and an oven tray", _M121 + "2"),
              ("Mock Exam 3: a closed room, a big iron disc, and a press that is too small", _M121 + "3")],
})
_M_G102 = "old-unilag-systems-engineering/100l/gst-102-mock-exam-"
PAPERS.update({
  "GST 102": [("Mock Exam 1: rain on a pitch, soldiers in uniform and a lost wallet", _M_G102 + "1"),
              ("Mock Exam 2: justice at the motor park, a choir of nurses and an empty library", _M_G102 + "2"),
              ("Mock Exam 3: two lamps, storks and babies, and the question of evil", _M_G102 + "3")],
})
_M111 = "old-unilag-systems-engineering/100l/meg-111-mock-exam-"
PAPERS.update({
  "MEG 111": [("Mock Exam 1: a shaft and its hole, five holes in a bar, and shelves from a board", _M111 + "1"),
              ("Mock Exam 2: the dusty room, a tool that reads too small, and seven mistakes", _M111 + "2"),
              ("Mock Exam 3: a saw with no guard, a bent bar, and sharpening a chisel", _M111 + "3")],
})
_M124 = "old-unilag-systems-engineering/100l/geg-124-mock-exam-"
PAPERS.update({
  "GEG 124": [("Mock Exam 1: a flat kick, a flywheel, and a tin that rolls down", _M124 + "1"),
              ("Mock Exam 2: walking in the rain, a spring gun, and a slipping ladder", _M124 + "2"),
              ("Mock Exam 3: up the ramp, a gun's recoil, and a walk along a boat", _M124 + "3")],
})

_M132 = "old-unilag-systems-engineering/100l/ssg-132-mock-exam-"
PAPERS.update({
  "SSG 132": [("Mock Exam 1: an oil patch, two pens, and a lamp on two ropes", _M132 + "1"),
              ("Mock Exam 2: a kite, a box from a square, and a lorry caught by arithmetic", _M132 + "2"),
              ("Mock Exam 3: the cheapest tin, a curve like a W, and a stone from a cliff", _M132 + "3")],
})

_M105 = "old-unilag-systems-engineering/100l/gst-105-mock-exam-"
_M113 = "old-unilag-systems-engineering/100l/geg-113-mock-exam-"
PAPERS.update({
  "GEG 113": [("Mock Exam 1: a drone on a spiral, a canopy bar, and a tall roof frame", _M113 + "1"),
              ("Mock Exam 2: a laser on a wall, a man in a lift, and an acrobat on a rope", _M113 + "2"),
              ("Mock Exam 3: two skew pipes, a small train, and a diving board", _M113 + "3")],
  "GST 105": [("Mock Exam 1: a night guard who reads, a photocopy shop and nurses who never shout", _M105 + "1"),
              ("Mock Exam 2: a bridge of ropes, a borrowed song and rice for the city", _M105 + "2"),
              ("Mock Exam 3: a lamp seller, a bag of mangoes and noise in the street", _M105 + "3")],
})

_M115 = "old-unilag-systems-engineering/100l/fsc-115-mock-exam-"
PAPERS.update({
  "FSC 115": [("Mock Exam 1: a trembling drop, a bee in a room, and a grindstone", _M115 + "1"),
              ("Mock Exam 2: a windmill, a boat across a river, and a jump onto a roundabout", _M115 + "2"),
              ("Mock Exam 3: a disc on a nail, a stone off a cliff, and a firework", _M115 + "3")],
})

_M121P = "old-unilag-systems-engineering/100l/phs-121-mock-exam-"
PAPERS.update({
 "PHS 121": [("Mock Exam 1: a balloon under water, oil in a U-tube, and a ferry", _M121P + "1"),
             ("Mock Exam 2: a sealed pot, the wing of a plane, and a cycle with three corners", _M121P + "2"),
             ("Mock Exam 3: the air in a classroom, a submarine's hatch, and a double window", _M121P + "3")],
})

_M103N = "old-unilag-systems-engineering/100l/gst-103-mock-exam-"
PAPERS.update({
 "GST 103": [("Mock Exam 1: a gari factory, three people at a fence, and soldiers in the queue", _M103N + "1"),
             ("Mock Exam 2: what 1914 made, a mono-product country, and a custom to judge", _M103N + "2"),
             ("Mock Exam 3: weighing colonial rule, a chocolate question, and the student and the clerk", _M103N + "3")],
})

_M122P = "old-unilag-systems-engineering/100l/phs-122-mock-exam-"
_MF112 = "old-unilag-systems-engineering/100l/fsc-112-mock-exam-"
PAPERS.update({
 "FSC 112": [("Mock Exam 1: the gas in a lighter, washing soda, and a cylinder of oxygen", _MF112 + "1"),
             ("Mock Exam 2: a lamp under a beaker, the buffer in your blood, and a silver spoon", _MF112 + "2"),
             ("Mock Exam 3: from red stone to iron, hydrogen over water, and a fertiliser factory", _MF112 + "3")],
 "PHS 122": [("Mock Exam 1: a bat and its echo, a danfo and a pothole, and two pairs of sunglasses", _M122P + "1"),
             ("Mock Exam 2: a microscope, a fire engine, and one block under another", _M122P + "2"),
             ("Mock Exam 3: the resonance tube, rice on a sieve, and Grandma's glasses", _M122P + "3")],
})

_M_522 = "old-unilag-systems-engineering/500l/ssg-522-mock-exam-"
PAPERS.update({
 "SSG 523": [("Mock Exam 1: a bracket, a fish-smoking oven, and a pipe that is getting blocked", "old-unilag-systems-engineering/500l/ssg-523-mock-exam-1"),
             ("Mock Exam 2: a standing fan, a hot chip, and a droplet from a cough", "old-unilag-systems-engineering/500l/ssg-523-mock-exam-2"),
             ("Mock Exam 3: a pedal that broke, a hot plate, and a small car in a wind tunnel", "old-unilag-systems-engineering/500l/ssg-523-mock-exam-3")],
 "SSG 522": [("Mock Exam 1: a borehole, four weather messages, and a warm room", _M_522 + "1"),
             ("Mock Exam 2: a lamp that may fail, a tank with an outlet, and a boat in the weeds", _M_522 + "2"),
             ("Mock Exam 3: two lamps, a cup of tea, and a thermometer that lies", _M_522 + "3")],
})
