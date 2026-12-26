---
id: bb0a6aaa-081f-46d6-8560-e7558cfe8640
kind: exam
minutes: 120
choose: 4
---

# SSG 518 Mock Exam 2

A small map, a sliding puzzle and a coin that isn't fair. This paper covers search trees, heuristics, alpha-beta pruning, two kinds of classifier, entropy, and decisions where every option loses. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show every step of a search or a trace, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

A map has four places: S, A, B and G. The roads are S–A, S–B, A–B and A–G, and each can be used both ways.

### (a) From a map to a tree
<!-- q: sketch id="73f5b850" marks="7" -->

Draw the search tree from S, two levels deep. How many nodes does it have, and how many states does the map have? (7 marks)

<details><summary>Solution</summary>

![The search tree. S has the children A and B. A has the children B, G and S. B has the children A and S](../../artificial-intelligence/images/ccmas518-m2-tree.svg)

**What to check in your drawing:**

- S is at the top, with children A and B (1 mark).
- A has three children: B, G and S (2 marks).
- B has two children: A and S (1 mark).

**What we want:** the number of nodes $n = ?$

$$\begin{aligned}
n &= \text{level 0} + \text{level 1} + \text{level 2} &&\text{put the values in} \\
n &= 1 + 2 + 5 &&\text{add 2} \\
n &= 3 + 5 &&\text{add} \\
n &= \mathbf{8}
\end{aligned}$$

This earns (2 marks).

The map has only **4** states (1 mark).

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

### (b) The same place again and again
<!-- q: open id="bd8c12c2" marks="4" -->

Why can a search tree be bigger than the state space? What does a program keep so that it doesn't waste time? (4 marks)

<details><summary>Solution</summary>

The tree has one node for each **path**, so a place that you can reach in two ways appears twice (1 mark). When the map has loops, the tree never ends (1 mark). The program keeps the **explored set**, a list of states already seen (1 mark), and it doesn't expand them again (1 mark).

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

### (c) Which end first?
<!-- q: open id="966a662d" marks="4" -->

What are data-driven and goal-driven search? Which one fits each job: (i) a doctor checking "is it typhoid?", (ii) a space telescope that sends back data, and nobody knows yet what is in it? (4 marks)

<details><summary>Solution</summary>

**Data-driven** search starts from the facts and moves forward to a goal (1 mark). **Goal-driven** search starts from the goal and works backwards (1 mark).

(i) **Goal-driven**, because the question is known (1 mark). (ii) **Data-driven**, because there is data and no clear goal (1 mark).

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

## Question 2

### (a) Which town next?
<!-- q: open id="9ce55797" marks="7" -->

A search has three nodes on its frontier. $g$ is the kilometres driven so far, and $h$ is the estimate to the goal: A has $g = 4$ and $h = 6$; B has $g = 7$ and $h = 5$; C has $g = 3$ and $h = 9$. Which node is expanded next by (i) uniform-cost search, which uses $f = g$, (ii) greedy best-first search, $f = h$, (iii) A\*, $f = g + h$? (7 marks)

<details><summary>Solution</summary>

Each method takes the node with the smallest $f$ (1 mark).

| Node | $g$ | $h$ | $g + h$ |
| --- | --- | --- | --- |
| A | 4 | 6 | **10** |
| B | 7 | **5** | 12 |
| C | **3** | 9 | 12 |

The last column earns (3 marks).

1. (i) **C**: the smallest $g$ is 3 (1 mark).
2. (ii) **B**: the smallest $h$ is 5 (1 mark).
3. (iii) **A**: the smallest $g + h$ is 10 (1 mark).

**Revise:** [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics]].

</details>

### (b) Count the tiles
<!-- q: open id="67f6d5ab" marks="4" -->

In the 8-puzzle, one heuristic counts the tiles that are not in their place. The blank is not counted. Find $h$ for this tray, if the goal is 1 2 3 / 4 5 6 / 7 8 blank:

| | | |
| --- | --- | --- |
| 1 | 2 | 3 |
| 4 | 8 | 5 |
| 7 | | 6 | (4 marks)

<details><summary>Solution</summary>

The tiles 1, 2, 3, 4 and 7 are in place (1 mark). The tiles **8, 5 and 6** are not (1 mark). So $h = \mathbf{3}$ (1 mark).

This heuristic never says too much: each wrong tile needs at least one move (1 mark).

**Revise:** [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics]], [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

### (c) A good guess
<!-- q: open id="bc5281e3" marks="4" -->

Why is the straight-line distance a good heuristic for a road map? What do we give up when we use a heuristic, and what do we gain? (4 marks)

<details><summary>Solution</summary>

It is quick to work out (1 mark), and it is never more than the real road, because a road can bend but it can't be shorter than a straight line (1 mark).

We may give up the promise of the **best** answer (1 mark). We gain **speed**: many states are never looked at (1 mark).

**Revise:** [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics]].

</details>

## Question 3

MAX is at the top of a game tree, with three MIN nodes under it. The end values, from left to right, are: first MIN node 6, 9, 7; second 4, 8, 3; third 7, 5, 9.

### (a) Cut the branches
<!-- q: open id="1f1cef7d" marks="9" -->

Use alpha-beta pruning from left to right. Say which end values are never looked at, and give the value at the top. (9 marks)

<details><summary>Solution</summary>

Start with $\alpha = -\infty$ and $\beta = +\infty$ (1 mark).

1. **First MIN node:** 6, 9, 7. All are looked at. The smallest is 6, so at the top $\alpha = 6$ (2 marks).
2. **Second MIN node:** the first value is 4, so $\beta = 4$. Now $\alpha = 6 \ge \beta = 4$. **Prune 8 and 3** (2 marks).
3. **Third MIN node:** the first value is 7, so $\beta = 7$, and we go on. The next is 5, so $\beta = 5$. Now $\alpha = 6 \ge \beta = 5$. **Prune 9** (2 marks).

The top takes the largest of 6, 4 and 5, which is **6** (1 mark). Three of the nine values, **8, 3 and 9**, were never looked at (1 mark).

![The tree with the first MIN node worth 6. In the second, 8 and 3 are crossed out. In the third, 9 is crossed out](../../artificial-intelligence/images/ccmas518-m2-alphabeta.svg)

**Revise:** [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

### (b) Two promises
<!-- q: open id="75502252" marks="3" -->

What do $\alpha$ and $\beta$ mean? What is the rule for pruning? (3 marks)

<details><summary>Solution</summary>

$\alpha$ is the best value that MAX is already sure of (1 mark). $\beta$ is the best value that MIN is already sure of (1 mark). Prune as soon as $\alpha \ge \beta$ (1 mark).

**Revise:** [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

### (c) Is it cheating?
<!-- q: open id="3bd7dd6a" marks="3" -->

A friend says that alpha-beta gives a worse answer than minimax, because it doesn't look at everything. Is this right? Use a MIN node whose first value is 4, when MAX already has 6. (3 marks)

<details><summary>Solution</summary>

**No**, the answer is the same (1 mark). MIN already has 4, and can only go lower, so this node is worth 4 or less (1 mark). MAX already has 6, so MAX never comes here, whatever the other values are (1 mark).

**Revise:** [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

## Question 4

### (a) Assume a shape, or not?
<!-- q: open id="a80e16f8" marks="6" -->

What is the difference between a parametric and a non-parametric classifier? Which one gets bigger when you give it more data? (6 marks)

<details><summary>Solution</summary>

- **Parametric:** you assume a shape for each class, such as a bell curve, and find a few numbers that fix it, such as the mean and the variance (2 marks).
- **Non-parametric:** you assume no shape. The data itself makes the curve (2 marks).

The **non-parametric** one grows (1 mark). For example, KNN keeps every training point (1 mark).

**Revise:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]].

</details>

### (b) Fit the curve
<!-- q: open id="efa1ce57" marks="5" -->

The weights of five ripe mangoes are 4, 6, 8, 10 and 12 (in hundreds of grams). Find the mean and the variance of a bell curve for them (divide by 5). How many numbers would you keep if there were 1,000 mangoes? (5 marks)

<details><summary>Solution</summary>

**What we know:** $n = 5$. **What we want:** $\mu,\ \sigma^2 = ?$

$$\begin{aligned}
\mu &= \dfrac{\text{sum of the values}}{n} &&\text{put the values in} \\
\mu &= \dfrac{4 + 6 + 8 + 10 + 12}{5} &&\text{add 6 on top} \\
\mu &= \frac{10 + 8 + 10 + 12}{5} &&\text{add 8 on top} \\
\mu &= \frac{18 + 10 + 12}{5} &&\text{add 10 on top} \\
\mu &= \frac{28 + 12}{5} &&\text{add on top} \\
\mu &= \frac{40}{5} &&\text{divide} \\
\mu &= \mathbf{8}
\end{aligned}$$

This earns (2 marks).

The distances from the mean are −4, −2, 0, 2 and 4. Square them: 16, 4, 0, 4 and 16.

$$\begin{aligned}
\sigma^2 &= \dfrac{\text{sum of the squares}}{n} &&\text{put the values in} \\
\sigma^2 &= \dfrac{16 + 4 + 0 + 4 + 16}{5} &&\text{add 4 on top} \\
\sigma^2 &= \frac{20 + 0 + 4 + 16}{5} &&\text{add 0 on top} \\
\sigma^2 &= \frac{20 + 4 + 16}{5} &&\text{add 4 on top} \\
\sigma^2 &= \frac{24 + 16}{5} &&\text{add on top} \\
\sigma^2 &= \frac{40}{5} &&\text{divide} \\
\sigma^2 &= \mathbf{8}
\end{aligned}$$

This earns (2 marks).

Still **2** numbers for 1,000 mangoes (1 mark).

**Revise:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]].

</details>

### (c) Put them in the right list
<!-- q: open id="0ad748ff" marks="4" -->

Say if each is parametric or non-parametric: (i) K-nearest neighbour, (ii) naive Bayes with bell curves, (iii) Parzen window, (iv) maximum likelihood classifier. (4 marks)

<details><summary>Solution</summary>

1. (i) **Non-parametric** (1 mark).
2. (ii) **Parametric** (1 mark).
3. (iii) **Non-parametric** (1 mark).
4. (iv) **Parametric** (1 mark).

**Revise:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]].

</details>

## Question 5

### (a) An unfair coin
<!-- q: open id="d3d944a9" marks="7" -->

A coin shows heads with probability 0.8. Find its entropy. Use $\log_2 0.8 = -0.3219$ and $\log_2 0.2 = -2.3219$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $p = 0.8$, so $1 - p = 0.2$ (1 mark). **What we want:** $H = ?$

$$\begin{aligned}
H &= -p\log_2 p - (1 - p)\log_2(1 - p) &&\text{put the values in} \\
H &= -0.8 \times (-0.3219) - 0.2 \times (-2.3219) &&\text{multiply 0.8 by -0.3219} \\
H &= -(-0.25752) - 0.2 (-2.3219) &&\text{multiply} \\
H &= -(-0.25752) - (-0.46438) &&\text{subtract} \\
H &\approx \mathbf{0.722 \text{ bits}}
\end{aligned}$$

This earns (5 marks).

A fair coin has 1 bit. This one is easier to guess, so it has less (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) The curve of uncertainty
<!-- q: sketch id="397d118b" marks="5" -->

Draw the entropy of a coin against the probability of heads, $p$, from 0 to 1. Mark the highest point, and the two points where it is zero. (5 marks)

<details><summary>Solution</summary>

![The binary entropy curve. It starts at zero, rises to 1 bit at p equals 0.5, and falls back to zero at p equals 1](../../artificial-intelligence/images/ccmas518-m2-entropy.svg)

**What to check in your drawing:**

- It is 0 at $p = 0$ and at $p = 1$, because you are sure (2 marks).
- The highest point is 1 bit, at $p = 0.5$ (2 marks).
- The left and right halves are the same (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (c) Same news?
<!-- q: open id="70501692" marks="3" -->

A coin with 90% heads and a coin with 10% heads: which one is more uncertain? Explain without a calculation. (3 marks)

<details><summary>Solution</summary>

**Neither**, they are the same (1 mark). In both, you can guess the result and be right 90% of the time (1 mark). Only the name of the likely side is different (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

## Question 6

### (a) Every option loses
<!-- q: open id="bbc53b72" marks="5" -->

Your laptop still works. Three upgrades tempt you. In thousands of naira, their benefits are 90, 60 and 45, and their costs are 110, 75 and 50. What does a rational person do? (5 marks)

<details><summary>Solution</summary>

**What we know:** benefits and costs. **What we want:** $N_1,\ N_2,\ N_3 = ?$

The net benefits are $90 - 110$, $60 - 75$ and $45 - 50$, which are **−20, −15 and −5** (3 marks).

All are negative, so buy **nothing**, which has a net benefit of 0 (1 mark). The third is the least bad, but it still loses ₦5,000 (1 mark).

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

### (b) One more hour?
<!-- q: open id="f00fd1e3" marks="6" -->

A lesson costs ₦3,000 an hour. The first hour is worth ₦8,000 to you, the second ₦5,000, the third ₦3,000 and the fourth ₦1,000. How many hours should you take, and what do you gain in total? (6 marks)

<details><summary>Solution</summary>

Hours 1 and 2 are worth more than they cost (2 marks). Hour 3 is worth exactly what it costs, so it adds nothing. Hour 4 loses ₦2,000 (1 mark). Take **2 hours** (1 mark).

**What we want:** the total gain $G = ?$ in naira.

$$\begin{aligned}
G &= \text{total worth} - \text{total cost} &&\text{put the values in} \\
G &= (8000 + 5000) - 2 \times 3000 &&\text{add in the bracket} \\
G &= 13{,}000 - 2 \times 3000 &&\text{multiply} \\
G &= 13{,}000 - 6000 &&\text{subtract} \\
G &= \mathbf{7{,}000}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

### (c) Two kinds of question
<!-- q: open id="bacc1e37" marks="4" -->

Decisions are of two kinds: "which one" and "how many". Sort these: (i) which course to study, (ii) how many bags of cement to order. Name the tool for each. (4 marks)

<details><summary>Solution</summary>

(i) is **which one** (1 mark), and its tool is the **net benefit** (1 mark). (ii) is **how many** (1 mark), and its tool is **marginal analysis** (1 mark).

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

## About this mock exam

We hold no past paper for the CCMAS SSG 518, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 518 mocks together touch every topic on the course page. Every answer is worked out, and every picture drawn, by `scripts/diagrams/ccmas518_mocks.py`.
