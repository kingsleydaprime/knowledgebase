---
id: 412ece50-d229-4e27-bb59-e1f13ad68ee3
kind: exam
minutes: 120
choose: 4
---

# SSG 518 Mock Exam 3

A farmer at a river, a longer game and a row of lights. This paper covers states and frontiers, a three-level minimax, classifying by distance, cellular automata, and adding up information. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show every step of a search or a trace, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

A farmer must cross a river with a goat, a dog and a basket of yams. The boat holds the farmer and one other thing. If the farmer is not there, the dog bites the goat, and the goat eats the yams.

### (a) The farmer's states
<!-- q: open id="2f1d5a63" marks="7" -->

Write the five parts of this problem. How many states are there if you ignore the danger? (7 marks)

<details><summary>Solution</summary>

1. **Initial state:** all four on the left bank (1 mark).
2. **Actions:** the farmer crosses alone, or with one thing from the same bank (1 mark).
3. **Transition model:** whoever crosses changes bank (1 mark).
4. **Goal test:** are all four on the right bank? (1 mark)
5. **Path cost:** the number of crossings (1 mark).

**What we want:** the number of states $N = ?$ Each of the four is on one of 2 banks.

$$\begin{aligned}
N &= \text{banks}^{\text{things}} &&\text{put the values in} \\
N &= 2^4 &&\text{work out the power} \\
N &= \mathbf{16}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

### (b) Forbidden states
<!-- q: open id="86de5ef6" marks="4" -->

In the farmer's puzzle, write two states that are not allowed, and say why. What should the program do when an action leads to one? (4 marks)

<details><summary>Solution</summary>

Any two, for example:

- The goat and the yams on one bank, and the farmer on the other: the goat eats the yams (1 mark).
- The dog and the goat on one bank, and the farmer on the other: the dog bites the goat (1 mark).

The program must **throw that state away**, and not put it on the frontier (2 marks).

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]], [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

### (c) The first crossing
<!-- q: open id="a976d8a5" marks="4" -->

In the farmer's puzzle, which thing must cross first? Show why the other two choices, and crossing alone, fail. (4 marks)

<details><summary>Solution</summary>

The **goat** (1 mark).

- Take the dog: the goat eats the yams (1 mark).
- Take the yams: the dog bites the goat (1 mark).
- Go alone: both bad things can happen (1 mark).

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

## Question 2

### (a) The loop inside every search
<!-- q: open id="a9bcc3f8" marks="6" -->

Write the general search loop in five lines. What is the **frontier**? (6 marks)

<details><summary>Solution</summary>

The **frontier** is the list of nodes that are waiting to be looked at (1 mark).

1. Put the initial state in the frontier (1 mark).
2. If the frontier is empty, stop: there is no answer (1 mark).
3. Take one node from the frontier (1 mark).
4. If it is a goal, return the path to it (1 mark).
5. If not, add its children to the frontier, and go back to line 2 (1 mark).

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

### (b) Oldest, newest, cheapest
<!-- q: open id="837e3477" marks="5" -->

The general loop becomes a different method when you change which node leaves the frontier next. Name the method if you take (i) the oldest node, (ii) the newest node, (iii) the node with the cheapest path so far. Then name two other uninformed methods. (5 marks)

<details><summary>Solution</summary>

1. (i) **Breadth-first search** (1 mark).
2. (ii) **Depth-first search** (1 mark).
3. (iii) **Uniform-cost search** (1 mark).

Any two of these: depth-limited search, iterative deepening, bidirectional search (2 marks).

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

### (c) Blind or informed?
<!-- q: open id="7345ba2a" marks="4" -->

What is the difference between an uninformed (blind) search and an informed (heuristic) search? Give an example of the extra knowledge for a road map. (4 marks)

<details><summary>Solution</summary>

A **blind** search knows only the problem: the states, the actions and the goal test (1 mark). It can't tell which state is closer to the goal (1 mark). An **informed** search also has an estimate of how far the goal is (1 mark). For a road map, that can be the straight-line distance to the goal (1 mark).

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]], [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics]].

</details>

## Question 3

### (a) Three levels
<!-- q: open id="9cdc3d7c" marks="10" -->

A game tree has MAX at the top, two MIN nodes below it, and two MAX nodes below each MIN node. The end values, in pairs from left to right, are (7, 3), (5, 9), (2, 8) and (6, 1). Draw the tree, back the values up, and give MAX's first move. (10 marks)

<details><summary>Solution</summary>

**The lower MAX nodes** take the larger of each pair: 7, 9, 8 and 6 (4 marks).

**The MIN nodes** take the smaller: from 7 and 9, **7**; from 8 and 6, **6** (2 marks).

**The top** takes the larger of 7 and 6, which is **7** (1 mark). So MAX goes **left** (1 mark).

![The three-level tree. The lower MAX nodes have 7, 9, 8 and 6. The MIN nodes have 7 and 6. The top has 7](../../artificial-intelligence/images/ccmas518-m3-minimax.svg)

**What to check in your drawing** (2 marks): the levels go MAX, MIN, MAX, and the end values are in the right order.

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]].

</details>

### (b) How big is the game?
<!-- q: open id="870d4a4d" marks="5" -->

In a small game, each player always has 3 moves, and the game ends after 4 moves. How many end positions are there? What does this tell you about chess, with about 35 moves at each turn? (5 marks)

<details><summary>Solution</summary>

**What we want:** $N = ?$

$$\begin{aligned}
N &= \text{moves}^{\text{depth}} &&\text{put the values in} \\
N &= 3^4 &&\text{work out the power} \\
N &= \mathbf{81}
\end{aligned}$$

This earns (3 marks).

The number grows by multiplying at every move (1 mark). With 35 moves, even 4 turns give about 1.5 million positions, so a program can't look at a whole game of chess. It must stop early and prune (1 mark).

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]], [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

## Question 4

### (a) Which group is it closer to?
<!-- q: open id="9f2d46b6" marks="6" -->

A fruit is described by two features: sweetness and firmness. The mean of the ripe mangoes is (8, 3), and the mean of the unripe ones is (3, 8). A new mango is (6, 4). Use the minimal distance classifier to decide which class it belongs to. (6 marks)

<details><summary>Solution</summary>

**What we know:** the two means and the new point. **What we want:** the squared distances $d_r^2,\ d_u^2 = ?$

$$\begin{aligned}
d_r^2 &= (x - x_r)^2 + (y - y_r)^2 &&\text{put the values in} \\
d_r^2 &= (6 - 8)^2 + (4 - 3)^2 &&\text{subtract in the bracket} \\
d_r^2 &= (-2)^{2} + (4 - 3)^{2} &&\text{square -2} \\
d_r^2 &= 4 + (4 - 3)^{2} &&\text{subtract in the bracket} \\
d_r^2 &= 4 + 1^{2} &&\text{square 1} \\
d_r^2 &= 4 + 1 &&\text{add} \\
d_r^2 &= \mathbf{5}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
d_u^2 &= (x - x_u)^2 + (y - y_u)^2 &&\text{put the values in} \\
d_u^2 &= (6 - 3)^2 + (4 - 8)^2 &&\text{subtract in the bracket} \\
d_u^2 &= 3^{2} + (4 - 8)^{2} &&\text{square 3} \\
d_u^2 &= 9 + (4 - 8)^{2} &&\text{subtract in the bracket} \\
d_u^2 &= 9 + (-4)^{2} &&\text{square -4} \\
d_u^2 &= 9 + 16 &&\text{add} \\
d_u^2 &= \mathbf{25}
\end{aligned}$$

This earns (2 marks).

5 is smaller than 25, so the mango is **ripe** (2 marks). We don't need the square roots, because they keep the same order.

![Two class means and the new mango on a plane of sweetness and firmness. The new one is much closer to the ripe mean](../../artificial-intelligence/images/ccmas518-m3-distance.svg)

**Revise:** [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]], [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (b) Data or information?
<!-- q: open id="cb86cca0" marks="5" -->

What is the difference between data and information? Sort these: (i) "Mango 17: sweetness 8, firmness 3", (ii) "Sell mango 17 today". Which one goes into a pattern-recognition system, and which one comes out? (5 marks)

<details><summary>Solution</summary>

**Data** is raw facts and numbers (1 mark). **Information** is data that has been processed, so that you can decide something with it (1 mark).

(i) is **data** (1 mark), and (ii) is **information** (1 mark). Data goes in and information comes out (1 mark).

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (c) A good face reader
<!-- q: open id="1b759f9c" marks="4" -->

A phone unlocks when it sees its owner's face. Name four things that a good pattern-recognition system should be able to do, as the phone would do them. (4 marks)

<details><summary>Solution</summary>

1. Recognise the owner's face quickly and correctly (1 mark).
2. Deal with a face that it has never seen: say "not the owner" (1 mark).
3. Recognise the owner from different angles (1 mark).
4. Recognise the owner when part of the face is hidden, for example by glasses (1 mark).

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

## Question 5

### (a) A row of lights
<!-- q: sketch id="1ce9548d" marks="8" -->

Seven lights stand in a row. Only the middle one is on. At each step, a light is on if **exactly one** of its two neighbours was on in the step before. Outside the row everything is off. Draw the row at the start and for the next three steps. (8 marks)

<details><summary>Solution</summary>

![Four rows of seven lights. First only light 4 is on. Then 3 and 5. Then 2 and 6. Then 1, 3, 5 and 7](../../artificial-intelligence/images/ccmas518-m3-lights.svg)

**What to check in your drawing:**

- Start: light 4 (1 mark).
- Step 1: lights 3 and 5 (2 marks).
- Step 2: lights 2 and 6. Light 4 has two neighbours on, so it is off (2 marks).
- Step 3: lights 1, 3, 5 and 7 (3 marks).

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

### (b) Rules without a boss
<!-- q: open id="5367d825" marks="4" -->

What is this row of lights called in AI? Explain why it is a self-organising system. (4 marks)

<details><summary>Solution</summary>

It is a **cellular automaton** (1 mark). Each light looks only at its two neighbours (1 mark). Nobody controls the whole row (1 mark), but a pattern appears in the whole row (1 mark).

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

### (c) Why AI likes it
<!-- q: open id="b0134f1c" marks="3" -->

Give one weakness of a system with one central controller, and say how a self-organising system avoids it. (3 marks)

<details><summary>Solution</summary>

If the controller breaks, everything stops (1 mark). It can also become slow when the system grows. In a self-organising system, the work is shared among many simple parts (1 mark), so the rest go on when one of them fails (1 mark).

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

## Question 6

### (a) Eight servers
<!-- q: open id="1069257f" marks="6" -->

One of 8 servers has failed, and each is equally likely. How many bits of information does its number give? A test tells you if the failed server is in one half or in the other half. How many tests do you need? (6 marks)

<details><summary>Solution</summary>

**What we know:** $p = \dfrac{1}{8}$ for each server (1 mark). **What we want:** $I = ?$

$$\begin{aligned}
I &= \log_2 \dfrac{1}{p} &&\text{put the value in} \\
I &= \log_2 8 &&\text{count the 2s in $2 \times 2 \times 2 = 8$} \\
I &= \mathbf{3 \text{ bits}}
\end{aligned}$$

This earns (3 marks). Each test gives at most 1 bit, so you need **3** tests: 8, then 4, then 2, then 1 (2 marks).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) Two pieces of news
<!-- q: open id="0930e535" marks="5" -->

Two events are independent. One has probability 1/4 and the other 1/8. Find the information in each, and in both together. Show that it adds up. (5 marks)

<details><summary>Solution</summary>

The first: 2 bits (1 mark). The second: 3 bits (1 mark).

Together the probability is $p = ?$

$$\begin{aligned}
p &= p_1 \times p_2 &&\text{put the values in} \\
p &= \dfrac{1}{4} \times \dfrac{1}{8} &&\text{divide 1 by 4} \\
p &= 0.25 \times \frac{1}{8} &&\text{divide} \\
p &= 0.25 \times 0.125 &&\text{multiply} \\
p &= \mathbf{0.03125}
\end{aligned}$$

This earns (1 mark).

That is $\dfrac{1}{32}$, or $2^{-5}$, which is **5 bits** (1 mark). And 2 and 3 make 5, so the information adds (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (c) Advice for a friend
<!-- q: open id="a158afb2" marks="4" -->

A friend buys things because they look nice, and is always broke. Give the friend four rules for making rational decisions. (4 marks)

<details><summary>Solution</summary>

Any four, 1 each (4 marks):

1. Compare the benefits and the costs of each choice.
2. Count the opportunity cost: what else could this money do?
3. For "which one", take the choice with the greatest net benefit.
4. For "how many", decide one step at a time.
5. Take a step only if its marginal benefit is more than its marginal cost.

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

## About this mock exam

We hold no past paper for the CCMAS SSG 518, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 518 mocks together touch every topic on the course page. Every answer is worked out, and every picture drawn, by `scripts/diagrams/ccmas518_mocks.py`.
