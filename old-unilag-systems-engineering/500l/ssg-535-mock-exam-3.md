---
id: b727e6b5-2f4f-41a6-aff1-b121e5dedf53
kind: exam
minutes: 120
choose: 4
---

# SSG 535 Mock Exam 3

**Mock exam 3 is a full practice paper in the format of the real 2025/26 SSG 535 exam, with new questions.**

Take it after Mocks 1 and 2, when you've finished the classic models and model evaluation (sections 05 and 06), closed book, on paper, with a calculator, in one go.

**Instructions:** there are **6 questions**. Answer **any 4**. Each question carries 15 marks, so the paper is out of **60 marks**. Time allowed: **2 hours**; a mock exam can't be paused. Show your working: most of the marks are for the steps, not the final number. The worked answers and marking scheme open after you hand in; mark yourself against them honestly.

## Question 1

A food vendor recorded, over 10 days, whether a customer ordered jollof rice for delivery:

| Day | Weather | Day type | Payday week | Orders delivery |
| --- | --- | --- | --- | --- |
| 1 | Sunny | Weekend | Yes | Yes |
| 2 | Rainy | Weekend | Yes | Yes |
| 3 | Sunny | Weekday | Yes | No |
| 4 | Rainy | Weekday | Yes | No |
| 5 | Sunny | Weekend | No | No |
| 6 | Rainy | Weekend | No | No |
| 7 | Sunny | Weekday | No | No |
| 8 | Rainy | Weekday | Yes | No |
| 9 | Sunny | Weekend | Yes | Yes |
| 10 | Rainy | Weekday | No | No |

### (a) Gini impurity
<!-- q: open id="d54f3f25" marks="3" -->

What does the Gini impurity of a node measure? Give its formula, its value for a pure node, and say how the Gini Index is used to choose a split, compared with information gain. (3 marks)

<details><summary>Solution</summary>

1. **What it measures (1 mark).** The probability of labelling a randomly chosen example wrongly, if you labelled it at random according to the class proportions in the node. It measures how mixed the node is.
2. **Formula and pure node (1 mark).** $G = 1 - \sum_i p_i^2$, where $p_i$ is the fraction of examples in class $i$. A pure node (one class) has $G = 0$.
3. **Choosing a split (1 mark).** The Gini Index of an attribute is the weighted average of the Gini impurity of its branches, weighted by the fraction of examples in each. Choose the attribute with the **smallest** Gini Index. Information gain works the other way round: choose the **largest** drop in entropy. Gini is what CART uses, and needs no logarithms.

**Revise:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5: Gini Impurity and the Weekend Root Node]].

</details>

### (b) Build the tree
<!-- q: open id="cd4dc14a" marks="12" -->

Using the Gini Index, find the best attribute for the root node of a decision tree that predicts *Orders delivery* from the table above, and build the whole tree. (12 marks)

<details><summary>Solution</summary>

**Step 1: the whole dataset (1 mark).** Yes = 3 (days 1, 2, 9), No = 7.

$$G(S) = 1 - (0.3^2 + 0.7^2) = 1 - 0.58 = 0.42$$

**Step 2: the Gini Index of each attribute (6 marks, 2 each).**

**Weather.** Sunny (days 1, 3, 5, 7, 9): 2 Yes, 3 No, $G = 1 - (0.4^2 + 0.6^2) = 0.48$. Rainy (days 2, 4, 6, 8, 10): 1 Yes, 4 No, $G = 1 - (0.2^2 + 0.8^2) = 0.32$.

$$\text{Gini}(\text{Weather}) = \tfrac{5}{10}(0.48) + \tfrac{5}{10}(0.32) = 0.40$$

**Day type.** Weekend (days 1, 2, 5, 6, 9): 3 Yes, 2 No, $G = 1 - (0.6^2 + 0.4^2) = 0.48$. Weekday (days 3, 4, 7, 8, 10): 0 Yes, 5 No, $G = 0$ (pure).

$$\text{Gini}(\text{Day type}) = \tfrac{5}{10}(0.48) + \tfrac{5}{10}(0) = 0.24$$

**Payday week.** Yes (days 1, 2, 3, 4, 8, 9): 3 Yes, 3 No, $G = 1 - (0.5^2 + 0.5^2) = 0.5$. No (days 5, 6, 7, 10): 0 Yes, 4 No, $G = 0$.

$$\text{Gini}(\text{Payday}) = \tfrac{6}{10}(0.5) + \tfrac{4}{10}(0) = 0.30$$

**Step 3: the root (1 mark).** The smallest is **Day type, 0.24**, so it is the root. Its Weekday branch is pure: **Weekday → No**.

**Step 4: the Weekend branch (3 marks).** Five days remain (1, 2, 5, 6, 9): 3 Yes, 2 No, $G = 0.48$.

- **Payday:** Yes (days 1, 2, 9): all Yes, $G = 0$. No (days 5, 6): all No, $G = 0$. Gini Index $= 0$.
- **Weather:** Sunny (days 1, 5, 9): 2 Yes, 1 No, $G = 1 - (\tfrac49 + \tfrac19) = \tfrac49 \approx 0.444$. Rainy (days 2, 6): 1 Yes, 1 No, $G = 0.5$. Gini Index $= \tfrac35(0.444) + \tfrac25(0.5) \approx 0.467$.

Payday has the smaller index (0), and both its branches are pure, so the tree stops there.

**Step 5: the tree (1 mark).**

![The jollof delivery tree built with the Gini Index: Day at the root; Weekday gives No; Weekend goes to Payday (Yes gives Yes, No gives No). Weather is never used.](../../machine-learning/images/paper-ml-m2-jollof-tree.svg)

As rules: **if it is a weekday, No; if it is a weekend in a payday week, Yes; if it is a weekend outside a payday week, No.** Weather isn't needed at all.

**What to check in your drawing:** Day type at the root; Weekday ends in a No leaf; Weekend leads to a Payday node with a Yes leaf (Payday = Yes) and a No leaf (Payday = No); every branch is labelled with its value.

**Revise:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5: Gini Impurity and the Weekend Root Node]] and [[machine-learning/06-classical-ml/14-decision-trees-6|Decision Trees 6: The Weekend Decision, Growing the Branches]].

</details>

## Question 2

A phone company trains a multinomial naive Bayes filter on seven text messages:

| Message | Class |
| --- | --- |
| win cash now | Scam |
| claim cash prize now | Scam |
| win prize | Scam |
| see you now | Normal |
| send the cash | Normal |
| see you at church | Normal |
| call me now | Normal |

### (a) The naive assumption
<!-- q: open id="4628c181" marks="3" -->

What is the "naive" assumption in naive Bayes, and why does it make the classifier fast to train? Name the three common kinds of naive Bayes classifier and the data each suits. (3 marks)

<details><summary>Solution</summary>

1. **The assumption (1 mark).** Given the class, every feature is independent of every other. For text: once you know a message is a scam, seeing "win" tells you nothing more about whether "cash" appears. It's rarely true, but the classifier still works well.
2. **Why it's fast (1 mark).** Because of the assumption, $P(\text{all words} \mid \text{class})$ is just the product of each word's own $P(\text{word} \mid \text{class})$, so training is only counting, done in one pass through the data.
3. **The three kinds (1 mark):** Gaussian (continuous features assumed normally distributed), multinomial (counts, such as word counts in text) and Bernoulli (yes/no features, such as whether a word appears).

**Revise:** [[machine-learning/06-classical-ml/17-naive-bayes-1|Naive Bayes 1]].

</details>

### (b) Classify a new message
<!-- q: open id="3f829ed6" marks="9" -->

Using the seven training messages in the table above, with add-one (Laplace) smoothing, classify the new message **"win cash now"**. Show the priors, the vocabulary size, each word's likelihood in each class, and both scores. (9 marks)

<details><summary>Solution</summary>

**Step 1: priors (1 mark).** 3 of the 7 messages are Scam and 4 are Normal: $P(\text{Scam}) = \tfrac37$, $P(\text{Normal}) = \tfrac47$.

**Step 2: counts (2 marks).**

- The vocabulary (different words in all messages) has **13 words**: win, cash, now, claim, prize, see, you, send, the, at, church, call, me.
- Scam words: win 2, cash 2, now 2, claim 1, prize 2: **9 words** in all.
- Normal words: see 2, you 2, now 2, send 1, the 1, cash 1, at 1, church 1, call 1, me 1: **13 words** in all.

**Step 3: likelihoods with add-one smoothing (3 marks).** $P(w \mid c) = \frac{\text{count of } w \text{ in } c + 1}{\text{words in } c + 13}$.

| Word | Scam | Normal |
| --- | --- | --- |
| win | $\frac{2 + 1}{9 + 13} = \frac{3}{22}$ | $\frac{0 + 1}{13 + 13} = \frac{1}{26}$ |
| cash | $\frac{3}{22}$ | $\frac{1 + 1}{26} = \frac{2}{26}$ |
| now | $\frac{3}{22}$ | $\frac{2 + 1}{26} = \frac{3}{26}$ |

**Step 4: scores (2 marks).**

$$\text{Scam: } \tfrac37 \times \left(\tfrac{3}{22}\right)^3 = \tfrac{81}{74536} \approx 0.001087$$

$$\text{Normal: } \tfrac47 \times \tfrac{1}{26} \times \tfrac{2}{26} \times \tfrac{3}{26} = \tfrac{3}{15379} \approx 0.000195$$

**Step 5: decision (1 mark).** Scam's score is about 5.6 times bigger, so the message is classified **Scam**. Dividing each score by their sum gives $P(\text{Scam} \mid \text{message}) \approx 0.85$.

**Revise:** [[machine-learning/06-classical-ml/19-naive-bayes-3|Naive Bayes 3]].

</details>

### (c) Why smoothing
<!-- q: open id="06023add" marks="3" -->

In the seven training messages above, "win" never appears in a Normal message. What would $P(\text{win} \mid \text{Normal})$ be without smoothing, what would that do to the Normal score of any message containing "win", and why is that a problem? (3 marks)

<details><summary>Solution</summary>

- Without smoothing, $P(\text{win} \mid \text{Normal}) = \frac{0}{13} = 0$ (1 mark).
- The Normal score is a product, so one zero makes the whole score 0: any message with "win" in it could never be classified Normal, whatever its other words say (1 mark).
- That is a problem because a real message such as "you win, see you at church now" would be thrown into Scam on one word seen in training only in scams. Add-one smoothing makes an unseen word unlikely, not impossible (1 mark).

**Revise:** [[machine-learning/06-classical-ml/19-naive-bayes-3|Naive Bayes 3]] (add-one smoothing).

</details>

## Question 3

A shop wants to predict whether a customer will join its loyalty scheme, from their age (years) and the number of visits per month. Six past customers:

| Customer | Age | Visits | Joined |
| --- | --- | --- | --- |
| A | 24 | 3 | No |
| B | 28 | 6 | Yes |
| C | 35 | 5 | Yes |
| D | 32 | 1 | No |
| E | 22 | 5 | No |
| F | 38 | 2 | Yes |

A new customer is 30 years old and visits 4 times a month.

### (a) Two distance measures
<!-- q: open id="0d338469" marks="7" -->

Compute the Euclidean and the Manhattan distance from the new customer (30, 4) to each of the six customers in the table above. Predict whether the new customer joins with KNN for $k = 1$ and $k = 3$, using each distance. (7 marks)

<details><summary>Solution</summary>

**Distances (4 marks).** Euclidean $= \sqrt{(\Delta \text{age})^2 + (\Delta \text{visits})^2}$; Manhattan $= |\Delta \text{age}| + |\Delta \text{visits}|$.

| Customer | Δage, Δvisits | Euclidean | Manhattan | Joined |
| --- | --- | --- | --- | --- |
| A | −6, −1 | 6.08 | 7 | No |
| B | −2, 2 | 2.83 | 4 | Yes |
| C | 5, 1 | 5.10 | 6 | Yes |
| D | 2, −3 | 3.61 | 5 | No |
| E | −8, 1 | 8.06 | 9 | No |
| F | 8, −2 | 8.25 | 10 | Yes |

**Predictions (3 marks).** Both distances put the customers in the same order: B, D, C, A, E, F.

- $k = 1$: the nearest is B, so **Yes**.
- $k = 3$: B (Yes), D (No), C (Yes): two votes to one, so **Yes**.

**Revise:** [[machine-learning/06-classical-ml/06-distance-measures|Distance Measures]], [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

</details>

### (b) Scaling the features
<!-- q: open id="8934771a" marks="5" -->

In the table above, age is measured in years (a spread of 16) and visits per month have a spread of only 5. Rescale age by dividing it by 10, so the new customer is at (3.0, 4) and customer A at (2.4, 3), and so on. Recompute the Euclidean distances, give the new $k = 3$ prediction, and explain what this shows. (5 marks)

<details><summary>Solution</summary>

**New distances (2 marks).**

| Customer | Scaled point | Euclidean to (3.0, 4) | Joined |
| --- | --- | --- | --- |
| A | (2.4, 3) | 1.17 | No |
| B | (2.8, 6) | 2.01 | Yes |
| C | (3.5, 5) | 1.12 | Yes |
| D | (3.2, 1) | 3.01 | No |
| E | (2.2, 5) | 1.28 | No |
| F | (3.8, 2) | 2.15 | Yes |

**New prediction (1 mark).** The three nearest are now C (Yes), A (No), E (No), so the vote flips to **No**.

**What it shows (2 marks).** KNN only sees distances, so the feature with the biggest numbers decides them. In years, age differences (up to 8) swamped visit differences (up to 3), and visits hardly counted. After rescaling both matter, and the answer changes. That's why features are scaled (for example standardised, or min–max scaled) before KNN, and the scaler is fitted on the training data only.

**Revise:** [[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|K-Nearest Neighbours 4]], [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]] (the scaler).

</details>

### (c) A lazy learner
<!-- q: open id="d3b37d89" marks="3" -->

Why is KNN called a lazy learner? Why is $k$ usually chosen to be odd for two classes, and what happens when $k$ is too small or too large? (3 marks)

<details><summary>Solution</summary>

- **Lazy (1 mark):** it does no work at training time; it just stores the data. All the work, finding the nearest neighbours, happens at prediction time, so predictions are slow on big datasets.
- **Odd $k$ (1 mark):** with two classes an odd $k$ can't give a tied vote.
- **Too small or too large (1 mark):** a very small $k$ (like 1) follows every noisy point and overfits; a very large $k$ smooths too much and drifts towards the majority class, underfitting. Choose $k$ by cross-validation.

**Revise:** [[machine-learning/06-classical-ml/01-instance-based-learning|Instance-Based Learning]] and [[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|K-Nearest Neighbours 4]].

</details>

## Question 4

### (a) Three classes
<!-- q: open id="eaae286a" marks="9" -->

A model sorts 60 plantains into Unripe, Ripe and Overripe. Its confusion matrix (rows are the actual class, columns the predicted class) is:

| Actual \ Predicted | Unripe | Ripe | Overripe |
| --- | --- | --- | --- |
| Unripe | 18 | 2 | 0 |
| Ripe | 3 | 20 | 2 |
| Overripe | 0 | 4 | 11 |

Calculate the accuracy, and the precision, recall and F1-score of each class. Then calculate the macro-averaged precision, recall and F1 (the plain average of the three classes' values). Which class does the model handle worst, and what mistake does it make most? (9 marks)

<details><summary>Solution</summary>

**Accuracy (1 mark).** The diagonal: $\frac{18 + 20 + 11}{60} = \frac{49}{60} \approx 0.817$.

**Per class (5 marks).** For a class, precision = correct ÷ column total (everything predicted as that class) and recall = correct ÷ row total (everything that really is that class).

| Class | Precision | Recall | F1 |
| --- | --- | --- | --- |
| Unripe | $18/21 \approx 0.857$ | $18/20 = 0.900$ | 0.878 |
| Ripe | $20/26 \approx 0.769$ | $20/25 = 0.800$ | 0.784 |
| Overripe | $11/13 \approx 0.846$ | $11/15 \approx 0.733$ | 0.786 |

with $F1 = \frac{2PR}{P + R}$; for example Unripe: $\frac{2 \times 0.857 \times 0.9}{0.857 + 0.9} \approx 0.878$.

**Macro averages (2 marks).** Precision $\frac{0.857 + 0.769 + 0.846}{3} \approx 0.824$, recall $\approx 0.811$, F1 $\approx 0.816$.

**Interpretation (1 mark).** Overripe has the lowest recall: 4 of the 15 overripe plantains were called Ripe, the biggest single error in the matrix. Ripe has the lowest precision, because it collects mistakes from both neighbours. The model mostly confuses neighbouring stages, never Unripe with Overripe, so more training examples near the Ripe/Overripe boundary would help most.

**Revise:** [[machine-learning/05-model-evaluation/02-evaluation-metrics-2|Evaluation Metrics 2]] (confusion matrices with more than two classes).

</details>

### (b) ROC points
<!-- q: open id="97826213" marks="6" -->

A binary classifier gives these scores to 10 test cases (1 = positive, 0 = negative):

| Score | 0.95 | 0.85 | 0.75 | 0.70 | 0.60 | 0.55 | 0.40 | 0.30 | 0.20 | 0.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Actual | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |

A case is predicted positive when its score is at least the threshold. Find the true positive rate and false positive rate at thresholds 0.5 and 0.8. The model's AUC is 0.84: say what that means, and why AUC is useful. (6 marks)

<details><summary>Solution</summary>

There are 5 positives and 5 negatives. TPR $= \frac{TP}{TP + FN}$ (the share of positives caught); FPR $= \frac{FP}{FP + TN}$ (the share of negatives wrongly flagged).

**Threshold 0.5 (2 marks).** Predicted positive: 0.95, 0.85, 0.75, 0.70, 0.60, 0.55. Of these, 4 are positive and 2 negative. TPR $= 4/5 = 0.8$, FPR $= 2/5 = 0.4$.

**Threshold 0.8 (2 marks).** Predicted positive: 0.95, 0.85, both positive. TPR $= 2/5 = 0.4$, FPR $= 0/5 = 0$.

Raising the threshold made the model stricter: fewer false alarms, but fewer positives caught. Each threshold is one point on the ROC curve, which plots TPR against FPR.

**AUC (2 marks).** AUC is the area under the ROC curve, from 0 to 1. An AUC of 0.84 means that if you pick one positive and one negative case at random, the model gives the positive the higher score 84% of the time. 0.5 is guessing, 1 is perfect. It's useful because it judges the model's ranking over every threshold at once, so you can compare models before choosing a threshold.

**Revise:** [[machine-learning/05-model-evaluation/04-evaluation-metrics-4|Evaluation Metrics 4]].

</details>

## Question 5

### (a) K-means by hand
<!-- q: open id="10e5969d" marks="8" -->

Six customers are described by two features: $P_1(1,1)$, $P_2(2,1)$, $P_3(1,3)$, $P_4(5,4)$, $P_5(6,5)$, $P_6(7,4)$. Run K-means with $k = 2$, starting with the centroids at $P_1$ and $P_3$, using Euclidean distance, until the clusters stop changing. Give the clusters and centroids after each step, the final within-cluster sum of squared errors (SSE), and sketch the result. (8 marks)

<details><summary>Solution</summary>

**Iteration 1, assign (2 marks).** Distances to $c_1 = (1,1)$ and $c_2 = (1,3)$:

| Point | to $c_1$ | to $c_2$ | Cluster |
| --- | --- | --- | --- |
| $P_1$ | 0 | 2 | 1 |
| $P_2$ | 1 | 2.24 | 1 |
| $P_3$ | 2 | 0 | 2 |
| $P_4$ | 5 | 4.12 | 2 |
| $P_5$ | 6.40 | 5.39 | 2 |
| $P_6$ | 6.71 | 6.08 | 2 |

**Iteration 1, update (1 mark).** $c_1 = $ mean of $P_1, P_2 = (1.5, 1)$. $c_2 = $ mean of $P_3$ to $P_6$ $= \left(\frac{1 + 5 + 6 + 7}{4}, \frac{3 + 4 + 5 + 4}{4}\right) = (4.75, 4)$.

**Iteration 2, assign (2 marks).** $P_3$ is now 2.06 from $c_1$ and 3.88 from $c_2$, so it moves to cluster 1. $P_4$ is 4.61 from $c_1$ and 0.25 from $c_2$; it stays, as do $P_5$ and $P_6$. Clusters: $\{P_1, P_2, P_3\}$ and $\{P_4, P_5, P_6\}$.

**Iteration 2, update (1 mark).** $c_1 = \left(\frac{1 + 2 + 1}{3}, \frac{1 + 1 + 3}{3}\right) = (1.33, 1.67)$, $c_2 = \left(\frac{5 + 6 + 7}{3}, \frac{4 + 5 + 4}{3}\right) = (6, 4.33)$.

**Iteration 3:** every point keeps its cluster, so the centroids don't move: stop.

**SSE (1 mark).** Squared distances to their own centroid: cluster 1, $\tfrac59 + \tfrac89 + \tfrac{17}9 = \tfrac{10}3$; cluster 2, $\tfrac{10}9 + \tfrac49 + \tfrac{10}9 = \tfrac83$. Total SSE $= 6$.

**Sketch (1 mark).**

![K-means with k = 2 on P1(1,1), P2(2,1), P3(1,3), P4(5,4), P5(6,5), P6(7,4): cluster 1 (P1, P2, P3) in blue with its final centroid (1.33, 1.67) as a cross; cluster 2 (P4, P5, P6) in orange with centroid (6, 4.33). The hollow rings are the starting centroids P1 and P3.](../../machine-learning/images/paper-ml-m2-kmeans.svg)

**What to check in your drawing:** the six points plotted and labelled; $P_1$, $P_2$, $P_3$ grouped together and $P_4$, $P_5$, $P_6$ together; each centroid marked inside its group, at $(1.33, 1.67)$ and $(6, 4.33)$.

**Revise:** [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]].

</details>

### (b) A silhouette score
<!-- q: open id="6a64fec3" marks="4" -->

Six points are clustered into $\{P_1(1,1), P_2(2,1), P_3(1,3)\}$ and $\{P_4(5,4), P_5(6,5), P_6(7,4)\}$. Calculate the silhouette score of $P_3$, using the mean distance to the other points of its own cluster, $a$, and the mean distance to the points of the other cluster, $b$. Is $P_3$ well placed? (4 marks)

<details><summary>Solution</summary>

1. **$a$ (1 mark).** Distances to $P_1$ and $P_2$: 2 and $\sqrt5 \approx 2.236$. $a = \frac{2 + 2.236}{2} \approx 2.118$.
2. **$b$ (1 mark).** Distances to $P_4$, $P_5$, $P_6$: $\sqrt{17} \approx 4.123$, $\sqrt{29} \approx 5.385$, $\sqrt{37} \approx 6.083$. $b \approx 5.197$.
3. **$s$ (1 mark).** $s = \frac{b - a}{\max(a, b)} = \frac{5.197 - 2.118}{5.197} \approx 0.59$.
4. **Meaning (1 mark).** $s$ runs from −1 to 1. 0.59 is clearly positive: $P_3$ is much nearer its own cluster than the other, so it is well placed, though less snugly than $P_1$ or $P_2$ (it sits a little apart, above them).

**Revise:** [[machine-learning/06-classical-ml/29-clustering-3|Clustering 3]] (the silhouette score).

</details>

### (c) The elbow method
<!-- q: open id="7310f010" marks="3" -->

K-means is run on a dataset for $k = 1$ to 6, giving these SSE values: 410, 180, 75, 62, 55, 50. Which $k$ would you choose by the elbow method, and why? Why not just pick the $k$ with the smallest SSE? (3 marks)

<details><summary>Solution</summary>

- **$k = 3$ (1 mark).** The SSE falls steeply up to $k = 3$ (by 230, then 105) and only slowly after it (13, 7, 5). The bend, the "elbow", is at 3.
- **Why (1 mark).** After the elbow, extra clusters split real groups instead of finding new ones, so they barely reduce the error.
- **Not the smallest SSE (1 mark).** SSE always falls as $k$ grows, down to 0 when every point is its own cluster, so the smallest SSE would always be the largest $k$, which is useless.

**Revise:** [[machine-learning/06-classical-ml/29-clustering-3|Clustering 3]] (the elbow method).

</details>

## Question 6

### (a) Under- and overfitting
<!-- q: open id="7f002abb" marks="6" -->

Polynomial regression models of different degrees are fitted to the same data, giving these mean squared errors:

| Degree | 1 | 3 | 6 | 10 |
| --- | --- | --- | --- | --- |
| Training MSE | 42 | 9 | 3 | 0.5 |
| Validation MSE | 45 | 12 | 25 | 60 |

Which model underfits, which overfits, and which would you choose? Explain using the bias–variance trade-off. (6 marks)

<details><summary>Solution</summary>

1. **Degree 1 underfits (1 mark):** both errors are high and close together. The model is too simple to follow the pattern: high bias.
2. **Degrees 6 and 10 overfit (2 marks):** training error keeps falling (to 0.5) while validation error rises (to 60). The model is memorising the noise in the training data: high variance. The growing gap between the two errors is the sign.
3. **Choose degree 3 (1 mark):** the lowest validation error (12), with training error close to it.
4. **The trade-off (2 marks).** Making a model more flexible lowers bias (it can fit more shapes) but raises variance (it changes a lot with the training sample). The best model sits where the total error on unseen data is smallest, which is why you choose by validation error, never training error.

**Revise:** [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|Overfitting and Regularization 1]] and [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]].

</details>

### (b) Cross-validation
<!-- q: open id="70d3c4ad" marks="4" -->

A model is checked with 5-fold cross-validation and scores accuracies of 0.81, 0.78, 0.84, 0.80 and 0.77 on the five folds. Explain how 5-fold cross-validation works, find the mean accuracy and its standard deviation (divide by $n = 5$), and say what the standard deviation tells you. (4 marks)

<details><summary>Solution</summary>

- **How it works (2 marks).** Split the data into 5 equal folds. Train on 4 folds and test on the fifth; repeat 5 times so each fold is the test set once. Every example is tested exactly once, and the result doesn't hang on one lucky or unlucky split.
- **Mean (1 mark).** $\frac{0.81 + 0.78 + 0.84 + 0.80 + 0.77}{5} = 0.80$.
- **Standard deviation (1 mark).** The differences from 0.80 are 0.01, −0.02, 0.04, 0, −0.03; their squares add to 0.0030, so the variance is $0.0030 / 5 = 0.0006$ and the standard deviation $\approx 0.024$. It's small, so the model performs about the same on every part of the data: report it as $0.80 \pm 0.02$.

**Revise:** [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]] and [[machine-learning/05-model-evaluation/09-validation-and-tuning-2|Validation and Tuning 2]].

</details>

### (c) Fighting overfitting
<!-- q: open id="78a7ce80" marks="5" -->

Describe five ways to reduce overfitting, saying for each one how it helps. (5 marks)

<details><summary>Solution</summary>

One mark each, any five:

1. **More training data:** more real examples make it harder to memorise noise.
2. **Data augmentation:** made-up variations of real examples (a flipped or rotated photo) give more data for free.
3. **A simpler model:** fewer features, a lower polynomial degree, or a shallower tree (pruning) leaves less room to memorise.
4. **L2 regularisation (weight decay):** a penalty on large weights keeps the model from becoming extremely sensitive to small changes in the input.
5. **Dropout:** in a neural network, randomly switch off some neurons during training so the network can't rely on any one of them.
6. **Early stopping:** watch the validation error during training and stop when it starts to rise.
7. **Cross-validation** to choose settings, so they're judged on held-out data, not the training data.

**Revise:** [[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|Overfitting and Regularization 2]].

</details>

## About this paper

New questions in the exact format of the 2025/26 SSG 535 exam: six 15-mark questions, any four, in 2 hours. It covers decision trees (with the Gini Index, where Mock 1 used information gain), naive Bayes, KNN and distance measures, classification metrics for three classes and ROC, clustering, and overfitting with cross-validation. Every number in the worked answers, and both answer pictures, are computed and checked by `scripts/diagrams/ml_papers.py` (its `mock3()` function).
