---
id: 7ec7f333-8c74-4c65-bf09-b84e0e1e5333
kind: exam
minutes: 180
choose: 4
---

# SSG 518 Mock Exam 3: The 2016/2017 SSG 503 Paper

This is the real 2016/2017 first-semester SSG 503 (Artificial Intelligence) exam, set out as a timed paper. SSG 503 covered the same topics as SSG 518 does now. Take it after Mock 2. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Question 1 carries 34 marks and the others 22 each, so the paper is out of 100 marks. Time allowed: **3 hours**: about 60 minutes for Question 1 and 40 minutes for each of the others. The app counts your best four questions, so make sure Question 1 is one of them. The paper prints only the total for each question, so the marks for each part are ours. Worked answers open after you submit; mark your answers against them honestly, step by step.

## Question 1

### (a) Intelligence
<!-- q: open id="a3e80364" marks="5" -->

What is intelligence? (5 marks)

<details><summary>Solution</summary>

**Intelligence is the ability to acquire knowledge and use it to solve problems and act well in new situations (2 marks).**

**It is hard to define exactly (1 mark).** Nobody has one definition that everyone accepts. But you can recognise intelligence when you see it, so we judge it by behaviour: what a person or a machine does with what it knows.

**What it includes (2 marks).** Any four of these: learning from experience, reasoning, understanding language, planning, making decisions, and adapting when things change.

**Example:** the road to a wedding is flooded, so you work out another way that nobody ever showed you.

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (b) Data, information and knowledge
<!-- q: open id="bd8f6137" marks="10" -->

Data, information and knowledge are three related but distinct terms. Explain the relationship between these terms and relate them to the three mental processes involved in knowing. (10 marks)

<details><summary>Solution</summary>

**The three terms (3 marks).**

- **Data** is raw facts and figures: "39".
- **Information** is data that has been processed so that it means something: "The patient's temperature is 39 °C, which is a high fever."
- **Knowledge** is information together with rules for using it: "A high fever with these signs means test for malaria."

**How they are related (2 marks).** Each is made from the one before. Process data and you get information. Add rules for using it and you get knowledge. This chain is called the **data–knowledge continuum**. Knowledge also changes as we learn more.

![The data to knowledge continuum: data, raw facts and figures, becomes information when processed and organised, and information becomes knowledge when it comes with rules for applying it.](../../artificial-intelligence/images/gp-data-knowledge.svg)

**The three mental processes (3 marks).**

- **Recall** is knowing by remembering.
- **Calculation** is knowing by working it out with a fixed method.
- **Reasoning** is knowing by drawing a new conclusion from what you already know.

**How the two lists match (2 marks).**

| Mental process | What it works with | Needs intelligence? |
| --- | --- | --- |
| Recall | brings back stored **data** | no, a database does it |
| Calculation | turns data into **information** | no, a calculator does it |
| Reasoning | turns information into **knowledge** you can use in new cases | yes |

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (c) Concepts and cognitive efficiency
<!-- q: open id="f7e8cdbb" marks="7" -->

What is a concept? Explain how it is used in achieving cognitive efficiency. (7 marks)

<details><summary>Solution</summary>

**A concept is an idea that stands for a whole class of similar things, based on the main features they share (2 marks).** "Bird" is a concept: it has feathers, wings and a beak, and it lays eggs **(1 mark)**.

**Cognitive efficiency is knowing a lot from the little you have stored (1 mark).** We don't have enough memory to store every object in the world one by one.

**How concepts give it to us (3 marks):**

1. **You store less.** You keep the features of "bird" once, not once for every bird.
2. **You know more than you have seen.** Meet a new bird, and you already know that it has feathers and lays eggs.
3. **You can reason.** Joining concepts makes statements such as "birds lay eggs", and from those you can draw new conclusions.

**The limit:** almost every concept has exceptions. We say that birds fly, but penguins and ostriches don't.

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (d)(i) Narrow intelligence
<!-- q: open id="44b8c140" marks="3" -->

Write a short note on narrow intelligence. (3 marks)

<details><summary>Solution</summary>

**Narrow intelligence, also called weak AI, is a system that does one kind of task well and nothing outside it (1 mark).** Examples are a chess program, a spam filter and a map app **(1 mark)**. The chess program can't filter your email. Every AI system that exists today is usually counted as narrow. Its opposite is general (strong) AI, which could do any mental task a person can, and doesn't exist yet **(1 mark)**.

**Revise:** [[machine-learning/01-foundations-of-ml/01-what-is-ai|What is AI, actually]].

</details>

### (d)(ii) Artificial intelligence
<!-- q: open id="b9924f20" marks="3" -->

Write a short note on artificial intelligence. (3 marks)

<details><summary>Solution</summary>

**Artificial intelligence (AI) is the field of building computer systems that do things we would call intelligent if a person did them (1 mark).** Examples are planning a route, understanding speech and recognising a face **(1 mark)**. It has two goals: to make computers more useful, and to understand how human intelligence works **(1 mark)**.

**Revise:** [[artificial-intelligence/01-foundations/01-what-ai-is|What AI Is]].

</details>

### (d)(iii) Intelligent behaviour
<!-- q: open id="3b80c29f" marks="3" -->

Write a short note on intelligent behaviour. (3 marks)

<details><summary>Solution</summary>

**Intelligent behaviour is sensing what is around you, making sense of it, and using what you know to choose a good action (1 mark).** Intelligence can't be seen directly, so we judge it by this behaviour **(1 mark)**. Example: a driver sees brake lights ahead, understands that traffic is stopping, and takes another road **(1 mark)**.

![How a person turns the environment into action: sensing, then perception, then knowing by recall, calculation or reasoning, then a decision and an action.](../../artificial-intelligence/images/gp-knowing-loop.svg)

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (d)(iv) The Turing test
<!-- q: open id="52702b0f" marks="3" -->

Write a short note on the Turing test for machine intelligence. (3 marks)

<details><summary>Solution</summary>

**The Turing test, proposed by Alan Turing in 1950, says a machine is intelligent if a person chatting with it can't tell it from a human (1 mark).** The person types questions and reads the replies, without seeing who is answering. If they can't reliably tell that it is a computer, it passes **(1 mark)**. It judges only behaviour, not what goes on inside. To pass, a machine needs language, stored knowledge, reasoning and learning **(1 mark)**.

**Revise:** [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]].

</details>

## Question 2

### (a) Heuristic search as a quintuple
<!-- q: open id="8410b3cf" marks="6" -->

Heuristic search is a quintuple. Explain the implications of this statement for the use of a search tree as a means of knowledge representation. (6 marks)

<details><summary>Solution</summary>

**A quintuple is a set of five things. A heuristic search is fully described by five parts (3 marks):**

1. the **states**: every situation the problem can be in;
2. the **initial state**: where you start;
3. the **operators**: the moves that take you from one state to another;
4. the **goal test**: how you know you have finished;
5. the **heuristic function** $h$: an estimate of how far a state is from the goal.

**What this means for the search tree (3 marks).** Each part has a place in the tree, so the tree holds what we know about the problem:

| Part | In the tree |
| --- | --- |
| States | the nodes |
| Initial state | the root |
| Operators | the lines from a node to its children |
| Goal test | marks some nodes as goals |
| Heuristic | a number on each node that says which one to open next |

So if the states, the moves or the heuristic are badly chosen, the tree is a poor picture of the problem, and the search will be slow or wrong. The first four parts alone give a blind search. The fifth adds knowledge, so that only a small part of the tree has to be built.

**Revise:** [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics and Heuristic Search]], [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]].

</details>

### (b) Three brute-force searches
<!-- q: open id="261fbe04" marks="8" -->

Describe three brute-force tree searching algorithms and explain the differences between each of them. (8 marks)

<details><summary>Solution</summary>

A brute-force (blind) search has no estimate of where the goal is. It tries states in a fixed order.

1. **Breadth-first search (2 marks).** Visit every node on one level, then go down to the next. The waiting nodes stand in a queue: first in, first out.
2. **Depth-first search (2 marks).** Follow one branch to the bottom, then back up and try the next. The waiting nodes are in a stack: last in, first out.
3. **Uniform-cost search (2 marks).** Always visit the node that is cheapest to reach from the start. The waiting nodes are in a priority queue, cheapest first.

![One tree searched three ways for the goal F. Breadth-first visits A, B, C, D, E, F. Depth-first visits A, B, D, E, C, F. Uniform-cost visits A, B, C, F, because the path to F costs 5 while D costs 6 and E costs 7](../../artificial-intelligence/images/ssg518-m2-blind-methods.svg)

**The differences (2 marks).** Here $b$ is the number of children of each node, $d$ is the depth of the nearest goal and $m$ is the greatest depth:

| | Breadth-first | Depth-first | Uniform-cost |
| --- | --- | --- | --- |
| Always finds a goal? | yes | no, a branch may never end | yes, if every step costs something |
| Finds the best path? | only if all steps cost the same | no | yes |
| Memory | large, about $b^d$ | small, about $bm$ | large |

**Revise:** [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]].

</details>

### (c)(i) The minimax algorithm
<!-- q: open id="a3c68246" marks="2" -->

Write a short note on the minimax algorithm. (2 marks)

<details><summary>Solution</summary>

**Minimax chooses a move in a two-player game by assuming that the other player also plays their best (1 mark).** Score the end positions, then pass the scores up the tree: MAX takes the largest and MIN takes the smallest **(1 mark)**.

![A small game tree. MIN takes 3 from 3 and 5, and 2 from 2 and 9, so MAX takes 3. The leaf 9 is marked as cut, because alpha-beta pruning would skip it](../../artificial-intelligence/images/ssg518-m3-minimax.svg)

In the picture, MIN gives 3 on the left and 2 on the right, so MAX plays left and gets 3.

**Revise:** [[artificial-intelligence/04-adversarial-search/02-minimax-1|Minimax 1]].

</details>

### (c)(ii) Alpha-beta pruning
<!-- q: open id="a5ee5481" marks="2" -->

Write a short note on alpha-beta pruning. (2 marks)

<details><summary>Solution</summary>

**Alpha-beta pruning is minimax that skips branches which can't change the answer (1 mark).** Alpha is the best score MAX is sure of, and beta is the best MIN is sure of. When $\alpha \ge \beta$, skip the rest of that branch. The answer stays the same, with less work **(1 mark)**.

![A small game tree. MIN takes 3 from 3 and 5, so MAX is sure of 3. On the right MIN sees 2 first, so the leaf 9 is cut](../../artificial-intelligence/images/ssg518-m3-minimax.svg)

In the picture, the left side makes MAX sure of 3. On the right, MIN sees 2 and will give at most 2, so the leaf 9 is never looked at.

**Revise:** [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

### (c)(iii) Hill climbing
<!-- q: open id="f8207adf" marks="2" -->

Write a short note on hill climbing. (2 marks)

<details><summary>Solution</summary>

**Hill climbing moves from the current state to its best neighbour, again and again, until no neighbour is better (1 mark).** It uses very little memory. But it can stop on a small peak (a local maximum), on flat ground (a plateau) or on a ridge, below the best answer **(1 mark)**.

![A landscape of values over states 0 to 12. A climber who starts on the left stops at the local maximum of 6 at state 2, though the highest point is 11 at state 9, with a flat plateau of 4 between them](../../artificial-intelligence/images/hs-landscape.svg)

**Revise:** [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

### (c)(iv) Best-first search
<!-- q: open id="379b2921" marks="2" -->

Write a short note on best-first search. (2 marks)

<details><summary>Solution</summary>

**Best-first search always opens the waiting node that looks most promising, using an evaluation function $f$ (1 mark).** Greedy best-first search uses $f = h$, the estimated distance left. A\* uses $f = g + h$, which adds the cost already paid, so it finds the cheapest path when $h$ is never too big **(1 mark)**.

**Revise:** [[artificial-intelligence/03-heuristic-search/03-greedy-best-first-search|Greedy Best-First Search]], [[artificial-intelligence/03-heuristic-search/04-a-star-search-1|A* Search 1]].

</details>

## Question 3

### (a) The complexity of Mancala
<!-- q: open id="6bbfb743" marks="8" -->

Derive the worst-case time and space complexity of the African game Mancala (Ayo, Awari, Okweese). (8 marks)

<details><summary>Solution</summary>

**Step 1: the choices at each turn (2 marks).** Each player has 6 holes, and a move is choosing one of them to sow from. So there are at most 6 moves. The branching factor is $b = 6$ in the worst case.

**Step 2: count the positions (2 marks).** Look $m$ moves ahead. There is 1 position now, at most 6 after one move, $6 \times 6 = 6^2$ after two, and $6^m$ after $m$ moves. Let $N$ be all of them together.

$$\begin{aligned}
N &= 1 + 6 + 6^2 + \dots + 6^m &&\text{multiply both sides by 6} \\
6N &= 6 + 6^2 + 6^3 + \dots + 6^{m+1} &&\text{subtract the first line from this one} \\
5N &= 6^{m+1} - 1 &&\text{divide both sides by 5} \\
N &= \frac{6^{m+1} - 1}{5}
\end{aligned}$$

Check with $m = 2$: $(216 - 1) \div 5 = 43$, and $1 + 6 + 36 = 43$.

**Step 3: the time (2 marks).** For a big $m$, $N$ is about $1.2 \times 6^m$. The 1.2 never changes, so we drop it:

$$\text{worst-case time} = O(6^m)$$

**Step 4: the space (2 marks).** Minimax goes depth first. At each of the $m$ levels it keeps at most the 6 moves of one position:

$$\text{worst-case space} = O(6m)$$

**What it means.** Take a computer that checks a million positions a second:

| Moves ahead, $m$ | Last positions, $6^m$ | Time |
| --- | --- | --- |
| 10 | 60,466,176 | about 1 minute |
| 20 | 3,656,158,440,062,976 | about 116 years |

Counting every level, 10 moves ahead is 72,559,411 positions.

![Mancala worst-case leaf positions counted as 6 to the power m for m moves ahead: 6, 36, 1,296, 60,466,176 at 10 moves ahead and 3,656,158,440,062,976 at 20 moves ahead, beside a pruned tree with branching factor 4 giving 1,048,576 leaf positions at 10 moves ahead.](../../artificial-intelligence/images/gp-mancala-tree.svg)

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### (b) Why the worst case matters
<!-- q: open id="1ab90529" marks="4" -->

A program plays the African game Mancala (Ayo, Awari, Okweese) by looking ahead through the possible moves. Explain why it may be necessary to consider the worst case. (4 marks)

<details><summary>Solution</summary>

1. **It is a promise (1 mark).** The program will never take longer than the worst case, whatever the position.
2. **There is a time limit (1 mark).** A game program must answer in a fixed time on every turn. If we plan for the average, it runs out of time in the hard positions.
3. **Hard positions matter most (1 mark).** The positions with all 6 moves open are often the ones that decide the game.
4. **The average is hard to know (1 mark).** You would have to know how often each position comes up. The worst case needs only the greatest number of moves, 6.

It also tells you how many moves ahead you can afford to look.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### (c) A search tree for `RED + ROE = DEER`
<!-- q: sketch id="a009894d" marks="10" -->

Without necessarily solving the problem, draw a search tree for the solution to the following cryptarithmetic problem, explaining in detail the basis for the branching at each level: (10 marks)

```
    R E D
  + R O E
  -------
  D E E R
```

<details><summary>Solution</summary>

**The basis for the branching (2 marks).** Work one column at a time, from the right. In each column, the thing we don't know is whether it gives a carry. A carry can only be 0 or 1, so each level splits in two: **no carry** and **carry**. A branch dies when its column can't be true. Call the carries out of the columns $c_1$, $c_2$ and $c_3$.

![The search tree for `RED` plus `ROE` equals `DEER`, branching on the carry out of each column: D is 1; the units column with a carry fails because R would be 0; with no carry R is E plus 1; the tens column with a carry fails because O would be 10; with no carry O is 0; the hundreds column then gives E equals 8 and R equals 9.](../../artificial-intelligence/images/gp-red-roe-tree.svg)

**The root (2 marks).** Write the whole puzzle here. `DEER` is one digit longer than the numbers added, so its first letter is the last carry: **D = 1**, and $c_3 = 1$.

**Level 1, the units (2 marks).** The column says $D + E = R + 10c_1$, so $1 + E = R + 10c_1$.

- **Carry, $c_1 = 1$:** only E = 9 can give a carry, and then R = 0. But `RED` can't start with 0. This branch is dead.
- **No carry, $c_1 = 0$:** R = E + 1. Go on.

**Level 2, the tens (2 marks).** With $c_1 = 0$, the column says $E + O = E + 10c_2$, so $O = 10c_2$.

- **Carry, $c_2 = 1$:** O = 10, which is not a digit. This branch is dead.
- **No carry, $c_2 = 0$:** O = 0. Go on.

**Level 3, the hundreds (2 marks).** With $c_2 = 0$ and $c_3 = 1$, the column says $R + R = E + 10$. Put in $R = E + 1$ from level 1:

$$\begin{aligned}
R + R &= E + 10 &&\text{put } E + 1 \text{ in place of } R \\
E + 1 + E + 1 &= E + 10 &&\text{add the like terms on the left} \\
2E + 2 &= E + 10 &&\text{subtract } E \text{ from both sides} \\
E + 2 &= 10 &&\text{subtract 2 from both sides} \\
E &= 8
\end{aligned}$$

So R = 9. The question doesn't ask for the answer, but it is a good check: 981 + 908 = 1889.

**What to check in your drawing:**

- The puzzle and D = 1 are in the root.
- Each level is labelled with its column, and each branch says "carry" or "no carry".
- Each box has the column's equation and what it gives.
- The two dead branches are crossed out, each with its reason.

**Revise:** [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]].

</details>

## Question 4

### (a) Algorithms and what they use
<!-- q: open id="190d9406" marks="6" -->

Define an algorithm and describe the two main resources consumed by algorithms. (6 marks)

<details><summary>Solution</summary>

**An algorithm is a list of clear steps that solves a problem and always comes to an end (2 marks).** Each step must be exact, so that a computer can follow it. A recipe is an everyday example.

**Time (2 marks)** is how much work the algorithm does. We count its basic steps, not seconds, because a faster computer changes the seconds but not the number of steps.

**Space (2 marks)** is how much memory it needs while it runs, on top of the input itself.

You can often save one by spending more of the other. Breadth-first search, for example, uses a lot of memory, while depth-first search uses little.

**Revise:** [[dsa/03-algorithms/01-complexity-analysis/01-growth-and-asymptotic-notation|Growth and Asymptotic Notation]], [[artificial-intelligence/02-uninformed-search/02-measuring-a-search-method|Measuring a Search Method]].

</details>

### (b) Algorithmic complexity
<!-- q: open id="493c6fce" marks="5" -->

Explain the notion of algorithmic complexity. (5 marks)

<details><summary>Solution</summary>

**Algorithmic complexity says how fast the time or space an algorithm needs grows as its input gets bigger (2 marks).** The size of the input is called $n$.

**We write it with big O (1 mark).** $O(n^2)$ means that the work grows no faster than $n^2$, apart from a constant number in front, once $n$ is large.

**Examples (2 marks).** Reading every name in a list is $O(n)$: twice the names, twice the work. Comparing every pair of names is $O(n^2)$: twice the names, four times the work. Trying every on-or-off setting of $n$ switches is $O(2^n)$: one more switch doubles the work.

| $n$ | $n^2$ | $2^n$ |
| --- | --- | --- |
| 10 | 100 | 1,024 |
| 20 | 400 | 1,048,576 |
| 30 | 900 | 1,073,741,824 |

**Revise:** [[dsa/03-algorithms/01-complexity-analysis/01-growth-and-asymptotic-notation|Growth and Asymptotic Notation]].

</details>

### (c) Combinatorial explosion
<!-- q: open id="205b8844" marks="7" -->

Describe combinatorial explosion and relate it to the challenge of achieving artificial intelligence. (7 marks)

<details><summary>Solution</summary>

**Combinatorial explosion is the very fast growth in the number of possibilities as a problem gets a little bigger (2 marks).** Each new choice multiplies the number of possibilities instead of adding to it. With $n$ things that can each be in $z$ states, there are $z^n$ combinations.

**Example (1 mark).** A driver has parcels for 10 houses. There are $10! = 3{,}628{,}800$ orders to visit them. With 20 houses there are about $2.4 \times 10^{18}$ orders. At a million orders a second, checking them all would take about 77,000 years.

![Combinations with 3 states per variable growing as 3 to the power n for n from 1 to 10, reaching 59,049 combinations at n equals 10, plotted against quadratic growth reaching only 100 at n equals 10 on a logarithmic scale.](../../artificial-intelligence/images/gp-explosion-z3.svg)

**Why it makes AI hard (2 marks).** Problems that need intelligence, such as playing chess or planning a timetable, usually have no formula. The computer must search through possibilities, and there are too many to try them all.

**What AI does about it (2 marks).** It avoids most of the search. Heuristics try the promising choices first, alpha-beta pruning skips useless branches, and rules cut out impossible values early. People do the same: a chess player thinks about a few good moves, not every move.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### (d) The tyranny of combinatorial explosion
<!-- q: open id="1caab044" marks="4" -->

What is the tyranny of combinatorial explosion? (4 marks)

<details><summary>Solution</summary>

**It is the fact that faster computers can't beat combinatorial explosion (2 marks).** The number of possibilities grows so fast that any extra speed is soon used up.

**Example (1 mark).** Say each move in a game has 10 choices. Looking one move further ahead takes 10 times the work. So a computer that is 10 times faster can look only **one** more move ahead in the same time.

**What follows (1 mark).** We can't wait for better machines. We need better methods that avoid most of the search, such as heuristics and pruning.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

## Question 5

### (a) Problems for the perceptron
<!-- q: open id="9fb8e1fa" marks="6" -->

Describe the three main characteristics of a problem that can be solved using the perceptron algorithm. (6 marks)

<details><summary>Solution</summary>

A **perceptron** is a single artificial neuron. It multiplies each input by a weight, adds them up with a bias, and says "class 1" if the total is above 0 and "class 2" if not. It learns by changing its weights each time it gets an example wrong. So the problem must have these three characteristics:

1. **Its objects can be described by numbers (2 marks).** Each object becomes a list of features, such as the sweetness and firmness of a mango, because the perceptron multiplies them by weights.
2. **It sorts objects into two classes, with labelled examples to learn from (2 marks).** The output has only two values, such as ripe or unripe. The perceptron learns by comparing its answer with the correct one.
3. **The two classes are linearly separable (2 marks).** One straight line (or a flat surface, with more than two features) must be able to put all of one class on one side. If so, the algorithm always finds such a line. If not, its weights never settle.

**Revise:** [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]].

</details>

### (b) Linear separability
<!-- q: open id="4cffe3de" marks="8" -->

Explain linear separability and describe how pattern recognition can be applied to data that may not be linearly separable. (8 marks)

<details><summary>Solution</summary>

**Two classes are linearly separable if one straight line can put all of one class on one side and all of the other class on the other side (2 marks).** With three features it is a flat plane, and with more it is called a hyperplane.

![Left: two classes, dots and crosses, with one straight line between them. Right: the four XOR points, with dots at (0, 0) and (1, 1) and crosses at (0, 1) and (1, 0), where no single line can separate them](../../artificial-intelligence/images/ssg518-m3-separable.svg)

**A case that is not (1 mark).** XOR ("exclusive or") is 1 when exactly one of its two inputs is 1. Its two classes sit at opposite corners of a square, so no single line can split them.

**What to do when no line works (3 marks: 1 for each way).**

1. **Add a new feature** worked out from the old ones, so that a flat boundary works in the bigger space. Kernel machines, such as the support vector machine, do this.
2. **Join several neurons in layers.** Each one draws a line, and the next layer combines the lines into a bent boundary. This is a multi-layer perceptron.
3. **Use a method that needs no straight line,** such as k-nearest neighbours or a decision tree.

If only a few points are on the wrong side because of noise, you can also keep the straight line and accept a few errors.

**The first way, on XOR (2 marks).** Add a third feature, $x_3 = x_1 x_2$, then work out $x_1 + x_2 - 2x_3$:

| $x_1$ | $x_2$ | Class | $x_3 = x_1x_2$ | $x_1 + x_2 - 2x_3$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 0 | 1 | 0 |

The last column is 1 for class 1 and 0 for class 0. So the flat plane $x_1 + x_2 - 2x_3 = 0.5$ separates them.

**Revise:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]], [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]].

</details>

### (c) The slope and intercept of the line
<!-- q: open id="9fc576d5" marks="8" -->

Derive the slope and intercept of a straight line that can be used to categorise objects from two classes that are linearly separable. (8 marks)

<details><summary>Solution</summary>

**Step 1: the score (2 marks).** Give each object two features, $x_1$ and $x_2$. The perceptron gives them the weights $w_1$ and $w_2$, and adds a bias $w_0$:

$$\text{score} = w_0 + w_1x_1 + w_2x_2$$

If the score is above 0, the object is in class 1. If it is below 0, the object is in class 2. So the line between the classes is where the score is exactly 0.

**Step 2: make $x_2$ the subject (3 marks).**

$$\begin{aligned}
w_0 + w_1x_1 + w_2x_2 &= 0 &&\text{subtract } w_0 \text{ from both sides} \\
w_1x_1 + w_2x_2 &= -w_0 &&\text{subtract } w_1x_1 \text{ from both sides} \\
w_2x_2 &= -w_1x_1 - w_0 &&\text{divide both sides by } w_2 \\
x_2 &= -\frac{w_1}{w_2}x_1 - \frac{w_0}{w_2}
\end{aligned}$$

**Step 3: read off the slope and intercept (2 marks).** Compare it with a straight line, $y = mx + c$, where $x_2$ is $y$ and $x_1$ is $x$:

$$\text{slope} = -\frac{w_1}{w_2} \qquad \text{intercept} = -\frac{w_0}{w_2}$$

This needs $w_2$ to be different from 0. If $w_2 = 0$, the line is vertical, at $x_1 = -\frac{w_0}{w_1}$.

**Step 4: an example (1 mark).** Take $w_0 = -12$, $w_1 = 2$ and $w_2 = 3$.

$$\begin{aligned}
\text{slope} &= -\frac{w_1}{w_2} &&\text{put the values in} \\
\text{slope} &= -\frac{2}{3}
\end{aligned}$$

$$\begin{aligned}
\text{intercept} &= -\frac{w_0}{w_2} &&\text{put the values in} \\
\text{intercept} &= -\frac{-12}{3} &&\text{divide} \\
\text{intercept} &= 4
\end{aligned}$$

Now sort the object (5, 4):

$$\begin{aligned}
\text{score} &= w_0 + w_1x_1 + w_2x_2 &&\text{put the values in} \\
\text{score} &= -12 + 2(5) + 3(4) &&\text{multiply} \\
\text{score} &= -12 + 10 + 12 &&\text{add} \\
\text{score} &= 10
\end{aligned}$$

The score is above 0, so (5, 4) is in class 1. The object (1, 1) scores $-12 + 2 + 3 = -7$, so it is in class 2.

![The line with intercept 4 on the x2 axis, falling 2 for every 3 across. The point (5, 4) is above it with a score of 10, in class 1, and (1, 1) is below it with a score of minus 7, in class 2](../../artificial-intelligence/images/ssg518-m3-line.svg)

**Revise:** [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]].

</details>

## Question 6

### (a) Entropy
<!-- q: open id="ec1226ef" marks="4" -->

What is entropy as applied to information theory? (4 marks)

<details><summary>Solution</summary>

**Entropy is the average amount of uncertainty in a random variable, measured in bits (2 marks).** It is also the average information you gain when you learn the result. The harder the result is to guess, the higher the entropy.

**The formula (1 mark):**

$$H(X) = -\sum p(x) \log_2 p(x)$$

Here $p(x)$ is the probability of each result, and the sum goes over every result.

**The two ends (1 mark).** It is 0 when one result is certain. It is highest when all the results are equally likely: 1 bit for a fair coin, and $\log_2 6 \approx 2.585$ bits for a fair die.

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) A loaded coin and a fair coin
<!-- q: open id="e071221c" marks="8" -->

Explain, using sample numerical values, why the entropy of a loaded coin is lower than that of a fair coin. (8 marks)

<details><summary>Solution</summary>

Let $p$ be the probability of heads, so $1 - p$ is the probability of tails.

**The fair coin (2 marks).** Here $p = 0.5$.

$$\begin{aligned}
H &= -[p \log_2 p + (1 - p) \log_2 (1 - p)] &&\text{put the values in} \\
H &= -[0.5 \log_2 0.5 + 0.5 \log_2 0.5] &&\text{find the logs} \\
H &= -[0.5(-1) + 0.5(-1)] &&\text{multiply} \\
H &= -[-0.5 - 0.5] &&\text{add inside the bracket} \\
H &= -[-1] &&\text{multiply by } -1 \\
H &= 1 \text{ bit}
\end{aligned}$$

**A loaded coin (3 marks).** Say it lands on heads 9 times in 10, so $p = 0.9$.

$$\begin{aligned}
H &= -[p \log_2 p + (1 - p) \log_2 (1 - p)] &&\text{put the values in} \\
H &= -[0.9 \log_2 0.9 + 0.1 \log_2 0.1] &&\text{find the logs} \\
H &= -[0.9(-0.1520) + 0.1(-3.3219)] &&\text{multiply} \\
H &= -[-0.1368 - 0.3322] &&\text{add inside the bracket} \\
H &= -[-0.4690] &&\text{multiply by } -1 \\
H &= 0.469 \text{ bits}
\end{aligned}$$

**More values (1 mark).** The more loaded the coin, the lower the entropy:

| P(heads) | 0.5 | 0.7 | 0.9 | 1 |
| --- | --- | --- | --- | --- |
| Entropy (bits) | 1 | 0.881 | 0.469 | 0 |

![Entropy of a coin against the probability of heads: an arch that peaks at 1 bit for a fair coin and falls to 0.881 at 0.7, 0.469 at 0.9 and 0 for a coin that always shows heads](../../artificial-intelligence/images/ssg518-m3-coin.svg)

**Why (2 marks).** Entropy measures how unsure you are. With a fair coin, you can only guess, so each toss tells you as much as a coin can. With the loaded coin, you can say "heads" and be right 9 times in 10, so the result rarely surprises you and tells you less.

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (c) What a self-organising system is
<!-- q: open id="2fa65f8e" marks="4" -->

What is a self-organising system? (4 marks)

<details><summary>Solution</summary>

**A self-organising system is one in which order appears by itself, from the parts acting on each other, with no control from outside (2 marks).** It starts disordered. Each part follows simple rules about its neighbours, and a pattern forms over the whole system.

**Its marks (2 marks):** no leader or central control, only local rules, and it usually recovers when a few parts are lost or disturbed. A flock of birds has all three.

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

### (d) Three self-organising systems
<!-- q: open id="fa729c32" marks="6" -->

Give three examples of self-organising systems and explain why each can be said to be a self-organising system. (6 marks)

<details><summary>Solution</summary>

One mark for each example and one for the reason:

1. **A flock of birds (2 marks).** Each bird stays close to its neighbours, flies the same way and avoids hitting them. No bird leads, but the whole flock turns as one.
2. **An ant colony (2 marks).** Each ant leaves a smell and follows the smell left by others. Short paths are walked more often, so their smell gets stronger. The colony ends up on a short path to food, though no ant knows the whole map.
3. **A self-organising map (2 marks).** This is a neural network that learns without labels. Its units compete for each input, and the winner and its neighbours move a little towards it. Similar inputs end up side by side, though nobody told it where to put them.

**Revise:** [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]], [[machine-learning/11-other-architectures/05-self-organising-systems-2|Self-Organising Systems 2]].

</details>

## About this paper

The questions are copied from the 2016/2017 first-semester SSG 503 paper, with typing errors fixed. The paper prints 34 marks for Question 1 and 22 for each of the others, with nothing for the parts, so the marks for each part and each step are ours. Its last line, the three self-organising systems, has no letter, so it is (d) here. The "three mental processes involved in knowing" are not named on the paper; the answer takes them to be recall, calculation and reasoning. Every number is checked by `scripts/diagrams/ssg518_mocks.py`, which also draws the new pictures. More questions are in the [[artificial-intelligence/question-bank|AI question bank]].
