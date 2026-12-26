---
id: e7a8ff39-cead-4db6-86e8-9f7b76e69c47
kind: exam
minutes: 120
choose: 4
---

# SSG 518 Mock Exam 1

A gas delivery, a fishing contest and a tray of eggs. This paper covers formulating a problem, minimax, information, pattern recognition, ants, and choosing well. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show every step of a search or a trace, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

A rider must take a gas cylinder from the depot (D) to a customer (G). The roads, in kilometres, are: D–A 4, D–B 2, B–A 1, A–G 5, B–C 7 and C–G 1. Every road can be used both ways.

### (a) Write the problem down
<!-- q: open id="f076ed85" marks="6" -->

Give the five parts of this problem, as an AI program needs them. (6 marks)

<details><summary>Solution</summary>

1. **Initial state:** at D (1 mark).
2. **Actions:** drive along any road that leaves the place where you are. At D: go to A or go to B (1 mark).
3. **Transition model:** driving from D to A puts you at A, and so on (1 mark).
4. **Goal test:** am I at G? (1 mark)
5. **Path cost:** the sum of the kilometres along the path (1 mark).

The first three together make the **state space**, which here has 5 states (1 mark).

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

### (b) Fewest roads or shortest way?
<!-- q: open id="83b8af0c" marks="5" -->

With the same map (D–A 4, D–B 2, B–A 1, A–G 5, B–C 7, C–G 1), find the path from D to G with the fewest roads, and the path with the fewest kilometres. (5 marks)

<details><summary>Solution</summary>

Four paths never visit a place twice:

| Path | Roads | Kilometres |
| --- | --- | --- |
| D → A → G | 2 | 4 + 5 = 9 |
| D → B → A → G | 3 | 2 + 1 + 5 = 8 |
| D → B → C → G | 3 | 2 + 7 + 1 = 10 |
| D → A → B → C → G | 4 | 4 + 1 + 7 + 1 = 13 |

The table earns (3 marks). The fewest roads is **D → A → G**, with 2 (1 mark). The shortest is **D → B → A → G**, 8 km, although it has more roads (1 mark).

![The map with the two paths. The path through A alone has two roads and 9 kilometres. The path through B and A has three roads and 8 kilometres](../../artificial-intelligence/images/ccmas518-m1-map.svg)

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

### (c) The road is closed
<!-- q: open id="d837012f" marks="4" -->

After the rider leaves, a policeman says that the road A–G is closed. Which of the five steps of problem solving deals with this? What should the agent do? (4 marks)

<details><summary>Solution</summary>

**Execution and monitoring** (2 marks). The agent must notice that the plan no longer works (1 mark), and plan again from where it is now, for example from A back through B and C to G (1 mark).

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

## Question 2

MAX moves first and chooses one of three moves: L, M or R. MIN then answers. The values at the end, for MAX, are L: 3 and 12; M: 8 and 2; R: 4 and 6.

### (a) What should MAX do?
<!-- q: open id="20355c5b" marks="8" -->

Draw the game tree, back the values up, and give MAX's best move. (8 marks)

<details><summary>Solution</summary>

MIN chooses the smallest value below it:

- L: the smaller of 3 and 12 is **3** (1 mark).
- M: the smaller of 8 and 2 is **2** (1 mark).
- R: the smaller of 4 and 6 is **4** (1 mark).

MAX chooses the largest of 3, 2 and 4, which is **4** (1 mark). So MAX plays **R** (1 mark).

![The game tree. The three MIN nodes have the values 3, 2 and 4, and MAX at the top has 4](../../artificial-intelligence/images/ccmas518-m1-minimax.svg)

**What to check in your drawing** (3 marks): MAX is at the top, the three MIN nodes are below it, and the six end values are in the right order.

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]].

</details>

### (b) The rule in one sentence
<!-- q: open id="2d856c0c" marks="4" -->

What is minimax? What does it suppose about the other player? (4 marks)

<details><summary>Solution</summary>

> **Minimax is a decision rule that picks the move whose worst result is the best.**

That earns (2 marks). It supposes that the other player always plays the move that is worst for you (2 marks).

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]].

</details>

### (c) A careless opponent
<!-- q: open id="df8d1ed1" marks="3" -->

In that game, move L leads to 3 or 12, and move R leads to 4 or 6. MIN is a small child who plays at random. Is R still the best move on average? (3 marks)

<details><summary>Solution</summary>

At random, L gives an average of 7.5, and R gives an average of 5 (2 marks). So **L** is better against this player (1 mark). Minimax is the safe choice against a good player, not always the best against a bad one.

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]].

</details>

## Question 3

A weather station sends one of four messages each day: sunny, with probability 1/2; cloudy, 1/4; rain, 1/8; storm, 1/8.

### (a) How much news is in a day?
<!-- q: open id="df27133f" marks="8" -->

Find the information in each message, in bits. Then find the entropy of the station. (8 marks)

<details><summary>Solution</summary>

The formula is $I = -\log_2 p$ (1 mark). Count how many times you must halve 1 to get $p$: sunny 1 bit, cloudy 2 bits, rain 3 bits and storm 3 bits (3 marks).

**What we know:** the four probabilities and the four values of $I$. **What we want:** $H = ?$

$$\begin{aligned}
H &= p_1I_1 + p_2I_2 + p_3I_3 + p_4I_4 &&\text{put the values in} \\
H &= \dfrac{1}{2} \times 1 + \dfrac{1}{4} \times 2 + \dfrac{1}{8} \times 3 + \dfrac{1}{8} \times 3 &&\text{divide 1 by 2} \\
H &= 0.5 \times 1 + \frac{1}{4} \times 2 + \frac{1}{8} \times 3 + \frac{1}{8} \times 3 &&\text{multiply 0.5 by 1} \\
H &= 0.5 + \frac{1}{4} \times 2 + \frac{1}{8} \times 3 + \frac{1}{8} \times 3 &&\text{divide 1 by 4} \\
H &= 0.5 + 0.25 \times 2 + \frac{1}{8} \times 3 + \frac{1}{8} \times 3 &&\text{multiply 0.25 by 2} \\
H &= 0.5 + 0.5 + \frac{1}{8} \times 3 + \frac{1}{8} \times 3 &&\text{divide 1 by 8} \\
H &= 0.5 + 0.5 + 0.125 \times 3 + \frac{1}{8} \times 3 &&\text{multiply 0.125 by 3} \\
H &= 0.5 + 0.5 + 0.375 + \frac{1}{8} \times 3 &&\text{divide 1 by 8} \\
H &= 0.5 + 0.5 + 0.375 + 0.125 \times 3 &&\text{multiply 0.125 by 3} \\
H &= 0.5 + 0.5 + 0.375 + 0.375 &&\text{add 0.5} \\
H &= 1 + 0.375 + 0.375 &&\text{add 0.375} \\
H &= 1.375 + 0.375 &&\text{add} \\
H &= \mathbf{1.75 \text{ bits}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) The most surprising message
<!-- q: open id="43a5043c" marks="4" -->

Which of the weather messages (sunny 1/2, cloudy 1/4, rain 1/8, storm 1/8) tell you the most? What would the entropy be if all four were equally likely? (4 marks)

<details><summary>Solution</summary>

**Rain and storm**, because they are the rarest (1 mark). Information is a measure of surprise (1 mark).

With four equal messages, each has $p = 1/4$, which is 2 bits, so the entropy is **2 bits** (1 mark). That is the most it can be for four messages (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (c) A big empty file
<!-- q: open id="e141f9ea" marks="3" -->

A file of 1 GB contains only zeros. Does it have a lot of information? Explain. (3 marks)

<details><summary>Solution</summary>

**No** (1 mark). You always know what comes next, so nothing surprises you (1 mark). Its entropy is almost 0. Entropy is about how uncertain the source is, not about how long the file is (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

## Question 4

### (a) Five steps to an egg checker
<!-- q: open id="cfad27f3" marks="5" -->

A farm wants a machine that sorts good eggs from bad ones. Name the five steps of building a pattern-recognition system, in order, with a few words about the eggs for each. (5 marks)

<details><summary>Solution</summary>

1. **Data collection:** photograph and weigh many eggs (1 mark).
2. **Feature choice:** use colour, weight and cracks, not the hen's name (1 mark).
3. **Model choice:** choose a kind of classifier (1 mark).
4. **Training:** show it the eggs with their labels, good or bad (1 mark).
5. **Evaluation:** test it on eggs that it has not seen (1 mark).

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (b) Named groups or unknown groups?
<!-- q: open id="efc09a63" marks="5" -->

What is the difference between classification and clustering? Say which one each of these is: (i) sorting letters into "bill", "advert" and "personal", (ii) finding which customers of a shop are alike. (5 marks)

<details><summary>Solution</summary>

- **Classification:** the groups are known, and the machine learns from **labelled** examples (2 marks).
- **Clustering:** there are no labels, and the machine finds the groups itself (1 mark).

(i) is **classification** (1 mark), and (ii) is **clustering** (1 mark).

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (c) Keep some eggs back
<!-- q: open id="b9080740" marks="5" -->

You have 650 labelled eggs, and you train with 80% of them. How many are for training, and how many for testing? Why must the two sets be kept apart? (5 marks)

<details><summary>Solution</summary>

**What we know:** 650 eggs, 80%. **What we want:** $n_{train},\ n_{test} = ?$

$$\begin{aligned}
n_{train} &= \text{share} \times \text{all} &&\text{put the values in} \\
n_{train} &= 0.8 \times 650 &&\text{multiply} \\
n_{train} &= \mathbf{520}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
n_{test} &= \text{all} - n_{train} &&\text{put the values in} \\
n_{test} &= 650 - 520 &&\text{subtract} \\
n_{test} &= \mathbf{130}
\end{aligned}$$

This earns (1 mark).

If you test with the same eggs, a machine that only **memorised** them gets full marks (1 mark). New eggs show if it really learned (1 mark).

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

## Question 5

### (a) No ant is in charge
<!-- q: open id="d003fe78" marks="6" -->

Ants find the shortest way to food, although no ant knows the map. Each ant leaves a smell on its path, and ants prefer the stronger smell. Name the three components of a self-organising system, and find each one in the ants. (6 marks)

<details><summary>Solution</summary>

1. **Local interactions:** an ant only smells the ground near it (2 marks).
2. **Feedback:** a short path is finished more often, so it smells more, so more ants use it (positive). Old smell fades away (negative) (2 marks).
3. **Emergence:** a clear line of ants appears on the short path, and nobody planned it (2 marks).

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

### (b) Four types
<!-- q: open id="fad6bac6" marks="5" -->

Name the four types of self-organising system used in AI. For any one of them, say what it is used for. (5 marks)

<details><summary>Solution</summary>

**Self-organising maps, cellular automata, multi-agent systems and evolutionary algorithms** (4 marks).

One use earns (1 mark). For example, a self-organising map puts similar customers close together on a flat grid, so that you can see the groups.

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

### (c) When order goes wrong
<!-- q: open id="a01aef08" marks="4" -->

Give one example where self-organisation gives a bad result. Which kind of feedback was too strong, and which was missing? (4 marks)

<details><summary>Solution</summary>

For example, **groupthink**: people in a meeting agree with one another until they all accept a bad plan (2 marks). Positive feedback was too strong (1 mark), and there was no negative feedback, such as a person who asks hard questions (1 mark).

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

## Question 6

### (a) Which phone?
<!-- q: open id="149b70bf" marks="6" -->

A student can buy one of three phones. The benefits, in thousands of naira, are A 180, B 250 and C 120. The costs are A 150, B 270 and C 80. The student loves B. Which one is the rational choice? (6 marks)

<details><summary>Solution</summary>

**What we know:** the benefits and costs. **What we want:** the net benefit of each, $N_A,\ N_B,\ N_C = ?$

$$\begin{aligned}
N_A &= \text{benefit} - \text{cost} &&\text{put the values in} \\
N_A &= 180 - 150 &&\text{subtract} \\
N_A &= \mathbf{30}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
N_B &= \text{benefit} - \text{cost} &&\text{put the values in} \\
N_B &= 250 - 270 &&\text{subtract} \\
N_B &= \mathbf{-20}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
N_C &= \text{benefit} - \text{cost} &&\text{put the values in} \\
N_C &= 120 - 80 &&\text{subtract} \\
N_C &= \mathbf{40}
\end{aligned}$$

This earns (1 mark).

Never choose a negative net benefit, so B is out (1 mark). C has the highest, ₦40,000, so choose **C** (2 marks).

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

### (b) How many helpers?
<!-- q: open id="cde9126d" marks="6" -->

A farmer can hire helpers for the harvest at ₦4,500 each. The first helper saves crops worth ₦9,000, the second ₦7,000, the third ₦5,000 and the fourth ₦3,000. How many should be hired? What is the total net benefit? (6 marks)

<details><summary>Solution</summary>

Take each step only if its marginal benefit is more than its marginal cost (1 mark). 9,000, 7,000 and 5,000 are more than 4,500. 3,000 is not. So hire **3** (2 marks).

**What we want:** $N = ?$ in naira.

$$\begin{aligned}
N &= \text{total benefit} - \text{total cost} &&\text{put the values in} \\
N &= (9000 + 7000 + 5000) - 3 \times 4500 &&\text{add 7000 in the bracket} \\
N &= (16{,}000 + 5000) - 3 \times 4500 &&\text{add in the bracket} \\
N &= 21{,}000 - 3 \times 4500 &&\text{multiply} \\
N &= 21{,}000 - 13{,}500 &&\text{subtract} \\
N &= \mathbf{7{,}500}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

### (c) The money you didn't notice
<!-- q: open id="49f87294" marks="3" -->

You spend ₦100,000 on a phone. What is the opportunity cost? Why should a rational person think about it? (3 marks)

<details><summary>Solution</summary>

The **opportunity cost** is the best other thing that you could have done with the money, such as paying for a course (2 marks). If that is worth more to you than the phone, the phone is a bad choice, even if you like it (1 mark).

**Revise:** [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]].

</details>

## About this mock exam

We hold no past paper for the CCMAS SSG 518, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 518 mocks together touch every topic on the course page. Every answer is worked out, and every picture drawn, by `scripts/diagrams/ccmas518_mocks.py`.
