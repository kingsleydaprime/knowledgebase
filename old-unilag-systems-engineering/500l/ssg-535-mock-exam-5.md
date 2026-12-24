---
id: c4f2b936-548f-483e-9ff9-6f8c1aec5dd0
kind: exam
minutes: 120
choose: 4
---

# SSG 535 Mock Exam 5

**Mock exam 5 is the last full practice paper in the format of the real 2025/26 SSG 535 exam, with new questions.**

It mixes the whole course the way a real paper does, including the topics from section 11 (self-organising maps, rational decision making, reinforcement learning and recommenders). Take it last, closed book, on paper, with a calculator, in one go.

**Instructions:** there are **6 questions**. Answer **any 4**. Each question carries 15 marks, so the paper is out of **60 marks**. Time allowed: **2 hours**; a mock exam can't be paused. Show your working: most of the marks are for the steps, not the final number. The worked answers and marking scheme open after you hand in; mark yourself against them honestly.

## Question 1

A teacher recorded whether students came to an optional Saturday class:

| Student | Distance | Exam soon | Weather | Attends |
| --- | --- | --- | --- | --- |
| 1 | Near | Yes | Sunny | Yes |
| 2 | Near | No | Sunny | Yes |
| 3 | Far | Yes | Sunny | Yes |
| 4 | Far | No | Rainy | No |
| 5 | Near | Yes | Rainy | Yes |
| 6 | Far | No | Sunny | No |
| 7 | Far | Yes | Rainy | Yes |
| 8 | Far | No | Rainy | No |
| 9 | Far | Yes | Sunny | Yes |
| 10 | Near | Yes | Sunny | Yes |

### (a) Pruning
<!-- q: open id="08495621" marks="3" -->

Why do decision trees overfit, and what is pruning? Distinguish pre-pruning from post-pruning. (3 marks)

<details><summary>Solution</summary>

- **Why they overfit (1 mark).** A tree can keep splitting until every leaf is pure, so it ends up with leaves that hold one or two training examples and learns their noise.
- **Pruning (1 mark).** Cutting the tree back, removing branches that add little, so it generalises better to new data.
- **Pre- and post-pruning (1 mark).** Pre-pruning stops growth early, with rules such as a maximum depth or a minimum number of examples per leaf. Post-pruning grows the full tree first, then removes the branches that don't improve the score on validation data.

**Revise:** [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]].

</details>

### (b) Build the tree with information gain
<!-- q: open id="3c9d36b0" marks="12" -->

Using entropy and information gain, find the best attribute for the root of a decision tree that predicts *Attends* from the table above, and build the whole tree. (12 marks)

<details><summary>Solution</summary>

**Step 1: entropy of the whole data (1 mark).** 7 Yes, 3 No.

$$\text{Entropy}(S) = -\tfrac{7}{10}\log_2\tfrac{7}{10} - \tfrac{3}{10}\log_2\tfrac{3}{10} \approx 0.3602 + 0.5211 = 0.8813$$

**Step 2: information gain of each attribute (6 marks, 2 each).**

**Distance.** Near (students 1, 2, 5, 10): 4 Yes, 0 No, entropy 0. Far (3, 4, 6, 7, 8, 9): 3 Yes, 3 No, entropy 1.

$$\text{Gain}(\text{Distance}) = 0.8813 - \left(\tfrac{4}{10} \times 0 + \tfrac{6}{10} \times 1\right) = 0.2813$$

**Exam soon.** Yes (1, 3, 5, 7, 9, 10): 6 Yes, 0 No, entropy 0. No (2, 4, 6, 8): 1 Yes, 3 No, entropy $-\tfrac14\log_2\tfrac14 - \tfrac34\log_2\tfrac34 \approx 0.8113$.

$$\text{Gain}(\text{Exam soon}) = 0.8813 - \left(\tfrac{6}{10} \times 0 + \tfrac{4}{10} \times 0.8113\right) \approx 0.5568$$

**Weather.** Sunny (1, 2, 3, 6, 9, 10): 5 Yes, 1 No, entropy $\approx 0.6500$. Rainy (4, 5, 7, 8): 2 Yes, 2 No, entropy 1.

$$\text{Gain}(\text{Weather}) = 0.8813 - \left(\tfrac{6}{10} \times 0.6500 + \tfrac{4}{10} \times 1\right) \approx 0.0913$$

**Step 3: the root (1 mark).** The biggest gain is **Exam soon (0.5568)**. Its Yes branch is pure: **Exam soon = Yes → Attends**.

**Step 4: the No branch (3 marks).** Students 2, 4, 6, 8: 1 Yes, 3 No, entropy 0.8113.

- **Distance:** Near (student 2): Yes, pure. Far (4, 6, 8): all No, pure. Gain $= 0.8113 - 0 = 0.8113$.
- **Weather:** Sunny (2, 6): 1 Yes, 1 No, entropy 1. Rainy (4, 8): both No, entropy 0. Gain $= 0.8113 - \tfrac24 \times 1 = 0.3113$.

Distance wins, and both its branches are pure, so the tree is finished.

**Step 5: the tree (1 mark).**

![The Saturday class tree built with information gain: Exam soon at the root; Yes gives Yes; No goes to Distance (Near gives Yes, Far gives No). Weather is never used.](../../machine-learning/images/paper-ml-m4-saturday-tree.svg)

As rules: **if an exam is soon, the student attends; if not, they attend only if they live near.** Weather isn't used.

**What to check in your drawing:** Exam soon at the root; its Yes branch ends in an Attends = Yes leaf; its No branch leads to a Distance node with Near → Yes and Far → No; every branch is labelled.

**Revise:** [[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]], [[machine-learning/06-classical-ml/15-decision-trees-7|Decision Trees 7]].

</details>

## Question 2

### (a) Five regression metrics
<!-- q: open id="fcf06ef7" marks="11" -->

A model predicts the daily number of plates a canteen sells:

| Day | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Actual | 50 | 40 | 60 | 80 | 70 | 100 |
| Predicted | 45 | 44 | 63 | 72 | 70 | 106 |

Calculate the MAE, MSE, RMSE, R² and MAPE. (11 marks)

<details><summary>Solution</summary>

**Step 1: the errors (1 mark).** Actual − predicted: 5, −4, −3, 8, 0, −6.

**MAE (2 marks).** $\frac{5 + 4 + 3 + 8 + 0 + 6}{6} = \frac{26}{6} \approx 4.33$ plates.

**MSE (2 marks).** Squares: 25, 16, 9, 64, 0, 36, adding to 150. $\text{MSE} = \frac{150}{6} = 25$.

**RMSE (1 mark).** $\sqrt{25} = 5$ plates.

**R² (3 marks).** The mean of the actual values is $\frac{400}{6} \approx 66.67$. The total sum of squares, $\sum(A_i - \bar A)^2$, is about 2333.33. So

$$R^2 = 1 - \frac{\sum(A_i - P_i)^2}{\sum(A_i - \bar A)^2} = 1 - \frac{150}{2333.33} \approx 0.936$$

**MAPE (2 marks).** Percentage errors $\left|\frac{A_i - P_i}{A_i}\right| \times 100$: 10%, 10%, 5%, 10%, 0%, 6%. Mean: $\frac{41}{6} \approx 6.83\%$.

**Revise:** [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]].

</details>

### (b) Reading the metrics
<!-- q: open id="d6d5e24e" marks="4" -->

A canteen forecast model has MAE 4.33 plates, RMSE 5 plates, R² 0.936 and MAPE 6.83%. Interpret these four numbers for the canteen manager, and say why the RMSE is bigger than the MAE. (4 marks)

<details><summary>Solution</summary>

1. **MAE (1 mark):** on a typical day the forecast is about 4 plates off.
2. **RMSE bigger (1 mark):** squaring the errors before averaging weights big misses more heavily, so RMSE is always at least the MAE. Here the 8-plate miss on day 4 pulls it up to 5. The closer the two are, the more evenly spread the errors.
3. **R² (1 mark):** the model explains about 94% of the day-to-day variation in sales, much better than always predicting the average.
4. **MAPE (1 mark):** the forecast is off by about 7% of the day's sales on average. The manager can cook to the forecast and add a buffer of about 7–10%.

**Revise:** [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]].

</details>

## Question 3

### (a) Log loss
<!-- q: open id="5ed17a0e" marks="8" -->

Two models give the probability of class 1 for four test cases whose true classes are 1, 0, 1, 1:

| Case | True class | Model X | Model Y |
| --- | --- | --- | --- |
| 1 | 1 | 0.9 | 0.6 |
| 2 | 0 | 0.2 | 0.4 |
| 3 | 1 | 0.7 | 0.95 |
| 4 | 1 | 0.6 | 0.1 |

Using natural logarithms, calculate each model's log loss, $-\frac{1}{N}\sum \ln(\text{probability given to the true class})$. Which model is better, and what does case 4 show about log loss? (8 marks)

<details><summary>Solution</summary>

The probability given to the true class is $p$ when the class is 1, and $1 - p$ when it is 0.

**Model X (3 marks).** True-class probabilities 0.9, 0.8, 0.7, 0.6. Losses: $-\ln 0.9 \approx 0.105$, $-\ln 0.8 \approx 0.223$, $-\ln 0.7 \approx 0.357$, $-\ln 0.6 \approx 0.511$. Log loss $= \frac{1.196}{4} \approx 0.299$.

**Model Y (3 marks).** True-class probabilities 0.6, 0.6, 0.95, 0.1. Losses: 0.511, 0.511, 0.051, $-\ln 0.1 \approx 2.303$. Log loss $= \frac{3.376}{4} \approx 0.844$.

**Which is better (1 mark).** Model X: lower log loss is better, and 0.299 is much lower than 0.844.

**Case 4 (1 mark).** Model Y was confident and wrong, giving the true class only 0.1. That one case costs 2.303, more than all of X's losses together. Log loss punishes confident mistakes very heavily, which is why it's used when the probabilities themselves matter, not just the predicted class.

**Revise:** [[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]] (log loss).

</details>

### (b) Many trees
<!-- q: open id="7d49dc2f" marks="7" -->

On the same data, a single deep decision tree scores 100% training accuracy and 72% test accuracy, and a random forest scores 96% training and 85% test accuracy. Explain the result. Describe how a random forest is built, and contrast bagging with boosting. (7 marks)

<details><summary>Solution</summary>

1. **The result (2 marks).** The single tree overfits: perfect on training data, 28 points worse on test data. The forest's gap is only 11 points and its test score is 13 points higher, because averaging many trees cancels out much of each tree's overfitting (it lowers the variance).
2. **A random forest (2 marks).** Build many decision trees, each on a bootstrap sample of the data (rows drawn at random with replacement), and at each split let the tree consider only a random subset of the features. Predict by majority vote (or by averaging, for regression). The two kinds of randomness make the trees different, so their mistakes don't all agree.
3. **Bagging vs boosting (3 marks).** Bagging (as in random forests) trains the models independently, in parallel, on different samples, and averages them; it mainly reduces variance. Boosting (as in gradient boosting) trains models one after another, each one fixing the errors of those before it, and adds them up; it mainly reduces bias, and is usually the strongest choice on tabular data, but it's easier to overfit and needs careful tuning.

**Revise:** [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]] (random forests, gradient boosting, bagging vs boosting).

</details>

## Question 4

### (a) Self-organising systems
<!-- q: open id="dbb7fcbb" marks="4" -->

What is a self-organising system? Name and explain the three components of a self-organising system, and give one example from nature and one from AI. (4 marks)

<details><summary>Solution</summary>

- **Definition (1 mark).** A system in which order emerges from many simple parts acting on local rules, with no central controller telling them what to do.
- **Three components (2 marks).** **Local interactions:** each part acts only on what its neighbours are doing now. **Feedback loops:** positive feedback spreads and strengthens a pattern, negative feedback keeps it stable, and the system needs both. **Emergence:** the pattern that appears at the level of the whole system. The first two are the mechanism; emergence is the result.
- **Examples (1 mark).** Nature: ants finding the shortest path to food with pheromone trails, or a flock of birds. AI: the self-organising map, or swarm algorithms such as ant colony and particle swarm optimisation.

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

### (b) One SOM step
<!-- q: open id="ecf9aab5" marks="7" -->

A self-organising map is a chain of three nodes: node 1 at $(2, 6)$, node 2 at $(4, 4)$ and node 3 at $(6, 2)$; node 2 is the neighbour of both others. A data point $x = (5, 5)$ arrives. The winner moves with rate 0.4 and its neighbours with rate 0.2, using $w \leftarrow w + \text{rate} \times (x - w)$. Find the winner and the new position of every node. (7 marks)

<details><summary>Solution</summary>

**Finding the winner (3 marks).** Squared distances to $(5, 5)$:

| Node | Weight | Squared distance |
| --- | --- | --- |
| 1 | (2, 6) | 9 + 1 = 10 |
| 2 | (4, 4) | 1 + 1 = 2 |
| 3 | (6, 2) | 1 + 9 = 10 |

**Node 2 wins.** (The smallest squared distance is also the smallest distance, so no square root is needed.)

**Moving the nodes (4 marks).**

1. Node 2, rate 0.4: $(4, 4) + 0.4 \times (1, 1) = (4.4, 4.4)$.
2. Node 1, rate 0.2: $(2, 6) + 0.2 \times (3, -1) = (2.6, 5.8)$.
3. Node 3, rate 0.2: $(6, 2) + 0.2 \times (-1, 3) = (5.8, 2.6)$.

The whole chain bends towards $x$, the winner the most. Over many points, with the rate and neighbourhood shrinking, the chain spreads out over the data in order.

**Revise:** [[machine-learning/11-other-architectures/05-self-organising-systems-2|Self-Organising Systems 2]] (a SOM step by hand).

</details>

### (c) Swarm intelligence
<!-- q: open id="14bd4d57" marks="4" -->

Explain swarm intelligence, and describe how ant colony optimisation finds a short route. Give one advantage and one challenge of self-organising methods. (4 marks)

<details><summary>Solution</summary>

- **Swarm intelligence (1 mark).** Many simple agents, each following local rules, together solve a problem none of them could solve alone.
- **Ant colony optimisation (2 marks).** Artificial ants walk routes and lay "pheromone" on the edges they use, more on shorter routes. Later ants prefer edges with more pheromone, and the pheromone evaporates over time, so short routes get stronger and long ones fade. The colony converges on a short route.
- **Advantage and challenge (1 mark).** Advantage: robust and scalable, with no single point of failure, and it adapts when things change. Challenge: hard to predict, tune or prove correct, and it can settle on a good-but-not-best answer.

**Revise:** [[machine-learning/11-other-architectures/06-self-organising-systems-3|Self-Organising Systems 3]].

</details>

## Question 5

### (a) The rational decision-making model
<!-- q: open id="45fdd581" marks="9" -->

A student is choosing a laptop by the rational decision-making model, with three criteria: battery life (B), price (P) and performance (Pe). She compares them in pairs; in the table each cell compares the row's criterion with the column's, and +1 means the column criterion matters more:

| | B | P | Pe |
| --- | --- | --- | --- |
| **B** | | −1 | −1 |
| **P** | +1 | | −1 |
| **Pe** | +1 | +1 | |

She turns the order into weights 0.5, 0.3 and 0.2, and ranks three laptops on each criterion (1 = best):

| Laptop | Battery | Price | Performance |
| --- | --- | --- | --- |
| A | 1 | 3 | 2 |
| B | 3 | 1 | 1 |
| C | 2 | 2 | 3 |

List the six steps of the model. Total the comparison table, say which criterion gets which weight, and find the laptop she should choose. (9 marks)

<details><summary>Solution</summary>

**The six steps (3 marks):** define the problem; identify the decision criteria; allocate weights to the criteria; develop the alternatives; evaluate the alternatives; select the best alternative.

**Totals (2 marks).** Add each column: B $= +1 + 1 = +2$, P $= -1 + 1 = 0$, Pe $= -1 - 1 = -2$. So battery matters most, then price, then performance: **B = 0.5, P = 0.3, Pe = 0.2**.

**Weighted scores (3 marks).** Multiply each rank by its weight and add; because rank 1 is best, the lowest total wins.

| Laptop | B (0.5) | P (0.3) | Pe (0.2) | Total |
| --- | --- | --- | --- | --- |
| A | 0.5 | 0.9 | 0.4 | **1.8** |
| B | 1.5 | 0.3 | 0.2 | 2.0 |
| C | 1.0 | 0.6 | 0.6 | 2.2 |

**Choice (1 mark).** **Laptop A (1.8).** It's the most expensive, but it wins on battery life, the criterion she said matters most.

**Revise:** [[machine-learning/11-other-architectures/08-rational-decision-making-2|Rational Decision Making 2]].

</details>

### (b) Marginal analysis
<!-- q: open id="5887cab9" marks="6" -->

A restaurant is deciding how many extra delivery riders to hire for weekends. Each rider costs ₦12,000 a weekend. The extra profit each additional rider brings is ₦30,000 for the first, ₦22,000 for the second, ₦15,000 for the third and ₦9,000 for the fourth. State the marginal rule, decide how many riders to hire, and give the total net benefit. Why does the extra profit fall with each rider? (6 marks)

<details><summary>Solution</summary>

**The rule (1 mark).** Take one more step only while its marginal benefit is bigger than its marginal cost.

**The table (2 marks).**

| Rider | Marginal benefit | Marginal cost | Net |
| --- | --- | --- | --- |
| 1st | ₦30,000 | ₦12,000 | +₦18,000 |
| 2nd | ₦22,000 | ₦12,000 | +₦10,000 |
| 3rd | ₦15,000 | ₦12,000 | +₦3,000 |
| 4th | ₦9,000 | ₦12,000 | −₦3,000 |

**Decision (2 marks).** Hire **3 riders**; the fourth costs ₦3,000 more than it brings. Total net benefit: $18{,}000 + 10{,}000 + 3{,}000 = $ **₦31,000** a weekend.

**Why it falls (1 mark).** Diminishing returns: the first rider clears the backlog of orders, and each extra rider has fewer waiting orders left to deliver.

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]] (marginal analysis).

</details>

## Question 6

### (a) Four kinds of learning
<!-- q: open id="2ac57419" marks="6" -->

For each task, name the kind of learning (supervised, unsupervised, semi-supervised, self-supervised or reinforcement) and say why: (i) predicting house prices from 5,000 past sales with their prices; (ii) grouping a shop's customers with no labels at all; (iii) a scam-SMS filter trained on 200 labelled messages and 50,000 unlabelled ones; (iv) a language model that learns by predicting the next word of millions of web pages; (v) a robot learning to walk by being rewarded for distance travelled; (vi) sorting news articles into topics nobody has named yet. (6 marks)

<details><summary>Solution</summary>

One mark each:

1. **Supervised:** every example has the answer (the price), and the model learns input → answer.
2. **Unsupervised:** no labels; the model finds groups (clustering) on its own.
3. **Semi-supervised:** a few labelled examples and many unlabelled ones, used together (for example, self-training labels the confident unlabelled messages and retrains).
4. **Self-supervised:** the labels come from the data itself: hide the next word, then predict it. No human labels needed.
5. **Reinforcement:** no right answers, only a reward signal for the robot's actions, learned by trial and error.
6. **Unsupervised:** the topics aren't known in advance, so the model must discover the groups.

**Revise:** [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]] to [[machine-learning/01-foundations-of-ml/07-types-of-learning-4|Types of Learning 4]].

</details>

### (b) Reinforcement learning
<!-- q: open id="72bff2d1" marks="5" -->

Explain the reinforcement learning paradigm, defining agent, environment, state, action, reward and policy, using a game-playing agent as your example. What is the exploration–exploitation trade-off? (5 marks)

<details><summary>Solution</summary>

- **The paradigm (1 mark).** An agent learns by acting and seeing the results, not from labelled answers. It tries to collect as much reward as possible over time.
- **The terms (3 marks, half a mark each).** The **agent** is the player program. The **environment** is the game. The **state** is the current position on the board. An **action** is a move. The **reward** is the signal after a move (+1 for a win, −1 for a loss, 0 otherwise). The **policy** is the agent's rule for choosing an action in each state, and learning means improving it.
- **Exploration vs exploitation (1 mark).** Exploiting means playing the move it currently thinks is best; exploring means trying other moves that might turn out better. Only exploiting can get stuck on a mediocre strategy; only exploring never cashes in, so the agent must balance the two.

**Revise:** [[machine-learning/11-other-architectures/03-reinforcement-learning|Reinforcement Learning]].

</details>

### (c) Recommendation systems
<!-- q: open id="342b9308" marks="4" -->

Contrast collaborative filtering with content-based filtering, explain the cold-start problem, and say what the feedback-loop problem of recommenders is. (4 marks)

<details><summary>Solution</summary>

1. **Collaborative filtering (1 mark):** "users like you also liked". It recommends what similar users chose, using only the pattern of who liked what, with no knowledge of the items themselves.
2. **Content-based filtering (1 mark):** "similar to what you liked". It recommends items whose features (genre, ingredients, author) match items the user already liked.
3. **Cold start (1 mark):** a new user or a new item has no history, so collaborative filtering has nothing to go on. Content-based features, popular items, or asking the user a few questions help.
4. **Feedback loop (1 mark):** the system only learns from what it showed, so it keeps recommending what is already popular or what the user already saw. That narrows choices and hides new items, unless it deliberately mixes in some exploration.

**Revise:** [[machine-learning/11-other-architectures/02-recommendation-systems|Recommendation Systems]].

</details>

## About this paper

New questions in the exact format of the 2025/26 SSG 535 exam: six 15-mark questions, any four, in 2 hours, mixing the whole course: decision trees with information gain and ensembles, regression metrics and log loss, self-organising systems, rational decision making, the kinds of learning, reinforcement learning and recommenders. Every number in the worked answers, and the tree picture, is computed and checked by `scripts/diagrams/ml_papers.py` (its `mock5()` function).
