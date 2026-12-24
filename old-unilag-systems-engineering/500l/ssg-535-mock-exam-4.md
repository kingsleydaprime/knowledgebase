---
id: a18af623-841f-4a18-9885-ffff8726cc1a
kind: exam
minutes: 120
choose: 4
---

# SSG 535 Mock Exam 4

**Mock exam 4 is a full practice paper in the format of the real 2025/26 SSG 535 exam, with new questions.**

It covers the topics Mocks 1 and 3 left out: Bayesian networks, pattern recognition, parametric and non-parametric classifiers, kernel machines, LVQ and PCA, inductive logic programming and logistic regression. Take it closed book, on paper, with a calculator, in one go.

**Instructions:** there are **6 questions**. Answer **any 4**. Each question carries 15 marks, so the paper is out of **60 marks**. Time allowed: **2 hours**; a mock exam can't be paused. Show your working: most of the marks are for the steps, not the final number. The worked answers and marking scheme open after you hand in; mark yourself against them honestly.

## Question 1

Whether Tunde is late for work (L) depends on whether it rains (R) and whether there is a power outage at home (O). If he is late, his boss may complain (C), and he may miss breakfast (M). R and O are independent, and C and M depend only on L.

| P(R) | P(O) |
| --- | --- |
| 0.3 | 0.4 |

| R | O | P(L \| R, O) |
| --- | --- | --- |
| T | T | 0.9 |
| T | F | 0.6 |
| F | T | 0.5 |
| F | F | 0.1 |

| L | P(C \| L) | P(M \| L) |
| --- | --- | --- |
| T | 0.8 | 0.7 |
| F | 0.1 | 0.2 |

### (a) The network
<!-- q: open id="47411f3a" marks="4" -->

What is a Bayesian network, and what is a conditional probability table (CPT)? Draw the network described above. How many probabilities do its five CPTs need in all, and how many would a full joint table of the five yes/no variables need? (4 marks)

<details><summary>Solution</summary>

1. **Bayesian network (1 mark).** A directed acyclic graph (DAG) whose nodes are random variables and whose arrows show direct dependence: an arrow from R to L means R directly affects L. Each node depends only on its parents.
2. **CPT (1 mark).** Each node's table gives its probability for every combination of its parents' values. A node with no parents just has its own probability.
3. **The drawing (1 mark).**

![The Bayesian network for Question 1: Rain and Outage both point to Late; Late points to Boss complains and to Misses breakfast. Rain and Outage have no parents.](../../machine-learning/images/paper-ml-m3-late-network.svg)

4. **Counting (1 mark).** R needs 1 number, O 1, L 4 (one per combination of R and O), C 2 and M 2: **10** in all. A full joint table of five yes/no variables has $2^5 = 32$ rows, and **31** independent numbers (the last is 1 minus the rest). The network saves numbers because each variable only depends on its parents.

**What to check in your drawing:** five nodes; arrows R → L, O → L, L → C and L → M, and no others; no cycles.

**Revise:** [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

</details>

### (b) Inference
<!-- q: open id="7de87bc9" marks="11" -->

Using the network and tables above, find: (i) the probability that it rains, there is no outage, Tunde is late, his boss complains and he misses breakfast; (ii) $P(L)$; (iii) $P(C)$; (iv) $P(R \mid L)$, the probability that it rained given that he was late. (11 marks)

<details><summary>Solution</summary>

**(i) One full case (3 marks).** Multiply each node's probability given its parents:

$$
\begin{aligned}P(C, M, L, R, \neg O) &= P(C \mid L)\,P(M \mid L)\,P(L \mid R, \neg O)\,P(R)\,P(\neg O) \\ &= 0.8 \times 0.7 \times 0.6 \times 0.3 \times 0.6 = 0.06048\end{aligned}
$$

**(ii) $P(L)$ by summing out R and O (3 marks).**

| R | O | $P(L \mid R, O)\,P(R)\,P(O)$ |
| --- | --- | --- |
| T | T | 0.9 × 0.3 × 0.4 = 0.108 |
| T | F | 0.6 × 0.3 × 0.6 = 0.108 |
| F | T | 0.5 × 0.7 × 0.4 = 0.140 |
| F | F | 0.1 × 0.7 × 0.6 = 0.042 |

$P(L) = 0.108 + 0.108 + 0.140 + 0.042 = 0.398$.

**(iii) $P(C)$ (2 marks).** The boss can complain whether or not Tunde was late:

$$P(C) = P(C \mid L)\,P(L) + P(C \mid \neg L)\,P(\neg L) = 0.8 \times 0.398 + 0.1 \times 0.602 = 0.3184 + 0.0602 = 0.3786$$

**(iv) $P(R \mid L)$ by Bayes' theorem (3 marks).** $P(L, R)$ is the two rows with R true: $0.108 + 0.108 = 0.216$. So

$$P(R \mid L) = \frac{P(L, R)}{P(L)} = \frac{0.216}{0.398} \approx 0.543$$

Knowing he was late raises the chance it rained from 0.3 to about 0.54: evidence flows backwards along the arrow.

**Revise:** [[machine-learning/06-classical-ml/22-bayesian-networks-2|Bayesian Networks 2]] (the burglary examples, and summing out variables).

</details>

## Question 2

### (a) Building a pattern-recognition system
<!-- q: open id="69da9b8a" marks="5" -->

List and explain, in order, the five steps of building a pattern-recognition system, using a system that sorts fresh tomatoes from spoilt ones as your example. (5 marks)

<details><summary>Solution</summary>

One mark per step, in this order:

1. **Data collection:** gather many tomatoes, measure them, and label each fresh or spoilt, for training and for testing.
2. **Feature choice:** decide which measurements matter, such as colour and firmness, not the crate number.
3. **Model choice:** pick the kind of model to use, such as a nearest-mean classifier, KNN or a decision tree, to suit the data and the problem.
4. **Training the classifier:** fit the chosen model to the labelled training tomatoes, so it learns the pattern that separates the classes.
5. **Evaluation:** test it on tomatoes it hasn't seen, and measure how often it is right. If it isn't good enough, go back to an earlier step; otherwise stop.

The order matters: you can't choose features before you have data, and evaluating on the training data would hide overfitting.

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (b) A nearest-mean classifier
<!-- q: open id="44294880" marks="5" -->

Tomatoes are scored from 1 to 10 for colour and firmness. Fresh: (7, 8), (8, 9), (9, 7). Spoilt: (3, 2), (2, 4), (4, 3). Train a nearest-mean (minimum-distance) classifier and use it to classify a new tomato scoring (5, 7). Is the classifier parametric? (5 marks)

<details><summary>Solution</summary>

**Training (2 marks).** Fresh mean $= \left(\frac{7 + 8 + 9}{3}, \frac{8 + 9 + 7}{3}\right) = (8, 8)$. Spoilt mean $= \left(\frac{3 + 2 + 4}{3}, \frac{2 + 4 + 3}{3}\right) = (3, 3)$.

**Classifying (2 marks).** Distance to fresh: $\sqrt{(5 - 8)^2 + (7 - 8)^2} = \sqrt{10} \approx 3.16$. Distance to spoilt: $\sqrt{(5 - 3)^2 + (7 - 3)^2} = \sqrt{20} \approx 4.47$. The nearer mean is fresh, so the tomato is classed **fresh**.

**Parametric? (1 mark)** Yes. After training the whole model is a fixed number of values, two means, however many tomatoes it was trained on. That fixed set of parameters is what makes it parametric.

**Revise:** [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]] (a worked statistical model).

</details>

### (c) Cohen's kappa
<!-- q: open id="03e8a256" marks="5" -->

A classifier is tested on 100 cases: 50 true positives, 10 false negatives, 8 false positives and 32 true negatives. Calculate its accuracy and Cohen's kappa, and explain why kappa is lower. (5 marks)

<details><summary>Solution</summary>

1. **Observed agreement (1 mark).** $p_o = \frac{50 + 32}{100} = 0.82$, which is the accuracy.
2. **The totals (1 mark).** Actually positive $50 + 10 = 60$; predicted positive $50 + 8 = 58$. Actually negative $8 + 32 = 40$; predicted negative $10 + 32 = 42$.
3. **Chance agreement (1 mark).** $p_e = \frac{60 \times 58 + 40 \times 42}{100^2} = \frac{3480 + 1680}{10000} = 0.516$.
4. **Kappa (1 mark).** $\kappa = \frac{p_o - p_e}{1 - p_e} = \frac{0.82 - 0.516}{0.484} \approx 0.63$.
5. **Why lower (1 mark).** A classifier that guessed at random, with the same share of "positive" answers, would already agree with the truth 51.6% of the time. Kappa only counts the agreement beyond that luck, so it's an honest measure, especially when one class is more common.

**Revise:** [[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3|Parametric and Non-Parametric Classifiers 3]] (Cohen's kappa).

</details>

## Question 3

A one-feature problem has two classes. Class A has the values 1, 3, 3, 11, 12. Class B has 6, 7, 7, 8, 7. A new example has the value **8.8**.

### (a) Two kinds of classifier
<!-- q: open id="89a97c62" marks="4" -->

What is the difference between a parametric and a non-parametric classifier? Give two examples of each, and one advantage of each kind. (4 marks)

<details><summary>Solution</summary>

- **Parametric (1 mark):** it assumes a fixed form for the data (for example, each class is a Gaussian) and learns a fixed number of parameters, however much data there is. Examples: a Gaussian (Bayes) classifier, naive Bayes, logistic regression, the nearest-mean classifier.
- **Non-parametric (1 mark):** it assumes no fixed form, and its model grows with the data. Examples: KNN, the Parzen window, decision trees.
- **Advantages (2 marks).** Parametric: fast and needs little data, if its assumption is right. Non-parametric: flexible, so it follows any shape of data, but it needs more data and more memory.

**Revise:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]].

</details>

### (b) Fit a Gaussian to each class
<!-- q: open id="3f44b625" marks="6" -->

Using the two classes above (A: 1, 3, 3, 11, 12; B: 6, 7, 7, 8, 7), fit a Gaussian to each class (mean and variance, dividing by $n$), and use the densities $p(x) = \frac{1}{\sqrt{2\pi\sigma^2}}e^{-(x - \mu)^2/2\sigma^2}$ to classify the new value 8.8. (6 marks)

<details><summary>Solution</summary>

**Class A (2 marks).** Mean $= \frac{1 + 3 + 3 + 11 + 12}{5} = 6$. Squared distances from 6: 25, 9, 9, 25, 36, adding to 104. Variance $= 104 / 5 = 20.8$.

**Class B (2 marks).** Mean $= \frac{6 + 7 + 7 + 8 + 7}{5} = 7$. Squared distances: 1, 0, 0, 1, 0, adding to 2. Variance $= 2 / 5 = 0.4$.

**Densities at 8.8 (2 marks).**

- A: $\frac{1}{\sqrt{2\pi \times 20.8}}\,e^{-2.8^2 / 41.6} = \frac{0.828}{11.43} \approx 0.072$.
- B: $\frac{1}{\sqrt{2\pi \times 0.4}}\,e^{-1.8^2 / 0.8} = \frac{0.0174}{1.585} \approx 0.011$.

A's density is higher, so the Gaussian classifier says **A**. B's bell curve is so narrow that 8.8, only 1.8 from its mean, is already far out in its tail.

**Revise:** [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2|Parametric and Non-Parametric Classifiers 2]].

</details>

### (c) A Parzen window and KNN
<!-- q: open id="2feccdb3" marks="5" -->

For the same two classes (A: 1, 3, 3, 11, 12; B: 6, 7, 7, 8, 7) and the new value 8.8: estimate each class's density with a Parzen window of width 2 centred on 8.8, and classify with KNN, $k = 3$. Compare with the Gaussian classifier, which says A, and explain the difference. (5 marks)

<details><summary>Solution</summary>

**Parzen window (2 marks).** The window runs from 7.8 to 9.8. Class A has no points in it: density $= 0 / (5 \times 2) = 0$. Class B has one, the 8: density $= 1 / (5 \times 2) = 0.1$. It says **B**.

**KNN (1 mark).** The three nearest values are 8 (0.8 away) and two of the 7s (1.8 away), all B. A's nearest is 11, 2.2 away. It says **B**.

**Why they differ (2 marks).** The Gaussian classifier assumed each class is one bell curve. Class A isn't: it is two separate bunches (around 2 and around 11), so its fitted Gaussian is centred on 6, where A has no points, and is very wide. That wrong assumption gives A a high density at 8.8. The non-parametric methods look only at the actual points near 8.8, which are all B. When the parametric assumption is wrong, the parametric classifier is confidently wrong.

**Revise:** [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2|Parametric and Non-Parametric Classifiers 2]].

</details>

## Question 4

### (a) Support vector machines
<!-- q: open id="96911e0e" marks="5" -->

With the aid of a diagram, explain the margin and the support vectors of a support vector machine, and explain what the kernel trick is and why it's useful. (5 marks)

<details><summary>Solution</summary>

1. **Margin (1 mark).** An SVM separates two classes with the boundary that leaves the widest possible gap, the margin, between the boundary and the nearest points of each class. A wide margin generalises better to new points.
2. **Support vectors (1 mark).** The training points that lie on the edge of the margin. They alone decide where the boundary goes: moving any other point (without crossing the margin) changes nothing.
3. **Diagram (1 mark).**

![Two classes of points with the SVM boundary x + y = 6 between them and dashed margin lines on either side touching four circled support vectors.](../../machine-learning/images/svm-margin.svg)

4. **Kernel trick (2 marks).** When the classes can't be separated by a straight line, map the data into a higher-dimensional space where they can. A kernel function $K(x, y)$ gives the dot product $\phi(x) \cdot \phi(y)$ in that space directly from the original points, without ever computing $\phi$. So the SVM gets a curved boundary at little extra cost. Common kernels: linear, polynomial, RBF and sigmoid.

**What to check in your drawing:** two classes of points; a boundary line between them; two dashed margin lines, parallel to it and equally far on each side; the support vectors on the margin lines marked.

**Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]].

</details>

### (b) A kernel by hand
<!-- q: open id="d7253dc5" marks="6" -->

Take the degree-2 polynomial kernel $K(x, y) = (x \cdot y)^2$ on 2D points, with $x = (2, 1)$ and $y = (3, 2)$. Compute $K(x, y)$ directly. Then write down the 3D mapping $\phi$ that goes with this kernel, map both points, take $\phi(x) \cdot \phi(y)$, and show the two answers agree. A linear SVM has the boundary $x_1 + x_2 - 6 = 0$, with positive values on the class "Yes" side. Classify the points $(2, 3)$ and $(5, 4)$, and say what is special about $(3, 3)$. (6 marks)

<details><summary>Solution</summary>

**The kernel way (1 mark).** $x \cdot y = 2 \times 3 + 1 \times 2 = 8$, so $K(x, y) = 8^2 = 64$.

**The long way (3 marks).** The mapping is $\phi(v) = (v_1^2,\ \sqrt2\,v_1 v_2,\ v_2^2)$ (1 mark). So $\phi(x) = (4,\ 2\sqrt2,\ 1) \approx (4, 2.828, 1)$ and $\phi(y) = (9,\ 6\sqrt2,\ 4) \approx (9, 8.485, 4)$.

$$\phi(x) \cdot \phi(y) = 4 \times 9 + 2\sqrt2 \times 6\sqrt2 + 1 \times 4 = 36 + 24 + 4 = 64$$

They agree. The kernel needed one dot product in 2D and a square; the long way needed a trip to 3D. With more features and higher degrees the gap grows enormously, which is the whole point of the trick.

**The boundary (2 marks).** $(2, 3)$: $2 + 3 - 6 = -1 < 0$, so **not Yes**. $(5, 4)$: $5 + 4 - 6 = 3 > 0$, so **Yes**. $(3, 3)$: $3 + 3 - 6 = 0$, so it lies exactly on the boundary and the SVM can't decide.

**Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]].

</details>

### (c) Choosing a classifier
<!-- q: open id="9dc13f3a" marks="4" -->

For each problem, say whether you'd try an SVM, KNN or naive Bayes first, and why: (i) sorting 20,000 customer emails into complaint or enquiry from their words; (ii) a medical study with 300 patients and 40 clean numeric measurements, where the classes are well separated; (iii) a first quick baseline on 500 rows with 3 features; (iv) 5 million rows of sensor data. (4 marks)

<details><summary>Solution</summary>

1. **Emails: naive Bayes.** Text gives many sparse word counts, which is what naive Bayes handles best, and it trains in one pass.
2. **300 patients, 40 features: SVM.** Small-to-medium data, many dimensions and a clear margin suit an SVM.
3. **Quick baseline: KNN.** Small, low-dimensional data, and nothing to train: a dead-simple baseline.
4. **5 million rows: not an SVM and not KNN.** An SVM's training time and KNN's prediction time both grow badly with the number of rows. Naive Bayes copes, and gradient boosting would usually be the stronger choice on tabular data.

One mark each.

**Revise:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]] (choosing between SVM, KNN and naive Bayes).

</details>

## Question 5

### (a) How LVQ works
<!-- q: open id="fc40c9a6" marks="3" -->

Explain how learning vector quantisation (LVQ) trains its prototypes and makes a prediction, and how it differs from KNN. (3 marks)

<details><summary>Solution</summary>

- **Training (1 mark).** Each class gets one or more prototypes. For each training point, find the nearest prototype: if it has the same class, move it a little closer; if not, move it a little away. Shrink the learning rate after each pass and repeat.
- **Prediction (1 mark).** Give a new point the class of its nearest prototype.
- **Versus KNN (1 mark).** KNN keeps every training point and compares with all of them at prediction time; LVQ keeps only a few learned prototypes, so it uses far less memory and predicts faster.

**Revise:** [[machine-learning/06-classical-ml/07-learning-vector-quantization-1|Learning Vector Quantization]].

</details>

### (b) Two LVQ updates
<!-- q: open id="afe5f525" marks="6" -->

An LVQ model has two prototypes: $w_1 = (2, 2)$ for class Ripe and $w_2 = (6, 5)$ for class Unripe. The learning rate is $\alpha = 0.2$, with the update $w \leftarrow w + \alpha(x - w)$ for the same class and $w \leftarrow w - \alpha(x - w)$ for a different class. Two training points arrive in turn: $x_1 = (3, 1)$, Ripe, then $x_2 = (4, 4)$, Ripe. Give the prototypes after each. (6 marks)

<details><summary>Solution</summary>

**Point 1, $x_1 = (3, 1)$, Ripe (3 marks).**

- Distances: to $w_1$, $\sqrt{1 + 1} \approx 1.41$; to $w_2$, $\sqrt{9 + 16} = 5$. Nearest: $w_1$.
- Same class (Ripe), so move closer: $w_1 = (2, 2) + 0.2\,(1, -1) = (2.2, 1.8)$. $w_2$ is unchanged.

**Point 2, $x_2 = (4, 4)$, Ripe (3 marks).**

- Distances: to $w_1 = (2.2, 1.8)$, $\sqrt{1.8^2 + 2.2^2} = \sqrt{8.08} \approx 2.84$; to $w_2 = (6, 5)$, $\sqrt{4 + 1} \approx 2.24$. Nearest: $w_2$.
- Different class (Unripe vs Ripe), so move away: $x_2 - w_2 = (-2, -1)$, and $w_2 = (6, 5) - 0.2\,(-2, -1) = (6.4, 5.2)$.

Final prototypes: $w_1 = (2.2, 1.8)$ and $w_2 = (6.4, 5.2)$. The Unripe prototype was pushed away from a Ripe point that had wandered too near it.

**Revise:** [[machine-learning/06-classical-ml/07-learning-vector-quantization-1|Learning Vector Quantization]] (the update rule).

</details>

### (c) PCA
<!-- q: open id="1aa2033a" marks="6" -->

Explain what principal component analysis (PCA) does and give two reasons to use it. A dataset with 4 features has covariance eigenvalues 4.2, 1.5, 0.2 and 0.1. Find each component's share, and how many components keep at least 95% of the variance. (6 marks)

<details><summary>Solution</summary>

**What it does (2 marks).** PCA finds new directions, the principal components, along which the data varies most: the eigenvectors of the data's covariance, ordered by their eigenvalues. It then projects the data onto the top few, turning many correlated features into fewer uncorrelated ones while keeping as much of the variation as possible. It is unsupervised: it doesn't look at the labels.

**Two reasons (1 mark):** to visualise high-dimensional data in 2D or 3D; to speed up training and reduce overfitting with fewer features; to remove noise, which lives in the small-variance components.

**Shares (2 marks).** The total is $4.2 + 1.5 + 0.2 + 0.1 = 6.0$:

| Component | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Share | 4.2/6 = 70% | 1.5/6 = 25% | 0.2/6 ≈ 3.33% | 0.1/6 ≈ 1.67% |

**How many (1 mark).** The first two together keep $70\% + 25\% = 95\%$, so **2 components**: the data drops from 4 features to 2 and loses only 5% of its variation.

**Revise:** [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|Dimensionality Reduction: PCA]].

</details>

## Question 6

### (a) Inducing a rule
<!-- q: open id="0e20b064" marks="9" -->

Name and explain the four parts of an inductive logic programming (ILP) problem. Then, given the background knowledge `parent(emeka, ada)`, `parent(ada, bola)`, `parent(bola, chidi)` and `parent(bola, dayo)`, the positive examples `grandparent(ada, chidi)` and `grandparent(ada, dayo)`, and the negative examples `grandparent(bola, chidi)` and `grandparent(ada, bola)`, induce a rule for `grandparent(X, Z)`. Show that it covers both positives and neither negative, and show why the rule `grandparent(X, Z) :- parent(X, Y).` is rejected. (9 marks)

<details><summary>Solution</summary>

**The four parts (4 marks, 1 each).**

1. **Background knowledge B:** the facts and rules already known, here the `parent` facts.
2. **Positive examples E+:** facts the learned rule must explain.
3. **Negative examples E−:** facts the rule must not cover.
4. **Hypothesis H:** the learned rules, which together with B entail every positive example and no negative one.

**The rule (2 marks).** A grandparent is a parent of a parent:

```prolog
grandparent(X, Z) :- parent(X, Y), parent(Y, Z).
```

**Checking it (2 marks).**

- `grandparent(ada, chidi)`: `parent(ada, bola)` and `parent(bola, chidi)`, with Y = bola. Covered ✓.
- `grandparent(ada, dayo)`: `parent(ada, bola)` and `parent(bola, dayo)`. Covered ✓.
- `grandparent(bola, chidi)`: bola's children are chidi and dayo, and neither is a parent of chidi. Not covered ✓.
- `grandparent(ada, bola)`: ada's only child is bola, and bola isn't bola's own parent. Not covered ✓.

(It also derives `grandparent(emeka, bola)`, a new fact that is true.)

**The too-general rule (1 mark).** `grandparent(X, Z) :- parent(X, Y).` says anyone with a child is a grandparent of everybody. It covers `grandparent(ada, bola)`, because `parent(ada, bola)` is true, and that is a negative example, so it must be rejected and the rule made more specific.

**Revise:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]].

</details>

### (b) Logistic regression
<!-- q: open id="56b9b69c" marks="6" -->

A logistic regression model predicts whether a student passes from $x_1$, hours studied per day, and $x_2$, assignments handed in, with $z = 0.8x_1 + 0.5x_2 - 4$ and $\sigma(z) = \frac{1}{1 + e^{-z}}$. Find the probability of passing, and the predicted class, for a student with $x_1 = 3$, $x_2 = 2$ and for one with $x_1 = 4$, $x_2 = 3$. Describe the decision boundary, and say why logistic regression is called a linear classifier. (6 marks)

<details><summary>Solution</summary>

**Student 1 (2 marks).** $z = 0.8 \times 3 + 0.5 \times 2 - 4 = -0.6$. $\sigma(-0.6) = \frac{1}{1 + e^{0.6}} = \frac{1}{1 + 1.8221} \approx 0.354$. Below 0.5, so **fail** (class 0).

**Student 2 (2 marks).** $z = 0.8 \times 4 + 0.5 \times 3 - 4 = 0.7$. $\sigma(0.7) = \frac{1}{1 + e^{-0.7}} = \frac{1}{1 + 0.4966} \approx 0.668$. Above 0.5, so **pass** (class 1).

**The boundary (2 marks).** $\sigma(z) = 0.5$ exactly when $z = 0$, so the boundary is the straight line $0.8x_1 + 0.5x_2 = 4$; for example, it passes through $(5, 0)$. Students on one side are predicted to pass, on the other to fail. Because the boundary is a straight line (a flat plane with more features), logistic regression is a linear classifier, even though the sigmoid itself is a curve.

**Revise:** [[machine-learning/06-classical-ml/24-linear-models-2|Linear Models 2]].

</details>

## About this paper

New questions in the exact format of the 2025/26 SSG 535 exam: six 15-mark questions, any four, in 2 hours. It covers the topics Mocks 1 and 3 left out. The PCA and kernel questions no longer give their formulas: [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]] and [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|PCA]] now work both by hand, so you're expected to know them. Every number in the worked answers, and the network picture, is computed and checked by `scripts/diagrams/ml_papers.py` (its `mock4()` function).
