---
id: ece9a7a9-ab7e-45c7-8a92-011a680a5d35
kind: guide
---

# SSG 518: Artificial Intelligence II

**This page lists every topic in SSG 518's course outline, and each topic links to the lesson that teaches it.**

Below the list, each topic has its own section: the sub-topics it is made of, each linked straight to the part of the lesson that teaches it, and the past exam questions on it with worked answers.

- **Level:** 500 Level, first semester
- **Units:** 2
- **Status:** Elective (Artificial Intelligence and Mechatronics, with SSG 535 as the alternative)
- **Prerequisite:** SSG 311

## Topics

1. [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem solving]]
2. [[artificial-intelligence/02-uninformed-search/01-what-search-is|Search methods in AI problems]]
3. [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristic approaches to state space search]]
4. [[artificial-intelligence/04-adversarial-search/02-minimax-1|The minimax algorithm]]
5. [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-beta pruning]]
6. [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern recognition]]
7. [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and non-parametric training of pattern classifiers]]
8. [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-organising systems]]
9. [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational decision making]]
10. [[information-theory/01-what-information-is|Information theory]]

## Problem solving

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[artificial-intelligence/01-foundations/08-problem-solving-in-ai#The five steps of problem solving|The five steps of problem solving]]**: Identify the problem, formulate it, formulate a strategy, execute and monitor, then learn and adapt.
- **[[artificial-intelligence/01-foundations/08-problem-solving-in-ai#The five parts of a problem|The five parts of a problem]]**: Initial state, actions, transition model, goal test and path cost.
- **[[artificial-intelligence/01-foundations/08-problem-solving-in-ai#The state space|The state space]]** *(asked in past papers)*: Every state the problem can reach, joined by the actions between them.

Past questions, with worked answers:

- [[artificial-intelligence/mock-exam-1#(a) State-space terms|2025/26 exam Q3(a): state-space terms]]

Quick checks at the end of each lesson: [[artificial-intelligence/01-foundations/08-problem-solving-in-ai#Check your understanding|Problem Solving in AI]].

## Search methods in AI problems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[artificial-intelligence/02-uninformed-search/01-what-search-is#State space versus search tree|State space and search tree]]**: The state space is every situation the problem can be in; the search tree is the part of it a method actually explores.
- **[[artificial-intelligence/02-uninformed-search/01-what-search-is#Data-driven search|Data-driven and goal-driven search]]**: Data-driven search works forward from the start; goal-driven search works backward from the goal.
- **[[artificial-intelligence/02-uninformed-search/02-measuring-a-search-method#The four criteria|Measuring a search method]]** *(asked in past papers)*: Methods are judged on completeness, optimality, time and space.
- **[[artificial-intelligence/02-uninformed-search/03-breadth-first-search#What breadth-first search is|Breadth-first and depth-first search]]** *(asked in past papers)*: BFS explores level by level with a queue; DFS goes deep first with a stack.
- **[[artificial-intelligence/02-uninformed-search/06-iterative-deepening-search#What iterative deepening search is|Iterative deepening]]** *(asked in past papers)*: Iterative deepening runs depth-limited search with limits 0, 1, 2 and so on.
- **[[artificial-intelligence/02-uninformed-search/07-uniform-cost-search-1#What uniform-cost search is|Uniform-cost search]]** *(asked in past papers)*: Uniform-cost search always expands the cheapest path found so far.
- **[[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search#The comparison table|Comparing the methods]]** *(asked in past papers)*: One table sets the uninformed methods side by side.
- **[[artificial-intelligence/02-uninformed-search/11-river-crossing-puzzles#Missionaries and cannibals: the puzzle|Missionaries and cannibals]]** *(asked in past papers)*: A classic puzzle you formulate as states and moves and then search.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Brute-force search algorithms (SSG 503, 2012/13, 2014/15, 2015/16, 2016/17)|Brute-force search algorithms]]
- [[artificial-intelligence/question-bank#Search orders on a tree with arc lengths (SSG 503, 2015/16)|Search orders on a tree with arc lengths (2015/16)]]
- [[artificial-intelligence/question-bank#Backtracking depth-first search space (SSG 503, 2015/16)|Backtracking depth-first search space (2015/16)]]
- [[artificial-intelligence/question-bank#Missionaries and cannibals (SSG 503, 2019/20)|Missionaries and cannibals (2019/20)]]
- [[artificial-intelligence/mock-exam-1#(a) State-space terms|2025/26 exam Q3(a): state-space terms]]
- [[artificial-intelligence/mock-exam-1#(b) Search strategies on the 8-puzzle or TSP|2025/26 exam Q3(b): search strategies on the 8-puzzle or TSP]]
- [[artificial-intelligence/mock-exam-1#(c) Uninformed versus informed search|2025/26 exam Q3(c): uninformed against informed search]]
- [[artificial-intelligence/mock-exam-1#(b) The goat, the yam and the lion|2025/26 exam Q4(b): the goat, the yam and the lion]]

Practice questions written from the lessons, with worked answers:

- [[artificial-intelligence/question-bank#Iterative deepening against breadth-first: how much repeated work? (from the lessons)|Iterative deepening against breadth-first: how much repeated work?]]
- [[artificial-intelligence/question-bank#Choosing an uninformed method (from the lessons)|Choosing an uninformed method]]

Quick checks at the end of each lesson: [[artificial-intelligence/02-uninformed-search/01-what-search-is#Check your understanding|What Search Is]], [[artificial-intelligence/02-uninformed-search/02-measuring-a-search-method#Check your understanding|Measuring a Search Method]], [[artificial-intelligence/02-uninformed-search/03-breadth-first-search#Check your understanding|Breadth-First Search]], [[artificial-intelligence/02-uninformed-search/06-iterative-deepening-search#Check your understanding|Iterative Deepening Search]], [[artificial-intelligence/02-uninformed-search/07-uniform-cost-search-1#Check your understanding|Uniform-Cost Search 1: The Cheapest Path First]], [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search#Check your understanding|Comparing Uninformed Search Methods]], [[artificial-intelligence/02-uninformed-search/11-river-crossing-puzzles#Check your understanding|River-Crossing Puzzles: Formulating and Solving with Search]].

## Heuristic approaches to state space search

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search#The heuristic function h(n)|The heuristic function h(n)]]** *(asked in past papers)*: A heuristic guesses how far a state is from the goal, so the search can try the promising states first.
- **[[artificial-intelligence/03-heuristic-search/03-greedy-best-first-search#What greedy best-first search is|Greedy best-first search]]** *(asked in past papers)*: Greedy search always expands the state the heuristic says is closest to the goal.
- **[[artificial-intelligence/03-heuristic-search/04-a-star-search-1#What A* is|A* search]]**: A* adds the cost so far to the heuristic guess, and finds the cheapest path when the heuristic never overestimates.
- **[[artificial-intelligence/03-heuristic-search/07-hill-climbing-1#The three traps|Hill climbing and its traps]]** *(asked in past papers)*: Hill climbing can get stuck on foothills (local maxima), plateaus and ridges.
- **[[artificial-intelligence/03-heuristic-search/09-beam-search#What beam search is|Beam search]]** *(asked in past papers)*: Beam search keeps only the best few states at each level.
- **[[artificial-intelligence/03-heuristic-search/10-simulated-annealing#What simulated annealing is|Simulated annealing]]** *(asked in past papers)*: Simulated annealing sometimes takes a worse move on purpose, less often as it cools, to escape local maxima.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Heuristic search as a quintuple (SSG 503, 2016/17, 2017/18)|Heuristic search as a quintuple]]
- [[artificial-intelligence/question-bank#Hill climbing, foothills, plateaus, ridges, beam search and best-first search (SSG 503, 2012/13, 2014/15)|Hill climbing, foothills, plateaus, ridges, beam and best-first search]]
- [[artificial-intelligence/question-bank#Stochastic search (SSG 503, 2015/16)|Stochastic search (2015/16)]]
- [[artificial-intelligence/question-bank#Greedy search and local optima (SSG 503, 2015/16)|Greedy search and local optima (2015/16)]]
- [[artificial-intelligence/mock-exam-1#(a) The 8-puzzle by heuristic search|2025/26 exam Q4(a): the 8-puzzle by heuristic search]]

Practice questions written from the lessons, with worked answers:

- [[artificial-intelligence/question-bank#Simulated annealing: will it take the worse move? (from the lessons)|Simulated annealing: will it take the worse move?]]
- [[artificial-intelligence/question-bank#Two heuristics for one 8-puzzle state (from the lessons)|Two heuristics for one 8-puzzle state]]

Quick checks at the end of each lesson: [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search#Check your understanding|Heuristics and Heuristic Search]], [[artificial-intelligence/03-heuristic-search/03-greedy-best-first-search#Check your understanding|Greedy Best-First Search]], [[artificial-intelligence/03-heuristic-search/04-a-star-search-1#Check your understanding|A* Search 1: Cost So Far Plus Estimate to Go]], [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1#Check your understanding|Hill Climbing 1: Climbing to the Nearest Peak]], [[artificial-intelligence/03-heuristic-search/09-beam-search#Check your understanding|Beam Search]], [[artificial-intelligence/03-heuristic-search/10-simulated-annealing#Check your understanding|Simulated Annealing]].

## The minimax algorithm

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[artificial-intelligence/04-adversarial-search/01-games-as-search#MAX and MIN|MAX, MIN and the game tree]]** *(asked in past papers)*: MAX picks the move with the highest value, MIN the lowest, taking turns down the game tree.
- **[[artificial-intelligence/04-adversarial-search/02-minimax-1#The four steps|The four steps of minimax]]** *(asked in past papers)*: Build the tree, score the end states, back the values up, then pick the best move at the top.
- **[[artificial-intelligence/04-adversarial-search/03-nim#The game tree|Nim]]** *(asked in past papers)*: A small game worked fully with minimax, showing who wins with perfect play.
- **[[artificial-intelligence/04-adversarial-search/04-minimax-2#Evaluation functions|Evaluation functions]]**: When the tree is too big, the search is cut off and the positions are scored with an estimate.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Nim with 7 tokens (SSG 503, 2019/20)|Nim with 7 tokens (2019/20)]]
- [[artificial-intelligence/mock-exam-1#(a) Minimax and alpha-beta|2025/26 exam Q6(a): minimax and alpha-beta]]

Practice questions written from the lessons, with worked answers:

- [[artificial-intelligence/question-bank#Minimax and alpha-beta on a three-way choice (from the lessons)|Minimax and alpha-beta on a three-way choice]]

Quick checks at the end of each lesson: [[artificial-intelligence/04-adversarial-search/01-games-as-search#Check your understanding|Games as Search]], [[artificial-intelligence/04-adversarial-search/02-minimax-1#Check your understanding|Minimax 1: Choosing the Best Move]], [[artificial-intelligence/04-adversarial-search/03-nim#Check your understanding|Nim: Solving a Whole Game with Minimax]], [[artificial-intelligence/04-adversarial-search/04-minimax-2#Check your understanding|Minimax 2: Cost, Cut-offs and Evaluation Functions]].

## Alpha-beta pruning

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1#Alpha and beta|Alpha and beta]]** *(asked in past papers)*: Alpha is the best score MAX is sure of so far, and beta is the best MIN is sure of.
- **[[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1#Tracing the left side|Tracing alpha-beta on a tree]]** *(asked in past papers)*: Walking the tree left to right, a branch is cut as soon as alpha meets or passes beta.
- **[[artificial-intelligence/04-adversarial-search/06-alpha-beta-pruning-2#Changing the order|Why move order matters]]**: Looking at the best moves first lets alpha-beta cut far more branches.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Alpha-beta on the A–O tree (SSG 503, 2019/20)|Alpha-beta on the A–O tree (2019/20)]]
- [[artificial-intelligence/mock-exam-1#(b) Alpha-beta on a game tree|2025/26 exam Q6(b): alpha-beta on a game tree]]

Practice questions written from the lessons, with worked answers:

- [[artificial-intelligence/question-bank#Minimax and alpha-beta on a three-way choice (from the lessons)|Minimax and alpha-beta on a three-way choice]]

Quick checks at the end of each lesson: [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1#Check your understanding|Alpha-Beta Pruning 1: Skipping What Can't Matter]], [[artificial-intelligence/04-adversarial-search/06-alpha-beta-pruning-2#Check your understanding|Alpha-Beta Pruning 2: Move Ordering and How Much It Saves]].

## Pattern recognition

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/32-pattern-recognition-1#What pattern recognition is|What pattern recognition is]]** *(asked in past papers)*: Pattern recognition is sorting inputs into classes by the features they show.
- **[[machine-learning/06-classical-ml/32-pattern-recognition-1#The steps of pattern recognition|The steps of pattern recognition]]** *(asked in past papers)*: Collect the data, choose the features, choose the model, train the classifier, then evaluate it.
- **[[machine-learning/06-classical-ml/33-pattern-recognition-2#Worked example 1: a nearest-mean model|Statistical models and the nearest mean]]** *(asked in past papers)*: A new point goes to the class whose average point is closest.
- **[[machine-learning/06-classical-ml/34-pattern-recognition-3#Model 2: structural models|Structural and neural models]]**: Structural models describe a pattern by its parts and how they join; neural models learn the features themselves.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Classifying leaves by nearest neighbour and centroid (SSG 503, 2012/13, 2014/15)|Classifying leaves by nearest neighbour and centroid]]
- [[artificial-intelligence/mock-exam-1#(a) The pattern recognition system and its steps|2025/26 exam Q1(a): the pattern recognition system and its steps]]
- [[artificial-intelligence/mock-exam-1#(b) Design a plant disease detection system|2025/26 exam Q1(b): design a plant disease detection system]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/32-pattern-recognition-1#Check your understanding|Pattern Recognition 1: What It Is and the Steps]], [[machine-learning/06-classical-ml/33-pattern-recognition-2#Check your understanding|Pattern Recognition 2: The Four Phases and Statistical Models]], [[machine-learning/06-classical-ml/34-pattern-recognition-3#Check your understanding|Pattern Recognition 3: Structural and Neural Models]].

## Parametric and non-parametric training of pattern classifiers

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1#The standard definition|Parametric and non-parametric]]** *(asked in past papers)*: A parametric classifier assumes a fixed shape with a few numbers to learn; a non-parametric one lets the data decide the shape.
- **[[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2#Parametric in action: fit a Gaussian|A Gaussian against a Parzen window]]**: The same data classified both ways, showing when they disagree.
- **[[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3#The four test options|The four test options]]** *(asked in past papers)*: A classifier can be tested on its training set, a supplied test set, cross-validation or a percentage split.
- **[[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3#Measure 1: Cohen's kappa|Cohen's kappa]]** *(asked in past papers)*: Kappa measures how much better a classifier does than chance agreement.
- **[[machine-learning/06-classical-ml/38-parametric-and-non-parametric-classifiers-4#Measures 2 and 3: MAE and RMSE|MAE, RMSE and ROC area]]** *(asked in past papers)*: The other measures used to compare classifiers in the course's paper.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Question 2(f): parametric and non-parametric models (SSG 518 class test, 2026)|Class test 2026 Q2(f): parametric against non-parametric models]]
- [[artificial-intelligence/mock-exam-1#(a) Parametric versus non-parametric classifiers|2025/26 exam Q2(a): parametric against non-parametric classifiers]]
- [[artificial-intelligence/mock-exam-1#(b)(i) Use Training Set versus 10-fold cross-validation|2025/26 exam Q2(b)(i): training set against 10-fold cross-validation]]
- [[artificial-intelligence/mock-exam-1#(b)(ii) Reading the metrics|2025/26 exam Q2(b)(ii): reading the metrics]]

Quick checks at the end of each lesson: [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1#Check your understanding|Parametric and Non-Parametric Classifiers 1: The Course's Tree and Two Definitions]], [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2#Check your understanding|Parametric and Non-Parametric Classifiers 2: A Gaussian Against a Parzen Window]], [[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3#Check your understanding|Parametric and Non-Parametric Classifiers 3: Training, Testing and Kappa]], [[machine-learning/06-classical-ml/38-parametric-and-non-parametric-classifiers-4#Check your understanding|Parametric and Non-Parametric Classifiers 4: MAE, RMSE and the Paper's Results]].

## Self-organising systems

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/11-other-architectures/04-self-organising-systems-1#What a self-organising system is|What a self-organising system is]]** *(asked in past papers)*: A self-organising system is one where order appears from the parts acting on local rules, with no one in charge.
- **[[machine-learning/11-other-architectures/04-self-organising-systems-1#How it works: the three components|The three components]]** *(asked in past papers)*: Local interactions and feedback loops are how it happens, and emergence, order across the whole system, is the result.
- **[[machine-learning/11-other-architectures/04-self-organising-systems-1#Examples from nature and people|Examples from nature and people]]** *(asked in past papers)*: Birds in flight, magnetism, cellular automata, herds and groupthink are the examples to give, each with why it counts.
- **[[machine-learning/11-other-architectures/05-self-organising-systems-2#The self-organising map, in words|The self-organising map]]**: A self-organising map is a network whose nodes move toward the inputs they win, so similar inputs end up side by side.
- **[[machine-learning/11-other-architectures/06-self-organising-systems-3#Swarm intelligence|Swarm intelligence]]**: Swarm intelligence copies ants and birds to solve problems with many simple agents.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Self-organising systems (SSG 503, 2016/17, 2017/18, 2019/20)|Self-organising systems: three examples and why (2016/17, 2017/18, 2019/20)]]
- [[artificial-intelligence/question-bank#Question 1(c): three self-organising systems (SSG 518 class test, 2026)|Class test 2026 Q1(c): three self-organising systems]]

Quick checks at the end of each lesson: [[machine-learning/11-other-architectures/04-self-organising-systems-1#Check your understanding|Self-Organising Systems 1: Order Without a Boss]], [[machine-learning/11-other-architectures/05-self-organising-systems-2#Check your understanding|Self-Organising Systems 2: The Self-Organising Map]], [[machine-learning/11-other-architectures/06-self-organising-systems-3#Check your understanding|Self-Organising Systems 3: Swarms, Uses and Limits]].

## Rational decision making

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[machine-learning/11-other-architectures/07-rational-decision-making-1#What decision making is|What decision making is]]** *(asked in past papers)*: Decision making is choosing a course of action out of several alternatives, with the goal of getting the most benefit.
- **[[machine-learning/11-other-architectures/07-rational-decision-making-1#What rational decision making is|What rational decision making is]]** *(asked in past papers)*: A rational decision compares the costs and benefits of every option with logic and a set process, not feeling.
- **[[machine-learning/11-other-architectures/07-rational-decision-making-1#Two types of decision|Two types of decision]]** *(asked in past papers)*: Deciding "which one" picks one option from a list; deciding "how many" picks an amount.
- **[[machine-learning/11-other-architectures/07-rational-decision-making-1#Terms used in rational decision making|Marginal benefit and marginal cost]]** *(asked in past papers)*: Marginal benefit is the extra benefit of one more step, and marginal cost is the extra cost of that same step.
- **[[machine-learning/11-other-architectures/07-rational-decision-making-1#The net benefit rule|The net benefit rule]]** *(asked in past papers)*: For a "which one" choice, never pick a negative net benefit, and pick the highest positive one.
- **[[machine-learning/11-other-architectures/07-rational-decision-making-1#The marginal rule|The marginal rule]]** *(asked in past papers)*: For a "how many" choice, take one more step only while its marginal benefit is bigger than its marginal cost.
- **[[machine-learning/11-other-architectures/08-rational-decision-making-2#Step 5: evaluate the alternatives|The six-step model and weighted ranks]]** *(asked in past papers)*: Rank each option on each criterion, multiply by the weights and add; with rank 1 as best, the lowest total wins.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Question 2(a): decision making and its goal (SSG 518 class test, 2026)|Class test 2026 Q2(a): define decision making and its goals]]
- [[artificial-intelligence/question-bank#Question 2(b): the two types of decision (SSG 518 class test, 2026)|Class test 2026 Q2(b): two types of decision]]
- [[artificial-intelligence/question-bank#Question 2(c): the housing decision with new weights (SSG 518 class test, 2026)|Class test 2026 Q2(c): the housing decision with weights 0.9, 0.6, 0.3]]
- [[artificial-intelligence/question-bank#Question 2(d): marginal benefit and marginal cost (SSG 518 class test, 2026)|Class test 2026 Q2(d): marginal benefit against marginal cost]]
- [[artificial-intelligence/question-bank#Question 2(e): the option each type of decision chooses (SSG 518 class test, 2026)|Class test 2026 Q2(e): the option each type of decision chooses]]

Quick checks at the end of each lesson: [[machine-learning/11-other-architectures/07-rational-decision-making-1#Check your understanding|Rational Decision Making 1: Net Benefit and Marginal Analysis]], [[machine-learning/11-other-architectures/08-rational-decision-making-2#Check your understanding|Rational Decision Making 2: The Six-Step Model]].

## Information theory

What this topic is made of, in the order the lessons teach it. *(Asked in past papers)* marks the parts the question bank has questions on.

- **[[information-theory/01-what-information-is#Self-information|Self-information]]**: The information in one outcome is how surprising it is: rarer outcomes carry more bits.
- **[[information-theory/01-what-information-is#Entropy|Entropy]]** *(asked in past papers)*: Entropy is the average surprise of a random variable. It is the same formula as decision-tree entropy, applied to any variable, not only to class labels.
- **[[information-theory/01-what-information-is#The binary entropy function|The binary entropy function (a loaded coin)]]** *(asked in past papers)*: A fair coin has 1 bit of entropy, and the more loaded it is, the lower its entropy.
- **[[information-theory/02-entropy-joint-conditional-and-mutual#Joint entropy|Joint entropy]]** *(asked in past papers)*: Joint entropy is the entropy of two variables taken together, worked straight from the joint probability table.
- **[[information-theory/02-entropy-joint-conditional-and-mutual#Conditional entropy|Conditional entropy]]**: Conditional entropy is how uncertain one variable still is once you know the other.
- **[[information-theory/02-entropy-joint-conditional-and-mutual#Mutual information|Mutual information]]** *(asked in past papers)*: Mutual information is how much knowing one variable tells you about the other; information gain in decision trees is this same idea.

Past questions, with worked answers:

- [[artificial-intelligence/question-bank#Entropy from a joint table (SSG 503, 2019/20)|Find the entropy of a joint table (2019/20)]]
- [[artificial-intelligence/question-bank#Why a loaded coin has lower entropy (SSG 503, 2016/17, 2017/18)|Why a loaded coin has lower entropy (2016/17, 2017/18)]]
- [[artificial-intelligence/question-bank#Question 1(a): entropy in information theory (SSG 518 class test, 2026)|Class test 2026 Q1(a): what entropy is in information theory]]
- [[artificial-intelligence/question-bank#Question 1(b): entropy of a joint table (SSG 518 class test, 2026)|Class test 2026 Q1(b): entropy of a joint table]]
- [[artificial-intelligence/mock-exam-1#(a) Entropy|2025/26 exam Q5(a): entropy]]
- [[artificial-intelligence/mock-exam-1#(b) Mutual information|2025/26 exam Q5(b): mutual information]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[artificial-intelligence/mock-exam-1|Mock Exam 1: the real SSG 518 2025/26 paper]]
- [[artificial-intelligence/question-bank#SSG 518 class test (2026)|The 2026 SSG 518 class test]]
- [[artificial-intelligence/mock-exam-2|Mock Exam 2]]
- [[artificial-intelligence/mock-exam-3|Mock Exam 3]]
- [[artificial-intelligence/mock-exam-4|Mock Exam 4]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic marked *not written yet* has no lesson in the vault yet. The sub-topics under each topic come from its lessons; a topic whose lesson is still *Coming soon* gets its sub-topics once the lesson is written. *(Asked in past papers)* is only shown where a question bank has a question on it.

Back to [[old-unilag-systems-engineering/index|all courses]].
