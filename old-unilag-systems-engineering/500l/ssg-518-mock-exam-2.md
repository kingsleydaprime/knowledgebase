---
id: 5a70cd29-756e-4cdc-8809-2e49dbff6700
kind: exam
minutes: 120
choose: 3
---

# SSG 518 Mock Exam 2: The 2019/2020 SSG 503 Paper

This is the real 2019/2020 first-semester SSG 503 (Artificial Intelligence) exam, set out as a timed paper. SSG 503 covered the same topics as SSG 518 does now. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer any **three** questions. Each question carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes a question. Worked answers open after you submit; mark your answers against them honestly, step by step.

## Question 1

### (i) Three definitions
<!-- q: open id="2aa3d817" marks="3" -->

Define the following: (a) Pattern recognition. (b) Data. (c) Information. (3 marks)

<details><summary>Solution</summary>

- **Pattern recognition (1 mark)** is finding similarities, trends and regularities in data, and using them to put each item in a class or group. Example: a phone that knows your face.
- **Data (1 mark)** is raw facts and figures collected by observing or measuring. Example: "Mango 17: sweetness 8, firmness 3."
- **Information (1 mark)** is data that has been processed and organised so that it means something and can help you decide. Example: "Mango 17 is ripe, so sell it today."

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (ii) The steps of a pattern recognition system
<!-- q: open id="ab091085" marks="5" -->

With the aid of a diagram, discuss the various steps involved in a pattern recognition system. (5 marks)

<details><summary>Solution</summary>

![The steps in pattern recognition: data collection, feature choice, model choice, training the classifier, then evaluating the classifier, after which the process terminates.](../../artificial-intelligence/images/qb-pr-steps.svg)

One mark for each step, drawn and explained:

1. **Data collection (1 mark).** Gather the data used to train and test the system, such as photos of ripe and unripe mangoes.
2. **Feature choice (1 mark).** Pick the measurements that help tell the classes apart, such as colour and firmness.
3. **Model choice (1 mark).** Pick a model that suits the data: statistical, structural or neural network.
4. **Training the classifier (1 mark).** Show the model examples whose classes are known, so that it learns the pattern.
5. **Evaluation (1 mark).** Test it on examples it has never seen. If it does badly, go back for better data, features or another model.

**What to check in your diagram:** five labelled boxes, in this order, joined by arrows.

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (iii) Areas of pattern recognition
<!-- q: open id="aafe08cc" marks="4" -->

Discuss at least four different areas of pattern recognition. (4 marks)

<details><summary>Solution</summary>

"Areas" here means the places it is used. For each one, say what goes in and what comes out.

1. **Reading characters (1 mark).** A scanned page goes in, and typed letters come out. Banks use it to read cheques.
2. **Recognising people (1 mark).** A fingerprint or a face goes in, and a name comes out. Phones and BVN registration use it.
3. **Recognising speech (1 mark).** The sound of a voice goes in, and words come out. Voice typing uses it.
4. **Medical diagnosis (1 mark).** An X-ray goes in, and "healthy" or "shows a tumour" comes out for a doctor to check.

Any other four real uses earn the marks too, such as spotting plant disease from photos of leaves, catching spam or finding card fraud.

**Revise:** [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]].

</details>

### (iv) The models used in pattern recognition
<!-- q: open id="e4e84570" marks="8" -->

Discuss the various models used in pattern recognition, stating their advantages and disadvantages. (8 marks)

<details><summary>Solution</summary>

There are three main kinds. For each, give what it is, one advantage and one disadvantage.

**Statistical models (2 marks).** They describe each class with numbers and probabilities. A new item goes to the class it most probably came from. Examples: naive Bayes and Gaussian models.

- **Advantage:** they give the best possible results when the spread of the data is known.
- **Disadvantage:** they do badly when the spread you assumed is wrong.

**Structural (syntactic) models (2 marks).** They describe a pattern by its parts and how the parts join, like grammar rules. The letter A is two slanted strokes that meet at the top, with a flat stroke across.

- **Advantage:** they can describe how parts are related, which a list of numbers can't do.
- **Disadvantage:** the rules are hard to write, and checking them takes a lot of computing.

**Neural network models (2 marks).** They copy the way brain cells are joined, and learn the pattern from many labelled examples.

- **Advantage:** high accuracy, even on noisy data such as photos and speech.
- **Disadvantage:** they need a lot of data and computing power, and it is hard to say why they gave an answer.

**Choosing between them (2 marks).** Start with a statistical model for a few measured features, such as the sweetness and firmness of a mango. Use a structural model when the pattern has clear parts, such as a circuit diagram. Use a neural network when there is plenty of messy data, such as photos of faces.

Some books add a fourth kind, **template matching**: lay the new item over a stored picture of each class and pick the closest. It is simple, but it fails when the item is turned or resized.

**Revise:** [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]], [[machine-learning/06-classical-ml/34-pattern-recognition-3|Pattern Recognition 3]].

</details>

## Question 2

### (i) Entropy
<!-- q: open id="5b480c64" marks="2" -->

What is entropy as applied to information theory? (2 marks)

<details><summary>Solution</summary>

**Entropy is the average amount of uncertainty in a random variable, measured in bits (1 mark).** It tells you how surprised you should expect to be by the result.

$$H(X) = -\sum p(x) \log_2 p(x)$$

Here $p(x)$ is the probability of each result, and the sum goes over every result. A fair coin has an entropy of 1 bit. A coin with two heads has an entropy of 0, because there is nothing to be unsure about **(1 mark)**.

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (ii) Entropy from a joint table
<!-- q: open id="92b5fd00" marks="15" -->

Find the entropy of the following. (15 marks)

| X | Y | P(X, Y) |
| --- | --- | --- |
| \* | \* | 1/8 |
| 1 | a | 1/16 |
| 0 | b | 1/8 |
| 1 | c | 1/2 |
| 0 | d | 1/16 |
| 0 | a | 1/4 |
| 1 | b | 1/8 |
| 0 | c | 1/4 |
| 1 | d | 1/2 |

*The paper doesn't say which entropy it wants, so find $H(X, Y)$, $H(X)$ and $H(Y)$, then the conditional entropies and the mutual information. Check the table before you start.*

<details><summary>Solution</summary>

**Step 1: check the table (2 marks).** Probabilities must add up to 1. Write them all in sixteenths:

$$\begin{aligned}
\text{total} &= \sum P(X, Y) &&\text{put the values in, in sixteenths} \\
\text{total} &= \frac{2 + 1 + 2 + 8 + 1 + 4 + 2 + 4 + 8}{16} &&\text{add} \\
\text{total} &= \frac{32}{16} &&\text{divide} \\
\text{total} &= 2
\end{aligned}$$

The table adds up to 2, so it is not a proper set of probabilities. Say so in your answer, then fix it: divide every entry by 2.

**Step 2: the joint entropy (4 marks).** The formula is $H(X, Y) = -\sum p \log_2 p$. Work out $-p \log_2 p$ for each row, using the halved $p$:

| X | Y | Printed | Halved, $p$ | $-p \log_2 p$ |
| --- | --- | --- | --- | --- |
| \* | \* | 1/8 | 1/16 | 0.25000 |
| 1 | a | 1/16 | 1/32 | 0.15625 |
| 0 | b | 1/8 | 1/16 | 0.25000 |
| 1 | c | 1/2 | 1/4 | 0.50000 |
| 0 | d | 1/16 | 1/32 | 0.15625 |
| 0 | a | 1/4 | 1/8 | 0.37500 |
| 1 | b | 1/8 | 1/16 | 0.25000 |
| 0 | c | 1/4 | 1/8 | 0.37500 |
| 1 | d | 1/2 | 1/4 | 0.50000 |

Add the last column: $H(X, Y) = 2.8125$ bits.

**Step 3: the entropy of X (3 marks).** Add the halved probabilities for each value of $X$, then use $H(X) = -\sum p \log_2 p$ again.

| Value | $p$ | $-p \log_2 p$ |
| --- | --- | --- |
| $X$ = \* | 1/16 | 0.2500 |
| $X$ = 1 | 19/32 | 0.4465 |
| $X$ = 0 | 11/32 | 0.5296 |

Add the last column: $H(X) \approx 1.2261$ bits.

**Step 4: the entropy of Y (3 marks).** Do the same for each value of $Y$.

| Value | $p$ | $-p \log_2 p$ |
| --- | --- | --- |
| $Y$ = \* | 1/16 | 0.2500 |
| $Y$ = a | 5/32 | 0.4184 |
| $Y$ = b | 1/8 | 0.3750 |
| $Y$ = c | 3/8 | 0.5306 |
| $Y$ = d | 9/32 | 0.5147 |

Add the last column: $H(Y) \approx 2.0888$ bits. (The rounded terms add to 2.0887. Keep more decimal places on your calculator until the end.)

**Step 5: the conditional entropies (2 marks).** $H(Y \mid X)$ is what is left to learn about $Y$ once you know $X$:

$$\begin{aligned}
H(Y \mid X) &= H(X, Y) - H(X) &&\text{put the values in} \\
H(Y \mid X) &= 2.8125 - 1.2261 &&\text{subtract} \\
H(Y \mid X) &= 1.5864 \text{ bits}
\end{aligned}$$

$$\begin{aligned}
H(X \mid Y) &= H(X, Y) - H(Y) &&\text{put the values in} \\
H(X \mid Y) &= 2.8125 - 2.0888 &&\text{subtract} \\
H(X \mid Y) &= 0.7237 \text{ bits}
\end{aligned}$$

**Step 6: the mutual information (1 mark).** This is how much one variable tells you about the other:

$$\begin{aligned}
I(X; Y) &= H(X) + H(Y) - H(X, Y) &&\text{put the values in} \\
I(X; Y) &= 1.2261 + 2.0888 - 2.8125 &&\text{add the first two} \\
I(X; Y) &= 3.3149 - 2.8125 &&\text{subtract} \\
I(X; Y) &= 0.5024 \text{ bits}
\end{aligned}$$

**Check:** no answer is negative, and $I(X; Y)$ is smaller than both $H(X)$ and $H(Y)$, as it must be. If you skip Step 1, you get answers that break these rules.

**Revise:** [[information-theory/02-entropy-joint-conditional-and-mutual|Entropy, Joint, Conditional and Mutual Information]].

</details>

### (iii) Self-organising systems
<!-- q: open id="fcb0786a" marks="3" -->

Give three examples of self-organising systems and explain why each can be said to be a self-organising system. (3 marks)

<details><summary>Solution</summary>

A system is self-organising when order appears by itself: each part follows simple rules about its neighbours, and nobody is in charge.

1. **A flock of birds (1 mark).** Each bird only stays close to its neighbours without hitting them. The whole flock still moves as one shape, with no leader giving orders.
2. **An ant colony (1 mark).** Each ant follows the smell left by other ants. Short paths to food get more smell, so the colony finds the short path, though no ant planned it.
3. **A self-organising map (1 mark).** The units of this neural network compete for each input. Similar inputs end up next to each other, though nobody told the network the classes.

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

## Question 3

### (i) Cryptarithmetic
<!-- q: open id="3dd3602b" marks="2" -->

What is cryptarithmetic? (2 marks)

<details><summary>Solution</summary>

**Cryptarithmetic is a puzzle in which the digits of a sum are replaced by letters, and you must find the digit for each letter (1 mark).**

The rules **(1 mark)**: each letter stands for one digit from 0 to 9, different letters stand for different digits, no number starts with 0, and the sum must be correct.

**Revise:** [[artificial-intelligence/05-constraint-satisfaction/02-cryptarithmetic-1|Cryptarithmetic 1]].

</details>

### (ii) `BASE + BALL = GAMES`
<!-- q: open id="11c6bd1e" marks="8" -->

Solve the following cryptarithmetic problem: (8 marks)

```
    B A S E
  + B A L L
  ---------
  G A M E S
```

<details><summary>Solution</summary>

**Step 1: write each column (2 marks).** Start from the right. The carries are $c_1$, $c_2$ and $c_3$, and each one is 0 or 1. `GAMES` is one digit longer than the numbers added, so its first letter is the last carry: **G = 1**.

| Column | Equation |
| --- | --- |
| Units | $E + L = S + 10c_1$ |
| Tens | $S + L + c_1 = E + 10c_2$ |
| Hundreds | $2A + c_2 = M + 10c_3$ |
| Thousands | $2B + c_3 = A + 10$ |

**Step 2: find L (2 marks).** Add the units and tens equations, so that E and S cancel:

$$\begin{aligned}
E + 2L + S + c_1 &= S + E + 10c_1 + 10c_2 &&\text{subtract } E \text{ and } S \text{ from both sides} \\
2L + c_1 &= 10c_1 + 10c_2 &&\text{subtract } c_1 \text{ from both sides} \\
2L &= 9c_1 + 10c_2
\end{aligned}$$

$2L$ is even, so $9c_1$ must be even. That makes $c_1 = 0$, and then $2L = 10c_2$, so $L$ is 0 or 5. If $L = 0$, the units column says $E = S$, which is not allowed. So **L = 5** and $c_2 = 1$.

**Step 3: find B, A and M (2 marks).** Now $2A + 1 = M + 10c_3$ and $A = 2B + c_3 - 10$. Try both values of $c_3$. The digits 1 and 5 are already used.

If $c_3 = 0$, then $2A + 1$ is below 10, so A is at most 4:

| B | A = 2B − 10 | M = 2A + 1 | Verdict |
| --- | --- | --- | --- |
| 6 | 2 | 5 | no, 5 is L |
| **7** | **4** | **9** | **works** |
| 8 | 6 | | no, A is over 4 |

If $c_3 = 1$, then $2A + 1$ is 10 or more, so A is at least 5:

| B | A = 2B − 9 | M = 2A − 9 | Verdict |
| --- | --- | --- | --- |
| 7 | 5 | | no, 5 is L |
| 8 | 7 | 5 | no, 5 is L |
| 9 | 9 | | no, A and B are the same |

So **B = 7, A = 4 and M = 9**.

**Step 4: find E and S (1 mark).** With $c_1 = 0$, the units column gives $S = E + 5$. The digits left are 0, 2, 3, 6 and 8. Only **E = 3 and S = 8** fits.

**Step 5: check (1 mark).**

```
    7 4 8 3
  + 7 4 5 5
  ---------
  1 4 9 3 8
```

The sum is correct and all seven letters have different digits: **B = 7, A = 4, S = 8, E = 3, L = 5, G = 1, M = 9**. No other choice worked, so this is the only answer.

**Revise:** [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]].

</details>

### (iii) Problem solving
<!-- q: open id="92dc367e" marks="1" -->

Define problem solving. (1 mark)

<details><summary>Solution</summary>

**Problem solving is working out a series of actions that takes you from where you are to the goal you want (1 mark).** In AI, an agent finds the problem, describes it exactly, makes a plan and carries it out.

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

### (iv) Measuring a problem-solving system
<!-- q: open id="8c4b080f" marks="4" -->

How do you measure the performance of a problem-solving system? (4 marks)

<details><summary>Solution</summary>

Ask four questions:

1. **Completeness (1 mark).** Does it always find a solution when there is one?
2. **Optimality (1 mark).** Is the solution it finds the best one, with the lowest path cost?
3. **Time complexity (1 mark).** How long does it take? Count the nodes it makes.
4. **Space complexity (1 mark).** How much memory does it need? Count the most nodes it stores at once.

**Revise:** [[artificial-intelligence/02-uninformed-search/02-measuring-a-search-method|Measuring a Search Method]].

</details>

### (v) A problem around you
<!-- q: open id="e928604f" marks="5" -->

Identify a problem around you and, using problem-solving skill, proffer a solution to such a problem. (5 marks)

<details><summary>Solution</summary>

Any real problem will do. The marks are for taking it through the steps. Here is one:

1. **Identify the problem (1 mark).** I keep getting to my 8 am class late, because the road past the main gate is jammed.
2. **Describe it exactly (2 marks).** The **state** is where I am. I **start** at the hostel, and the **goal** is the classroom. An **action** is walking to the next place, and the **cost** is the time it takes. By the main gate, it is 5 minutes and then 15 minutes in the jam. By the library, it is 8 minutes and then 7 minutes.
3. **Make a plan (1 mark).** Compare the total cost of each route: $5 + 15 = 20$ minutes by the gate, and $8 + 7 = 15$ minutes by the library. The library route is 5 minutes shorter, though its first part is longer.
4. **Carry it out and learn (1 mark).** Take the library route for a week and time it. If a path is closed or the times change, update the costs and plan again.

**Revise:** [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

## Question 4

### (i) What a search technique is
<!-- q: open id="22b09d33" marks="1" -->

What is a search technique? (1 mark)

<details><summary>Solution</summary>

**A search technique is a step-by-step way of looking through the possible states of a problem to find a path from the start to a goal (1 mark).** What makes one technique different from another is which state it looks at next.

**Revise:** [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

### (ii) Search methods under the two major techniques
<!-- q: open id="a07b52dc" marks="12" -->

With the aid of diagrams where applicable, discuss at least three search methods under each of the two major search techniques you know, stating their advantages and disadvantages. (12 marks)

<details><summary>Solution</summary>

The two major techniques are **uninformed (blind) search**, which knows only the problem itself, and **informed (heuristic) search**, which also has an estimate $h$ of how far each state is from the goal. Each method earns 2 marks: 1 for how it works, and 1 for an advantage with a disadvantage.

**Uninformed search**

![One tree searched three ways for the goal F. Breadth-first visits A, B, C, D, E, F. Depth-first visits A, B, D, E, C, F. Uniform-cost visits A, B, C, F, because the path to F costs 5 while D costs 6 and E costs 7](../../artificial-intelligence/images/ssg518-m2-blind-methods.svg)

1. **Breadth-first search (2 marks).** It visits every state at one level before going down to the next. *Advantage:* it always finds the goal with the fewest steps. *Disadvantage:* it stores whole levels, so it runs out of memory quickly.
2. **Depth-first search (2 marks).** It follows one branch to the bottom, then backs up and tries the next. *Advantage:* it needs little memory. *Disadvantage:* it can go down an endless branch, and the first goal it finds may not be the best.
3. **Uniform-cost search (2 marks).** It always visits the state that is cheapest to reach so far. *Advantage:* it finds the cheapest path. *Disadvantage:* it spreads out in every direction, so it can be slow.

**Informed search**

![Three heuristic methods. Greedy best-first follows the smallest h through B and reaches the goal at cost 7. A star follows the smallest g plus h, turns to C and reaches the goal at cost 5. Hill climbing goes uphill from the start and stops on a small peak, below the highest one](../../artificial-intelligence/images/ssg518-m2-heuristic-methods.svg)

4. **Greedy best-first search (2 marks).** It visits the state with the smallest $h$, the one that looks closest to the goal. *Advantage:* it is often fast. *Disadvantage:* it ignores the cost already paid, so its path may not be the cheapest. In the picture it pays 7 when 5 was possible.
5. **A\* search (2 marks).** It visits the state with the smallest $f = g + h$, where $g$ is the cost paid so far. *Advantage:* it finds the cheapest path when $h$ is never more than the true cost. *Disadvantage:* it stores every state it has made, so it uses a lot of memory.
6. **Hill climbing (2 marks).** From the current state, it moves to the best neighbour, and stops when no neighbour is better. *Advantage:* it stores only one state. *Disadvantage:* it can get stuck on a small peak (a local maximum), on flat ground (a plateau) or on a ridge.

**Revise:** [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]], [[artificial-intelligence/03-heuristic-search/04-a-star-search-1|A* Search 1]], [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

### (iii) Missionaries and cannibals
<!-- q: open id="acddb692" marks="7" -->

The Missionaries and Cannibals problem is a classic AI puzzle that can be defined as follows:

*On one bank of a river are three missionaries and three cannibals. There is one boat available that can hold up to two people and that they would like to use to cross the river. If the cannibals ever outnumber the missionaries on either of the river's banks, the missionaries will get eaten.*

How can the boat be used to safely carry all the missionaries and cannibals across the river? (7 marks)

<details><summary>Solution</summary>

**Set it up (2 marks).** Write a state as (missionaries on the start bank, cannibals on the start bank, side the boat is on). The start is (3, 3, start) and the goal is (0, 0, far). Each move takes 1 or 2 people across. On each bank, the missionaries must be none at all, or at least as many as the cannibals.

**The crossings (4 marks).** It takes 11, and no shorter way exists. Take off a mark for each unsafe or missing crossing.

| Crossing | The boat carries | Start bank (M, C) | Far bank (M, C) |
| --- | --- | --- | --- |
| Start | | 3, 3 | 0, 0 |
| 1 | 2 cannibals across | 3, 1 | 0, 2 |
| 2 | 1 cannibal back | 3, 2 | 0, 1 |
| 3 | 2 cannibals across | 3, 0 | 0, 3 |
| 4 | 1 cannibal back | 3, 1 | 0, 2 |
| 5 | 2 missionaries across | 1, 1 | 2, 2 |
| 6 | 1 missionary and 1 cannibal back | 2, 2 | 1, 1 |
| 7 | 2 missionaries across | 0, 2 | 3, 1 |
| 8 | 1 cannibal back | 0, 3 | 3, 0 |
| 9 | 2 cannibals across | 0, 1 | 3, 2 |
| 10 | 1 cannibal back | 0, 2 | 3, 1 |
| 11 | 2 cannibals across | 0, 0 | 3, 3 |

![The eleven crossings drawn one row at a time. Triangles are missionaries and circles are cannibals. The boat takes 2 cannibals over and brings 1 back twice, then 2 missionaries over and one of each back, then 2 missionaries over, and then ferries the cannibals](../../artificial-intelligence/images/ssg518-m2-crossings.svg)

**The check (1 mark).** In every row, a bank with missionaries has at least as many missionaries as cannibals. The clever step is crossing 6: one of each goes back, so both banks stay balanced.

**Revise:** [[artificial-intelligence/02-uninformed-search/11-river-crossing-puzzles|River-Crossing Puzzles]].

</details>

## Question 5

### (a) Minimax and alpha-beta pruning
<!-- q: open id="b4331c0f" marks="5" -->

Define the minimax and alpha-beta pruning algorithms, stating their usage and limitations. (5 marks)

<details><summary>Solution</summary>

**Minimax (1 mark)** is a way to choose a move in a two-player game. MAX wants the highest score and MIN wants the lowest. It scores the end positions, then passes the scores up the tree: MAX takes the largest and MIN takes the smallest. So it picks the best move against an opponent who also plays their best.

**Alpha-beta pruning (1 mark)** is minimax that skips branches which can't change the answer. Alpha is the best score MAX is already sure of, and beta is the best MIN is sure of. When $\alpha \ge \beta$, the rest of that branch is skipped. The answer is the same as minimax gives.

**Usage (1 mark).** Both are used in two-player games where both sides see everything and one side's gain is the other's loss, such as chess, draughts, ayo and noughts and crosses.

**Limitation of minimax (1 mark).** The tree grows as $b^m$, with $b$ moves at each turn and $m$ turns, so it is far too slow for a full game of chess. A real program must stop early and guess the score with a heuristic.

**Limitation of alpha-beta (1 mark).** How much it skips depends on the order of the moves. With the best moves first, it looks at about $b^{m/2}$ positions. With the worst order, it skips nothing.

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]], [[artificial-intelligence/04-adversarial-search/06-alpha-beta-pruning-2|Alpha-Beta Pruning 2]].

</details>

### (b) Minimax on Nim
<!-- q: sketch id="f9d44ec2" marks="3" -->

Nim is a two-player game. The rules are as follows. The game starts with a single stack of 7 tokens. At each move a player selects one stack and divides it into two non-empty, non-equal stacks. A player who is unable to move loses the game. Assume two players, MIN and MAX, play Nim. MIN plays first. If a terminal state in the search tree developed is a win for MIN, a utility function of zero is assigned to that state. A utility function of 1 is assigned to a state if MAX wins the game.

Apply the minimax algorithm to the search tree to assign utility functions to all states in the search tree. (3 marks)

<details><summary>Solution</summary>

A stack of 1 or 2 can't be divided (2 would give 1 and 1, which are equal). So the game ends when every stack is 1 or 2.

![The Nim game tree from one stack of 7, MIN to move first; each state shows the stacks, whose turn it is, and its minimax value (1 means MAX wins); the root value is 1, so MAX wins with perfect play.](../../artificial-intelligence/images/qb-nim.svg)

**The end states (1 mark).** Whoever is to move there has lost. If it is MIN's turn, MAX has won, so write 1. If it is MAX's turn, write 0.

**Passing the values up (2 marks).** At MAX's turn take the largest value below, and at MIN's turn the smallest. Read this table from the bottom up:

| State | To move | Can go to (value) | Value |
| --- | --- | --- | --- |
| 7 | MIN | 6-1 (1), 5-2 (1), 4-3 (1) | **1** |
| 6-1 | MAX | 5-1-1 (0), 4-2-1 (1) | 1 |
| 5-2 | MAX | 4-2-1 (1), 3-2-2 (0) | 1 |
| 4-3 | MAX | 4-2-1 (1), 3-3-1 (1) | 1 |
| 5-1-1 | MIN | 4-1-1-1 (0), 3-2-1-1 (1) | 0 |
| 4-2-1 | MIN | 3-2-1-1 (1) | 1 |
| 3-2-2 | MIN | 2-2-2-1 (0) | 0 |
| 3-3-1 | MIN | 3-2-1-1 (1) | 1 |
| 4-1-1-1 | MAX | 3-1-1-1-1 (0) | 0 |
| 3-2-1-1 | MAX | 2-2-1-1-1 (1) | 1 |
| 2-2-2-1 | MAX | end: MAX can't move | 0 |
| 3-1-1-1-1 | MIN | 2-1-1-1-1-1 (0) | 0 |
| 2-2-1-1-1 | MIN | end: MIN can't move | 1 |
| 2-1-1-1-1-1 | MAX | end: MAX can't move | 0 |

**What to check in your drawing:**

- All 14 states are there, each with its stacks, whose turn it is and its value.
- The three end states are 2-2-1-1-1 (1), 2-2-2-1 (0) and 2-1-1-1-1-1 (0).
- The value at the root is 1.

**Revise:** [[artificial-intelligence/04-adversarial-search/03-nim|Nim]].

</details>

### (c) Who wins at Nim
<!-- q: open id="62632767" marks="3" -->

Nim is a two-player game. It starts with a single stack of 7 tokens. At each move a player selects one stack and divides it into two non-empty, non-equal stacks. A player who is unable to move loses the game. MIN plays first. If both MIN and MAX play a perfect game, who will win? Explain your answer. (3 marks)

<details><summary>Solution</summary>

**MAX wins (1 mark).** With 1 for a MAX win and 0 for a MIN win, minimax gives the starting state the value 1.

**Why (2 marks).** MIN has three first moves, and MAX has a winning reply to each:

- If MIN plays 6-1, 5-2 or 4-3, MAX can always reply with **4-2-1**.
- From 4-2-1, MIN's only move is 3-2-1-1, and MAX's only move after that is 2-2-1-1-1. No stack there can be divided and it is MIN's turn, so MIN loses.

MIN can win only if MAX makes a mistake, such as replying to 6-1 with 5-1-1.

**Revise:** [[artificial-intelligence/04-adversarial-search/03-nim|Nim]].

</details>

### (d) Alpha-beta pruning on a tree
<!-- q: sketch id="97931696" marks="9" -->

Given the following search tree, apply the alpha-beta pruning algorithm to it and show the search tree that would be built by this algorithm. Make sure that you show where the alpha and beta cuts are applied and which parts of the search tree are pruned as a result. Squares are MAX's turns, circles are MIN's turns, and the numbers are the values of the leaves. (9 marks)

![The search tree. A is the root, a square, with circles B and C under it. B has squares D and E, and C has squares F and G. The leaves are H 6 and I 5 under D, J 8 and K 10 under E, L 2 and M 1 under F, and N 15 and O 18 under G](../../artificial-intelligence/images/ssg518-m2-tree.svg)

<details><summary>Solution</summary>

Go from left to right. Alpha ($\alpha$) is the best MAX is sure of so far, and beta ($\beta$) is the best MIN is sure of. Stop at a node as soon as $\alpha \ge \beta$.

1. **D, a MAX node (1 mark).** It sees H = 6, then I = 5. The larger is 6, so D = 6. B now has $\beta = 6$.
2. **E, a MAX node (2 marks).** It gets $\beta = 6$ from B. It sees J = 8, so $\alpha = 8$. Now $8 \ge 6$, so stop: this is a **beta cut**, and **K is pruned**. MIN at B would never let play go to E, because D gives MIN a lower score.
3. **B, a MIN node (1 mark).** It takes the smaller of 6 and 8, so B = 6. A now has $\alpha = 6$.
4. **F, a MAX node (1 mark).** It gets $\alpha = 6$ from A. It sees L = 2, then M = 1, so F = 2.
5. **C, a MIN node (2 marks).** F gives it $\beta = 2$. Now $6 \ge 2$, so stop: this is an **alpha cut**, and **G is pruned with N and O**. MAX at A already has 6, and C can give at most 2.
6. **A, the root (1 mark).** It takes the larger of 6 and 2, so **A = 6**, and MAX moves to B.
7. **What was pruned (1 mark).** K, G, N and O. Only 5 of the 8 leaves were looked at: H, I, J, L and M.

![The tree solved. D is 6, E is 8, B is 6, F is 2, C is 2 and the root A is 6. A dashed line marks the beta cut between E and K, and another marks the alpha cut between C and G; K, G, N and O are grey](../../artificial-intelligence/images/ssg518-m2-alpha-beta.svg)

**What to check in your drawing:**

- The values 6, 8, 6, 2, 2 and 6 at D, E, B, F, C and A.
- A beta cut on the line from E to K, and an alpha cut on the line from C to G.
- K, G, N and O crossed out, with no values worked out for them.

**Revise:** [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

## About this paper

The questions and the marks for each part are the ones on the 2019/2020 first-semester SSG 503 paper, with typing errors fixed. Two things on the paper needed help. The probabilities in Question 2(ii) add up to 2 instead of 1, so the answer halves them. The same question doesn't say which entropy it wants, so the answer finds them all. Question 5(d) doesn't say which shape is which player, so the mock says squares are MAX, as usual. The river picture in Question 4(iii) only shows the people on one bank with the boat, so it is left out. The marks for each step inside an answer are a guide for marking yourself, not the examiner's scheme. Every number is checked by `scripts/diagrams/ssg518_mocks.py`, which also draws the pictures. More questions are in the [[artificial-intelligence/question-bank|AI question bank]].
