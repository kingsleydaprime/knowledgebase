---
id: 5f481027-0434-46da-a019-112e89686f21
kind: reference
---

# AI Question Bank

Extra practice questions for the Artificial Intelligence subject, grouped by section, each with a worked solution. Use it alongside the quizzes at the end of each lesson, the 1-hour checkpoint exams, and the mock exams at the end of the subject. Each question points to the lesson that teaches the method, and the solution is hidden under **Solution** so you attempt it first.

**How to use this:** when you finish a section, try its questions closed-book, on paper, with a calculator. Open the solution only after you have an answer, then compare step by step. For timed practice on the real SSG 518 paper, sit [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-1|SSG 518 Mock Exam 1]]. Four older SSG 503 papers can be sat whole too: 2019/20 is [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-2|Mock Exam 2]], 2016/17 is [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-3|Mock Exam 3]], 2015/16 is [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-4|Mock Exam 4]] and 2014/15 is [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-5|Mock Exam 5]]. They have a few questions that aren't here, such as the models used in pattern recognition and the perceptron.

**Where the questions come from:** the older SSG 503 (Artificial Intelligence) papers, 2012/13, 2014/15, 2015/16, 2016/17, 2017/18 and 2019/20, marked "SSG 503" with their year. SSG 503 was the course before SSG 518, covering the same topics. Questions it asked that aren't on the SSG 518 outline (speech recognition, speech feature vectors, morphemes and parsing) are left out. The **2026 SSG 518 class test** has its own section. Questions marked **(from the lessons)** were written from the lessons, with fresh numbers, so every written section has practice beyond the past papers. Sections 06 to 08 (logic, planning, uncertainty) were added once their lessons were written, also with fresh numbers and marked (from the lessons).

**One of the papers' tables is broken**, and the solution shows what to do: the 2019/20 entropy table adds up to 2. In an exam, say so in one line, state the fix you're using, and carry on.

## 01. Foundations

What AI is, ways of knowing, problem solving and combinatorial explosion.

### Intelligence and artificial intelligence

**Define intelligence and propose a definition for AI. Explain how the difficulty of defining intelligence is solved to allow a working definition. (2012/13, 2014/15, 2016/17, 2017/18, 2015/16)**

<details><summary>Solution</summary>

Intelligence can't be defined exactly, but it can be recognised: we define it by intelligent behaviour, the ability to acquire knowledge and use it to act sensibly in new situations. So a working definition of AI defines it by what a system *does*, not by what thinking *is*: AI is the design of computer systems that perform tasks which would need intelligence if a person did them. That is the "acting" side of the four approaches, and the Turing test is one way of checking it. See [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]], [[artificial-intelligence/01-foundations/01-what-ai-is|What Artificial Intelligence Is]] and [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]].

</details>

### The three ways of knowing

**Humans can answer "How do you know?" in three primary ways. Enumerate them and say which demand intelligence; relate them to how humans interact with the environment; explain the relationship in the light of the data–knowledge continuum.**

<details><summary>Solution</summary>

From the SSG 503 notes:

1. **By recall (experience):** you remember it. Books and databases recall better than humans, so recall alone doesn't need intelligence.
2. **By calculation:** you work it out by a fixed procedure. Calculation can be routinely mechanised, so it doesn't demand intelligence either, but it can't handle what wasn't anticipated.
3. **By reasoning:** you infer something new from what you know, by manipulating symbols. **This one demands intelligence.**

**Relation to the environment:** humans sense the environment (stimulation of the sense organs), interpret what is sensed (perception), and then use recall, calculation or reasoning to decide and act (cognition).

**The data–knowledge continuum** (taught in [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]]): data is raw facts and figures; information is processed data; knowledge is applied information, information with rules for its use, and it is dynamic. Recall works mostly on stored data, calculation turns data into information, and reasoning turns information into knowledge that can be applied to new situations.

</details>

### Weak and strong AI; narrow intelligence (SSG 503, 2015/16, 2016/17)

<details><summary>Solution</summary>

**Weak (narrow) AI** is built for one task, such as playing chess, filtering spam or planning a route, and has no general understanding beyond it. Every AI system that exists today is narrow. **Strong (general) AI** would have human-level intelligence across any task, and possibly a mind in the full sense. It doesn't exist. See [[machine-learning/01-foundations-of-ml/01-what-is-ai|What is AI, actually]].

</details>

### Combinatorial explosion (SSG 503, 2012/13, 2014/15, 2015/16, 2016/17)

**Describe combinatorial explosion and explain its relevance to algorithms for problems that require intelligence. What is the tyranny of combinatorial explosion?**

<details><summary>Solution</summary>

Combinatorial explosion is the exponential (or faster) growth in the number of possible states as a problem gets bigger. With $z$ possible values for each of $n$ variables there are $z^n$ combinations; a search tree with branching factor $b$ has $b^d$ nodes at depth $d$. With $b = 10$, depth 6 already means 1,111,110 nodes, and chess has about $10^{154}$ positions. **The tyranny** is that no increase in computer speed keeps up: each extra level multiplies the work. That's why intelligent problem solving can't rely on brute force and needs heuristics, pruning and good problem formulation. See [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### Mancala (ayo) complexity and its heuristic (SSG 503, 2012/13, 2014/15, 2016/17)

**Derive the worst-case time complexity for the African game Mancala (ayo, awari). Explain why it may be necessary to consider the worst case. A common heuristic is to avoid a state with contiguous empty holes: explain how this reduces the search space.**

<details><summary>Solution</summary>

In ayo each player has 6 pits, so a move chooses one of at most 6 pits: branching factor $b \le 6$. If the search looks $m$ moves ahead, the game tree has at most $6^m$ leaves: worst-case time $O(6^m)$ (space $O(6m)$ with depth-first minimax). The worst case matters because a game program must answer in fixed time on *every* move; the average case says nothing about the worst position, where it might run out of time. The heuristic prunes the tree: positions with runs of empty holes leave the opponent easy captures, so the program doesn't explore moves that create them. Each skipped move removes a whole subtree, shrinking the effective branching factor below 6. See [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### PEAS and the environment for a mango-sorting robot (from the lessons)

**A packing house in Kano sorts mangoes on a moving belt: a camera looks at each mango, and a robot arm pushes ripe ones into one crate and unripe ones into another. (a) Write a PEAS description of the robot's task. (b) Classify its environment on all six dimensions, giving one reason each.**

<details><summary>Solution</summary>

(a) **Performance measure:** most mangoes sorted correctly, few bruised, keeps up with the belt. **Environment:** the belt, the mangoes, the two crates, the lighting. **Actuators:** the arm and its pusher. **Sensors:** the camera, and a sensor that says a mango has arrived.

(b) 1. **Partially observable:** the camera sees the skin, not the flesh, and ripeness is partly inside. 2. **Stochastic:** a push can roll a mango the wrong way. 3. **Episodic:** each mango's decision doesn't depend on the last one. 4. **Dynamic:** the belt keeps moving while the robot decides. 5. **Continuous:** positions and colours vary smoothly (you could call the two-crate decision discrete; say which part you mean). 6. **Single-agent:** nothing competes with it. Any answer with a sensible reason for each is fine. See [[artificial-intelligence/01-foundations/07-agents-and-environments|Agents and Environments]].

</details>

### Ignorable, recoverable or irrecoverable? (from the lessons)

**Classify each problem as ignorable, recoverable or irrecoverable, and say which kind of control it needs: (a) proving a geometry result, where a lemma you proved turns out to be useless; (b) arranging furniture in a room; (c) placing an order on the stock market.**

<details><summary>Solution</summary>

(a) **Ignorable:** a useless step can simply be ignored, so a simple control that never goes back works. (b) **Recoverable:** a bad move can be undone by moving the chair back, so the solver needs backtracking. (c) **Irrecoverable:** once the order is filled, it can't be taken back, so every step needs careful planning before it's made. See [[artificial-intelligence/01-foundations/09-types-of-problems-and-techniques|Types of Problems and Techniques]].

</details>

## 02. Uninformed search

Formulating problems as search, and the blind search methods.

### Brute-force search algorithms (SSG 503, 2012/13, 2014/15, 2015/16, 2016/17)

**Describe three brute-force (blind) search algorithms and explain the differences between them.**

<details><summary>Solution</summary>

Breadth-first search (level by level, FIFO queue, fewest steps, $O(b^d)$ memory), depth-first search (deepest first, stack, $O(bm)$ memory, not complete or optimal) and uniform-cost search (cheapest path first, priority queue, optimal). Iterative deepening or depth-limited search can replace any of them. Compare them on completeness, optimality, time and space. See [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]].

</details>

### Search orders on a tree with arc lengths (SSG 503, 2015/16)

→ [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]]

**Consider the tree below (numbers on arcs are arc lengths). Nodes are expanded in alphabetical order when no other order is specified, the goal is G, and no visited or expanded lists are used. What order would the states be expanded in by each type of search? Stop when you expand G.**

![The 2015/16 SSG 503 tree: A to B costs 1 and A to C 3; B to D 1 and B to E 1; C to G 1 and C to H 2; D to F 1; F to K 2 and F to L 2; H to I 1 and H to J 1; G is the goal.](images/qb-1516-tree.svg)

<details><summary>Solution</summary>

1. **Breadth-first:** A, B, C, D, E, G.
2. **Depth-first:** A, B, D, F, K, L, E, C, G.
3. **Uniform-cost** (by path cost, ties alphabetical): A (0), B (1), D (2), E (2), C (3), F (3), G (4).
4. **Iterative deepening:** limit 0: A. Limit 1: A, B, C. Limit 2: A, B, D, E, C, G.

</details>

### Backtracking depth-first search space (SSG 503, 2015/16)

**A backtracking depth-first search generates only one child at a time, backtracking to the last node with unchecked children when it reaches a dead end. With branching factor $b$, maximum depth $m$ and the first goal at depth $d$, what is its space complexity?**

<details><summary>Solution</summary>

**$O(m)$.** Ordinary depth-first search stores, at each level of the current path, all the siblings it hasn't tried yet: $O(bm)$. Backtracking search generates one child at a time and only remembers which child to try next, so it stores just the current path, at most $m$ nodes deep.

</details>

### Missionaries and cannibals (SSG 503, 2019/20)

→ [[artificial-intelligence/02-uninformed-search/11-river-crossing-puzzles|River-Crossing Puzzles]]

**On one bank of a river are three missionaries and three cannibals. There is one boat available that can hold up to two people. If the cannibals ever outnumber the missionaries on either bank, the missionaries will get eaten. How can the boat be used to safely carry all the missionaries and cannibals across the river? (7 marks)**

<details><summary>Solution</summary>

**Formulation.** A state is (missionaries on the start bank, cannibals on the start bank, boat on the start bank or not), so the start is (3, 3, start) and the goal (0, 0, far). Actions: the boat carries 1 or 2 people (two missionaries, two cannibals, one of each, or one person alone) to the other side. A state is legal only if, on each bank, missionaries are either 0 or at least as many as cannibals.

**Solution: 11 crossings** (the fewest, found by breadth-first search). The numbers are what's left on the start bank.

| Crossing | Boat carries | Start bank (M, C) | Far bank (M, C) |
|---|---|---|---|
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

Check every row: no bank ever has missionaries outnumbered while missionaries are present. Crossing 6 is the clever step: one missionary and one cannibal go back together, so both banks stay balanced.

</details>

### Iterative deepening against breadth-first: how much repeated work? (from the lessons)

**A tree has branching factor $b = 3$ and the shallowest goal is at depth $d = 4$. Count the nodes generated (not counting the root) by breadth-first search and by iterative deepening search, in the worst case. How much extra work does IDS do?**

<details><summary>Solution</summary>

**BFS** generates every level once:

$$3 + 9 + 27 + 81 = 120$$

**IDS** generates level 1 in all four rounds, level 2 in three, level 3 in two and level 4 once:

$$4(3) + 3(9) + 2(27) + 1(81) = 12 + 27 + 54 + 81 = 174$$

$174 / 120 = 1.45$, so IDS does about 45% more work, and in exchange uses only depth-first memory. With a bigger branching factor the extra shrinks: for $b = 10$, $d = 5$ it's $123{,}450$ against $111{,}110$, about 11%. See [[artificial-intelligence/02-uninformed-search/06-iterative-deepening-search|Iterative Deepening Search]], where the picture shows the rounds.

</details>

### Choosing an uninformed method (from the lessons)

**Pick the uninformed search method you'd use for each, and give the reason: (a) a road map where roads have different lengths and you need the shortest route; (b) a puzzle whose tree is very deep, possibly infinite, with a shallow goal and little memory; (c) a problem where every step costs the same and memory is plentiful.**

<details><summary>Solution</summary>

(a) **Uniform-cost search:** it expands the cheapest path first, so it's optimal when step costs differ; BFS would find the fewest roads, not the shortest distance. (b) **Iterative deepening:** complete and optimal for equal step costs, with depth-first memory, and it never dives down an infinite branch. (c) **Breadth-first search:** complete and optimal for equal costs, and its memory cost doesn't matter here. See [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]].

</details>

## 03. Heuristic search

Heuristics, best-first search, A\*, and local search.

### Heuristic search as a quintuple (SSG 503, 2016/17, 2017/18)

**"Heuristic search is a quintuple." Explain the implications for the use of a search tree as a means of knowledge representation.**

<details><summary>Solution</summary>

A heuristic search problem is described by five parts: the set of **states**, the **initial state**, the **operators** (actions and their transition model), the **goal test**, and the **heuristic (evaluation) function**, often with path cost alongside. The implication: the search tree *is* the knowledge representation. Nodes stand for states, edges for operators, and the heuristic attaches knowledge about the problem to each node, telling the search which branches to grow. So the quality of the representation (how states and operators are chosen) and of the heuristic decides how efficiently the problem can be solved. See [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]] and [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics and Heuristic Search]].

</details>

### Hill climbing, foothills, plateaus, ridges, beam search and best-first search (SSG 503, 2012/13, 2014/15)

<details><summary>Solution</summary>

**Hill climbing** moves to the best neighbouring state until no neighbour is better. **Foothills** is the old name for **local maxima**: small peaks where every step goes down but higher ground exists. **Plateaus** are flat regions where neighbours are equal, so there's no direction to climb. **Ridges** rise across the allowed directions of movement, so every single step goes down. **Beam search** keeps only the best $k$ states at each level. **Best-first search** always expands the most promising node by an evaluation function (greedy: $h$; A\*: $g + h$). **Window search** is an old name for searching with a narrow alpha-beta window, guessing a small range for the value and re-searching if the true value falls outside it. See [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing]], [[artificial-intelligence/03-heuristic-search/09-beam-search|Beam Search]] and [[artificial-intelligence/03-heuristic-search/03-greedy-best-first-search|Greedy Best-First Search]], and [[artificial-intelligence/03-heuristic-search/08-hill-climbing-2|Hill Climbing 2]] for shoulders and the three types of hill climbing.

</details>

### Stochastic search (SSG 503, 2015/16)

**Explain what a stochastic search technique is, and why it is useful.**

<details><summary>Solution</summary>

A stochastic search uses randomness in choosing its next move: simulated annealing picks a random neighbour and sometimes accepts a worse one; stochastic hill climbing chooses among uphill moves at random; genetic algorithms select and mutate at random. It's useful because randomness lets the search escape local maxima, plateaus and ridges that trap deterministic hill climbing, and it explores very large spaces cheaply. See [[artificial-intelligence/03-heuristic-search/10-simulated-annealing|Simulated Annealing]].

</details>

### Greedy search and local optima (SSG 503, 2015/16)

**Why are greedy search algorithms prone to ending in local optima rather than the global optimum of the search space?**

<details><summary>Solution</summary>

A greedy algorithm always takes the move that looks best right now and never takes a worse step or reconsiders. When it reaches a point where every neighbour looks worse, it stops, even if a better point exists elsewhere that could only be reached by first going down. It has no memory of alternatives and no way to see past the local neighbourhood. See [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing]].

</details>

### Simulated annealing: will it take the worse move? (from the lessons)

**A simulated annealing search is maximising. The current state has value 10, and the chosen neighbour has value 7. Find the probability of accepting the move at temperatures $T = 15$, $T = 3$ and $T = 0.5$. Then compare a smaller drop, to a neighbour of value 9, at $T = 3$.**

<details><summary>Solution</summary>

$\Delta E = 7 - 10 = -3$, and $P(\text{accept}) = e^{\Delta E / T}$:

1. $T = 15$: $e^{-3/15} = e^{-0.2} \approx 0.819$
2. $T = 3$: $e^{-3/3} = e^{-1} \approx 0.368$
3. $T = 0.5$: $e^{-3/0.5} = e^{-6} \approx 0.00248$

The smaller drop, $\Delta E = 9 - 10 = -1$ at $T = 3$: $e^{-1/3} \approx 0.717$. Small drops are accepted more readily than big ones, and every drop gets rarer as the search cools. See [[artificial-intelligence/03-heuristic-search/10-simulated-annealing|Simulated Annealing]], whose landscape picture shows these moves.

</details>

### Two heuristics for one 8-puzzle state (from the lessons)

**The 8-puzzle's goal is 1 2 3 / 4 5 6 / 7 8 blank. For the state 2 8 3 / 1 6 4 / 7 blank 5, compute $h_1$ (misplaced tiles) and $h_2$ (Manhattan distance), showing each tile. Which is the better heuristic for A\*, and why?**

<details><summary>Solution</summary>

![An 8-puzzle start state 2 8 3, 1 6 4, 7 blank 5 beside the goal 1 2 3, 4 5 6, 7 8 blank; the start box shows h = 6 misplaced tiles.](images/qb-lessons-8puzzle.svg)

Tile by tile, with each tile's distance from home (rows plus columns):

| Tile | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| In place? | no | no | yes | no | no | no | yes | no |
| Distance | 1 | 1 | 0 | 2 | 2 | 1 | 0 | 2 |

$h_1 = 6$ (tiles 1, 2, 4, 5, 6, 8) and $h_2 = 1 + 1 + 0 + 2 + 2 + 1 + 0 + 2 = 9$. Both are admissible, and $h_2 \ge h_1$ for every state, so $h_2$ **dominates**: it's closer to the true cost, and A\* expands fewer nodes with it. See [[artificial-intelligence/03-heuristic-search/06-heuristics-for-the-8-puzzle|Heuristics for the 8-Puzzle]].

</details>

## 04. Adversarial search

Minimax, alpha-beta and solving small games.

### Nim with 7 tokens (SSG 503, 2019/20)

→ [[artificial-intelligence/04-adversarial-search/03-nim|Nim]]

**Nim: the game starts with a single stack of 7 tokens. At each move a player selects one stack and divides it into two non-empty, non-equal stacks. A player who is unable to move loses. MIN plays first. A terminal state that is a win for MIN gets utility 0; a win for MAX gets utility 1. (b) Apply the minimax algorithm to the search tree to assign utilities to all states. (3 marks) (c) If both MIN and MAX play a perfect game, who will win? Explain. (3 marks)**

<details><summary>Solution</summary>

**(b)** From 7, MIN can split into 6-1, 5-2 or 4-3. Keep splitting until no stack can be divided (stacks of 1 and 2 can't be split into two unequal non-empty parts). A terminal state is a loss for whoever is to move there. Back up: max at MAX's turns, min at MIN's turns. (Identical states reached by different routes are drawn once.)

![The Nim game tree from one stack of 7, MIN to move first; each state shows the stacks, whose turn it is, and its minimax value (1 means MAX wins); the root value is 1, so MAX wins with perfect play.](images/qb-nim.svg)

**(c) MAX wins.** The root's value is 1. Whatever MIN does first (6-1, 5-2 or 4-3), MAX has a reply worth 1: from 6-1 or 5-2 MAX moves to 4-2-1, and from 4-3 to 4-2-1 or 3-3-1. From those, every line ends with MIN facing a position with no legal move (2-2-1-1-1), so MIN loses. MIN's only hope is MAX making a mistake.

</details>

### Alpha-beta on the A–O tree (SSG 503, 2019/20)

→ [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]]

**Given the search tree (MAX root A; MIN nodes B, C; MAX nodes D, E, F, G; leaves H = 6, I = 5, J = 8, K = 10, L = 2, M = 1, N = 15, O = 18), apply alpha-beta pruning and show where the alpha and beta cuts are applied and which parts of the tree are pruned. (9 marks)**

<details><summary>Solution</summary>

1. **D** (MAX): H = 6, I = 5 → D = 6. **B** now has $\beta = 6$.
2. **E** (MAX), passed $\beta = 6$: J = 8 → $\alpha = 8 \ge \beta = 6$. **Beta cut: prune K.** E returns 8.
3. **B** = min(6, 8) = 6. **A** now has $\alpha = 6$.
4. **F** (MAX), passed $\alpha = 6$: L = 2, M = 1 → F = 2 (neither beats $\alpha$).
5. **C** (MIN): $\beta = 2 \le \alpha = 6$. **Alpha cut: prune G** and its leaves N and O.
6. **A** = max(6, 2) = **6**.

![The 2019/20 SSG 503 tree solved with alpha-beta: root A is 6; the leaf 10 under E and the whole subtree G with leaves 15 and 18 are pruned.](images/qb-1920-alphabeta.svg)

Leaves examined: H, I, J, L, M (5 of 8). The cut at E is a **beta cut** (a MAX node stops because MIN above already has better); the cut at C is an **alpha cut** (a MIN node stops because MAX above already has better).

</details>

### Minimax and alpha-beta on a three-way choice (from the lessons)

**A MAX root has three MIN children. Their leaves, left to right, are 4, 7, 9; 3, 8, 6; and 5, 2, 10. (a) Find the minimax value of the root. (b) Run alpha-beta left to right and list the leaves it never examines.**

<details><summary>Solution</summary>

(a) The MIN nodes are $\min(4,7,9) = 4$, $\min(3,8,6) = 3$ and $\min(5,2,10) = 2$, so the root is $\max(4,3,2) = $ **4**.

(b) The first MIN node examines all three leaves and returns 4, so the root has $\alpha = 4$. At the second, leaf 3 makes its $\beta = 3 \le \alpha$: MIN will give at most 3, which MAX already beats, so **8 and 6 are pruned**. At the third, 5 gives $\beta = 5$ (no prune), then 2 gives $\beta = 2 \le 4$, so **10 is pruned**. Three of nine leaves skipped, and the root is still 4.

![A two-level game tree: a MAX root over three MIN nodes with leaves 4, 7, 9; 3, 8, 6; and 5, 2, 10; the MIN values are 4, at most 3 and at most 2, so the root is 4; leaves 8 and 6 and leaf 10 are pruned and greyed out.](images/qb-lessons-alphabeta.svg)

See [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|Alpha-Beta Pruning 1]].

</details>

## 05. Constraint satisfaction

Cryptarithmetic and other constraint problems.

### Cryptarithmetic: `BASE + BALL = GAMES` (SSG 503, 2019/20)

→ [[artificial-intelligence/05-constraint-satisfaction/02-cryptarithmetic-1|Cryptarithmetic 1]], [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]]

**(i) What is cryptarithmetic? (2 marks) (ii) Solve: `BASE + BALL = GAMES`. (8 marks)**

<details><summary>Solution</summary>

**(i)** A cryptarithmetic puzzle is a sum in which each letter stands for a different digit. The rules: digits are 0 to 9; each letter has one value and different letters have different values; a number can't begin with 0; and ordinary arithmetic must hold once the letters are replaced. It's a constraint satisfaction problem, solved by reasoning about each column and its carry, with backtracking when a guess breaks a rule.

**(ii)** Columns from the right are 1 (units) to 5. Write $c_1, c_2, c_3, c_4$ for the carries.

1. **Column 5:** `GAMES` has 5 letters and the addends have 4, so G is a carry: **G = 1**.
2. **Column 4:** B + B + $c_3$ = A + 10. So $2B + c_3 \ge 10$, and B is at least 5.
3. **Column 3:** A + A + $c_2$ = M + 10$c_3$.
4. **Column 2:** S + L + $c_1$ = E + 10$c_2$.
5. **Column 1:** E + L = S + 10$c_1$.
6. Trying values with these constraints (B from 5 to 9) gives one solution: **B = 7, A = 4, S = 8, E = 3, L = 5, M = 9, G = 1**.
7. **Check:** 7483 + 7455 = 14938. Column 1: 3 + 5 = 8 = S, no carry. Column 2: 8 + 5 = 13: E = 3, carry 1. Column 3: 4 + 4 + 1 = 9 = M. Column 4: 7 + 7 = 14: A = 4, carry 1 = G. ✓

It's the only solution.

</details>

### Cryptarithmetic: `RED + ROE = DEER` (SSG 503, 2012/13, 2014/15, 2016/17)

→ [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]]

**Without necessarily solving the problem, draw a search tree for the solution of `RED + ROE = DEER`, explaining in detail the basis for the branching at each level.**

<details><summary>Solution</summary>

**The basis for branching.** Work column by column from the right. In each column the unknown is whether that column produces a carry (0 or 1), so each level of the tree branches two ways: **no carry** and **carry**. A branch dies as soon as its column equation can't be satisfied with distinct digits.

1. **Root:** `RED + ROE = DEER`. `DEER` has one more digit than the addends, so **D = 1** (the final carry).
2. **Level 1, units:** D + E = R + 10$c_1$, i.e. 1 + E = R + 10$c_1$. Branches: $c_1 = 0$ (R = E + 1) and $c_1 = 1$ (E = 9, R = 0, which fails, since R leads a number and can't be 0).
3. **Level 2, tens:** E + O + $c_1$ = E + 10$c_2$, so O + $c_1$ = 10$c_2$. Branches: $c_2 = 0$ (O = 0 when $c_1 = 0$) and $c_2 = 1$ (O = 10 − $c_1$, impossible for a digit when $c_1 = 0$).
4. **Level 3, hundreds:** R + R + $c_2$ = E + 10$c_3$, with $c_3 = 1$ = D. With $c_2 = 0$: 2R = E + 10, and with R = E + 1: 2E + 2 = E + 10, so **E = 8, R = 9**.

Drawing it: the root box, two children for $c_1$ (one crossed out), two children for $c_2$ under the live one (one crossed out), then the final column.

**The solution the tree leads to:** R = 9, E = 8, D = 1, O = 0. Check: 981 + 908 = 1889. ✓ It's unique.

</details>

### Cryptarithmetic: `SEND + MORE = MONEY`, and `CROSS + ROADS = DANGER` (SSG 503 class exercises)

<details><summary>Solution</summary>

**`SEND + MORE = MONEY`:** M = 1 (the carry into the fifth column), then O = 0, S = 9, E = 5, N = 6, D = 7, R = 8, Y = 2. Check: 9567 + 1085 = 10652. ✓ Unique.

**`CROSS + ROADS = DANGER`:** D = 1 (the carry), then C = 9, R = 6, O = 2, S = 3, A = 5, N = 8, G = 7, E = 4. Check: 96233 + 62513 = 158746. ✓ Unique.

</details>

### An exam timetable as a CSP (from the lessons)

**Four exams, SSG 501, 503, 505 and 511, go into three slots: Monday, Tuesday, Wednesday. These pairs share students, so they can't be in the same slot: 501–503, 503–505, 505–511, 501–511, 503–511. (a) State the variables, domains and constraints. (b) Solve it by backtracking, taking exams in the order listed and slots in the order Mon, Tue, Wed. List every value that fails.**

<details><summary>Solution</summary>

(a) **Variables:** the four exams. **Domains:** {Mon, Tue, Wed} for each. **Constraints:** for each clashing pair, the two slots differ.

(b) 501 = Mon. 503: Mon fails (clashes with 501), Tue works. 505: Mon works (it clashes only with 503 and 511). 511: Mon fails (505 and 501), Tue fails (503), Wed works. **Answer:** 501 Mon, 503 Tue, 505 Mon, 511 Wed, with three failed values and no backtracking needed.

![The exam timetable as a constraint graph: SSG 501, 503, 505 and 511, with a line between each clashing pair; 501 and 505 on Monday, 503 on Tuesday, 511 on Wednesday.](images/qb-lessons-timetable.svg)

See [[artificial-intelligence/05-constraint-satisfaction/01-constraint-satisfaction-problems|Constraint Satisfaction Problems]].

</details>

### Cryptarithmetic: `TO + GO = OUT` (from the lessons)

**Solve `TO + GO = OUT`: each letter is a different digit, and no number starts with 0. Show the column reasoning.**

<details><summary>Solution</summary>

1. Two 2-digit numbers sum to under 200, so the carry into the hundreds is 1: **O = 1**.
2. Units: O + O = 2, no carry, so **T = 2**.
3. Tens: T + G = 2 + G must give U with a carry of 1, so $2 + G = 10 + U$, which means $G \ge 8$. G = 9 gives U = 1, already taken by O. So **G = 8, U = 0**.

Check: $21 + 81 = 102$. It's the only solution. See [[artificial-intelligence/05-constraint-satisfaction/02-cryptarithmetic-1|Cryptarithmetic 1]].

</details>

## 06. Logic and Knowledge

Propositional and first-order logic, inference, Prolog-shaped traces, applications, Lisp and expert systems.

### Truth-table count for an implication (from the lessons)

**For the formula $(Q \vee \neg P) \to \neg R$ over $P$, $Q$ and $R$, in how many of the 8 rows is it true? Count by cases, showing the false rows.**

<details><summary>Solution</summary>

The implication is false only where the antecedent is true and $\neg R$ is false, i.e. where $R$ is true and $Q \vee \neg P$ is true. With $R$ true there are 4 rows over $P, Q$: (true, true) gives antecedent true; (true, false) gives false; (false, true) gives true; (false, false) gives true via $\neg P$. So 3 of those 4 rows are false, 1 is true. With $R$ false the consequent $\neg R$ is true, so all 4 rows are true whatever the antecedent. Total: $1 + 4 = \mathbf{5}$ true rows of 8.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]]

</details>

### Forward chaining rounds (from the lessons)

**Facts: $P(a)$, $Q(a)$, $Q(b)$. Rules: $Q(x) \to R(x)$ and $R(a) \to S(a)$. Run forward chaining to its fixpoint: what is derived in each round, and when does it stop?**

<details><summary>Solution</summary>

Round 1: the first rule matches $Q(a)$ and $Q(b)$, deriving $R(a)$ and $R(b)$. Round 2: the second rule now matches $R(a)$, deriving $S(a)$; nothing else new matches. Round 3 derives nothing, so chaining stops with $S(a)$ derived — in 2 deriving rounds. Note $R(b)$ fires no second rule, because the second rule names $a$ specifically.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]]

</details>

### One unification, nested (from the lessons)

**Unify $\text{ancestor}(X, \text{parent}(Y))$ with $\text{ancestor}(\text{father}(\text{bob}), \text{parent}(\text{ann}))$. Give the substitution, and check by applying it.**

<details><summary>Solution</summary>

Functors match, so unify arguments pairwise threading one substitution: $X$ against $\text{father}(\text{bob})$ binds $X = \text{father}(\text{bob})$; $\text{parent}(Y)$ against $\text{parent}(\text{ann})$ binds $Y = \text{ann}$. Applying $\{X = \text{father}(\text{bob}), Y = \text{ann}\}$ to the first atom gives $\text{ancestor}(\text{father}(\text{bob}), \text{parent}(\text{ann}))$, identical to the second — unification succeeds with that substitution.

**Revise:** [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|Logic Programming]]

</details>

## 07. Planning

States, STRIPS-style operators and searching for a plan.

### A shorter tower goal (from the lessons)

**From the lesson's initial blocks state ($\text{On}(c,a)$, $\text{OnTable}(a)$, $\text{OnTable}(b)$, $\text{Clear}(b)$, $\text{Clear}(c)$, $\text{HandEmpty}$), find a plan for the single goal $\text{On}(a,c)$ alone. Give the operators in order, checking each step's preconditions.**

<details><summary>Solution</summary>

1. `unstack(c,a)`: `On(c,a)`, `Clear(c)` and an empty hand all hold. Now holding c, and a is clear.
2. `putdown(c)`: holding c, so legal. C is on the table; hand empty.
3. `pickup(a)`: a is clear and the hand is empty, so legal. Now holding a.
4. `stack(a,c)`: holding a, and c is clear on the table, so legal. `On(a,c)` holds — the goal, reached in 4 operators.

Breadth-first search over states finds this plan expanding 23 states, confirming nothing shorter works (a must be freed from c, put beside it, then stacked).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]]

</details>

### Rejecting an illegal first step (from the lessons)

**A proposed plan begins with `pickup(a)` from the initial state above. Is the plan legal? If not, state the step at which validation rejects it and the precondition that fails.**

<details><summary>Solution</summary>

Illegal at step 1. `pickup(a)` needs `Clear(a)` and an empty hand; the hand is empty, but `Clear(a)` is false because `On(c,a)` — c sits on a. Validation rejects the plan immediately, before any later step can matter: c must come off a first (for example by `unstack(c,a)`).

**Revise:** [[artificial-intelligence/07-planning/01-planning|Planning]]

</details>

## 08. Reasoning Under Uncertainty

Bayes' rule, certainty factors, and fuzzy sets.

### Bayes with a 2% prior (from the lessons)

**A disease has prevalence 2%. A test has sensitivity 90% and a false-positive rate of 10%. A patient tests positive. Find $P(\text{disease} \mid +)$ by counting per 1,000 people.**

<details><summary>Solution</summary>

Per 1,000 people: diseased $1000 \times 2\% = 20$, of whom $90\%$ — 18 — test positive. Healthy: 980, of whom $10\%$ — 98 — also test positive. Positives total $18 + 98 = 116$, of which 18 are diseased:

$$P(\text{disease} \mid +) = \frac{18}{116} = \frac{9}{58} \approx 0.155$$

About 15.5% — despite a positive result from a 90%-sensitive test, because the healthy pile is so much larger. That gap between sensitivity and posterior is the base-rate effect.

**Revise:** [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|Reasoning Under Uncertainty]]

</details>

### Combining two certainty factors (from the lessons)

**Two rules conclude the same proposition with certainty factors 0.7 and 0.6 (both positive). Combine them into one factor, stating the rule you use.**

<details><summary>Solution</summary>

Both positive, so corroboration combines by $x + y - xy$: $0.7 + 0.6 - 0.7 \times 0.6 = 1.3 - 0.42 = 0.88$. The combined factor 0.88 is stronger than either contribution alone and still below certainty 1, as the diminishing-returns form guarantees.

**Revise:** [[artificial-intelligence/08-reasoning-under-uncertainty/02-certainty-factors|Certainty Factors]]

</details>

### Membership and a clipped peak (from the lessons)

**“Hot” is the triangle rising from 0 at 10°C to 1 at 25°C and falling to 0 at 40°C. A rule “if temperature is hot then fan speed is high” fires at 20°C onto an output set peaking at membership 1. Find the firing strength, and the clipped membership at that peak.**

<details><summary>Solution</summary>

At 20°C the temperature is on the rising side: $\mu_{\text{hot}}(20) = (20 - 10) / (25 - 10) = 10/15 = 2/3$. That is the firing strength $\alpha$. Clipping caps every output membership at $\alpha$, so at the peak (unclipped membership 1) the clipped value is $\min(1, 2/3) = 2/3$.

**Revise:** [[artificial-intelligence/08-reasoning-under-uncertainty/03-fuzzy-sets|Fuzzy Sets]]

</details>

## From the other SSG 518 subjects

SSG 518 also covers information theory, pattern recognition and self-organising systems, which are taught in other subjects. Their questions are here so the exam practice stays in one place.

### Entropy from a joint table (SSG 503, 2019/20)

→ [[information-theory/02-entropy-joint-conditional-and-mutual|Entropy, Joint, Conditional and Mutual Information]]

**Find the entropy of the following (15 marks):**

| X | Y | P(X, Y) |
|---|---|---|
| \* | \* | 1/8 |
| 1 | a | 1/16 |
| 0 | b | 1/8 |
| 1 | c | 1/2 |
| 0 | d | 1/16 |
| 0 | a | 1/4 |
| 1 | b | 1/8 |
| 0 | c | 1/4 |
| 1 | d | 1/2 |

<details><summary>Solution</summary>

**Check the table first.** The probabilities add up to **2**, not 1, so it isn't a valid distribution. (This is the same table worked in the SSG 518 class notes, which ended with a negative entropy and a mutual information larger than either entropy, both impossible.) State the fix: "The table sums to 2, so I divide every entry by 2." Each probability halves: 1/16, 1/32, 1/16, 1/4, 1/32, 1/8, 1/16, 1/8, 1/4.

**Joint entropy:** $H(X,Y) = -\sum p \log_2 p = 2.8125$ bits.

**Marginals:** p(X = \*) = 1/16, p(X = 1) = 19/32, p(X = 0) = 11/32. p(Y = \*) = 1/16, p(a) = 5/32, p(b) = 1/8, p(c) = 3/8, p(d) = 9/32.

**H(X) = 1.2261 bits, H(Y) = 2.0888 bits**, so the mutual information is $I = H(X) + H(Y) - H(X,Y) = 0.5024$ bits.

Every result is non-negative, and $I$ is smaller than both $H(X)$ and $H(Y)$, as it must be.

</details>

### Why a loaded coin has lower entropy (SSG 503, 2016/17, 2017/18)

→ [[information-theory/01-what-information-is|What Information Is]]

**Explain, using sample numerical values, why the entropy of a loaded coin is lower than that of a fair coin.**

<details><summary>Solution</summary>

$H = -[p \log_2 p + (1-p)\log_2(1-p)]$, where $p$ is the probability of heads.

| P(heads) | P(tails) | Entropy (bits) |
|---|---|---|
| 0.5 | 0.5 | 1.000 |
| 0.4 | 0.6 | 0.971 |
| 0.3 | 0.7 | 0.881 |
| 0.2 | 0.8 | 0.722 |
| 0.1 | 0.9 | 0.469 |

Entropy measures uncertainty. A fair coin is as unpredictable as a two-outcome event can be, so each toss carries the full 1 bit. A loaded coin mostly lands the same way, so you can often guess the result; each toss surprises you less and carries less information. At the extreme, a two-headed coin has entropy 0: every toss is certain.

</details>

### Classifying leaves by nearest neighbour and centroid (SSG 503, 2012/13, 2014/15)

→ [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]], [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]]

**A chart shows a two-dimensional plot of two features of leaves: class 1 points around feature 1 = 8 to 13, feature 2 = 9 to 13; class 2 around 10 to 14, 3 to 6; class 3 around 28 to 37, 15 to 20. Classify these samples using both the nearest neighbour and centroid methods: (a) 14 mm, 6.5 mm; (b) 10 mm, 13.5 mm; (c) 35 mm, 18 mm.**

<details><summary>Solution</summary>

**Method.** Nearest neighbour: find the single closest plotted point and take its class. Centroid: average each class's points to get its centre, then take the class whose centre is closest. Use Euclidean distance.

Centres read off the chart (approximate, which the examiner accepts): class 1 ≈ (10, 11), class 2 ≈ (12, 4.5), class 3 ≈ (31, 16.5).

1. **(a) (14, 6.5):** distance to class 2's centre ≈ 2.83; to class 1's ≈ 6.02; class 3 is far. The nearest plotted point is also a class 2 point (around (14, 6)). **Class 2** by both methods.
2. **(b) (10, 13.5):** right above the class 1 group; nearest point and nearest centre are both class 1. **Class 1** by both.
3. **(c) (35, 18):** inside the class 3 group. **Class 3** by both.

Say in your answer that the two methods agree here because the classes are well separated; they would differ for a point near the edge of a long or oddly shaped class, where one plotted point can be closer than the class's centre.

</details>

### Self-organising systems (SSG 503, 2016/17, 2017/18, 2019/20)

**What is a self-organising system? Give three examples and explain why each can be said to be self-organising.**

<details><summary>Solution</summary>

A self-organising system is one in which overall order arises from local interactions between the parts of an initially disordered system, with no central control or external guidance. Examples: **an ant colony** (ants follow simple local rules and pheromone trails, and efficient paths to food emerge with no leader); **a flock of birds or school of fish** (each animal keeps a distance from its neighbours and the flock moves as one); **a self-organising map** (neurons compete for each input and the map arranges itself so similar inputs land near each other). Each is self-organising because the order isn't designed or imposed; it emerges from many local interactions. See [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]].

</details>

## SSG 518 class test (2026)

The questions from the 2026 SSG 518 class test, in the order they were set. Question 1 is information theory and self-organising systems; question 2 is rational decision making and pattern classifiers.

### Question 1(a): entropy in information theory (SSG 518 class test, 2026)

→ [[information-theory/01-what-information-is|What Information Is]]

**What is entropy as applied to information theory?**

<details><summary>Solution</summary>

Entropy is the average amount of information, or surprise, in the outcome of a random variable. It measures how uncertain you are before you see the outcome. For a variable $X$ whose outcomes have probabilities $p(x)$:

$$H(X) = -\sum_x p(x) \log_2 p(x) \text{ bits}$$

It is 0 when one outcome is certain, and largest when every outcome is equally likely (1 bit for a fair coin).

**It is the same formula as decision-tree entropy.** A decision tree applies it to the class labels in a group of rows; information theory applies it to any random variable, or to two variables together (joint entropy). If you know one, you know the other.

</details>

### Question 1(b): entropy of a joint table (SSG 518 class test, 2026)

→ [[information-theory/02-entropy-joint-conditional-and-mutual|Entropy, Joint, Conditional and Mutual Information]]

**Find the entropy of the following:**

| X | Y | P(X, Y) |
|---|---|---|
| \* | \* | 1/8 |
| 1 | a | 1/16 |
| 0 | b | 1/8 |
| 1 | c | 1/2 |
| 0 | d | 1/16 |
| 0 | a | 1/4 |
| 1 | b | 1/8 |
| 0 | c | 1/4 |
| 1 | d | 1/2 |

<details><summary>Solution</summary>

This is the same table as the 2019/20 SSG 503 paper, worked in full under [[artificial-intelligence/question-bank#Entropy from a joint table (SSG 503, 2019/20)|Entropy from a joint table]].

1. **Check the table first.** The probabilities add up to 2, not 1. Write one line saying so: "The table sums to 2, so I divide every entry by 2."
2. **Joint entropy** of the halved table: $H(X,Y) = -\sum p \log_2 p = 2.8125$ bits.
3. If the question wants more, the marginals give $H(X) = 1.2261$ bits and $H(Y) = 2.0888$ bits, and the mutual information is $I = H(X) + H(Y) - H(X,Y) = 0.5024$ bits.

</details>

### Question 1(c): three self-organising systems (SSG 518 class test, 2026)

→ [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]]

**Give three examples of self-organising systems and explain why each can be said to be a self-organising system.**

<details><summary>Solution</summary>

A system is self-organising when order across the whole system emerges from its parts acting on local information, through feedback, with no central control. Each example must show those three things.

1. **A flock of birds.** Each bird only follows its nearest neighbours' speed and direction (local interaction). A turn by a few birds spreads through the flock (feedback). The whole flock moves as one shape, but no bird leads it or knows its shape (emergence, no central control).
2. **A magnet forming (spontaneous magnetism).** The tiny magnetic units start pointing in random directions. Each lines up with its neighbours (local interaction), and the alignments reinforce each other (positive feedback). The whole piece ends up with one magnetic direction that nothing outside imposed.
3. **An ant colony finding food.** Each ant follows the pheromone trail nearest to it and lays more pheromone on the way back (local interaction and positive feedback). Short paths get more pheromone, so the colony settles on the shortest route, though no ant plans it.

Other accepted examples: cellular automata, herds of animals, groupthink, a self-organising map.

</details>

### Question 2(a): decision making and its goal (SSG 518 class test, 2026)

→ [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]]

**Define decision making and state its goals.**

<details><summary>Solution</summary>

**Decision making** is the process of choosing a course of action out of a number of different alternatives.

**Its goal** is to pick the course of action that brings the most benefit to the decision maker (in an organisation, to the organisation). Rational decision making reaches that goal by comparing the costs and benefits of every option with logic and a systematic process, instead of feeling, so that it gets the most benefit for the least cost.

</details>

### Question 2(b): the two types of decision (SSG 518 class test, 2026)

→ [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]]

**Explain two types of decision you know.**

<details><summary>Solution</summary>

1. **Deciding "which one".** You pick one option from a list, for example which of three used cars to buy, or whether to go to class or to church. You decide it with **net benefit**.
2. **Deciding "how many".** You choose an amount, for example how many hours to study or how many tyres to replace. You decide it with **marginal analysis**.

</details>

### Question 2(c): the housing decision with new weights (SSG 518 class test, 2026)

→ [[machine-learning/11-other-architectures/08-rational-decision-making-2|Rational Decision Making 2]]

**Solve the following problem using the rational decision making technique. Long-term solution (LST) has the weight 0.9, time 0.6 and cost 0.3.**

| Alternative | LST | Time | Cost |
|---|---|---|---|
| Bigger home | 1 | 4 | 4 |
| Storage | 4 | 1 | 1 |
| Increase size of existing home | 2 | 3 | 2 |
| Reduce family size | 3 | 2 | 3 |

<details><summary>Solution</summary>

**Say how you read the table.** These are ranks: 1 is the best and 4 the worst on each criterion. So the **lowest** weighted total wins. Write that line in your answer; it is where the marks for method start.

**Formula:** total = (LST rank × 0.9) + (time rank × 0.6) + (cost rank × 0.3).

| Alternative | LST × 0.9 | Time × 0.6 | Cost × 0.3 | Total |
|---|---|---|---|---|
| Bigger home | 1 × 0.9 = 0.9 | 4 × 0.6 = 2.4 | 4 × 0.3 = 1.2 | 4.5 |
| Storage | 4 × 0.9 = 3.6 | 1 × 0.6 = 0.6 | 1 × 0.3 = 0.3 | 4.5 |
| Increase size of existing home | 2 × 0.9 = 1.8 | 3 × 0.6 = 1.8 | 2 × 0.3 = 0.6 | **4.2** |
| Reduce family size | 3 × 0.9 = 2.7 | 2 × 0.6 = 1.2 | 3 × 0.3 = 0.9 | 4.8 |

![Weighted totals with LST 0.9, time 0.6 and cost 0.3, ranks 1 best: bigger home 4.5, storage 4.5, increase size 4.2, reduce family size 4.8; the shortest bar, increase size of existing home, wins.](images/qb-test26-housing.svg)

**Answer: increase the size of the existing home (4.2).** It is never the best on any one criterion, but it is second best on the one that matters most and never the worst, so it has the lowest total.

**Worth one more line:** with weights of 0.6, 0.3 and 0.1 the bigger home wins (2.2). Here time and cost carry much more weight next to LST (0.6 and 0.3 against 0.9), so the bigger home's bad time and cost ranks pull it down to a tie with storage.

</details>

### Question 2(d): marginal benefit and marginal cost (SSG 518 class test, 2026)

→ [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]]

**Differentiate between marginal benefit and marginal cost.**

<details><summary>Solution</summary>

1. **Marginal benefit** is the extra benefit you get from taking one more step: one more tyre, one more hour of study.
2. **Marginal cost** is the extra cost of taking that same one more step.

You compare the two for every step: take the step only when its marginal benefit is bigger than its marginal cost. For example, if a third new tyre adds ₦9,000 to the car's value but costs ₦10,000, its marginal benefit is below its marginal cost, so you stop at two tyres. Marginal benefit usually falls with each step, which is why there is a stopping point.

</details>

### Question 2(e): the option each type of decision chooses (SSG 518 class test, 2026)

→ [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]]

**What option do you consider in the two types of decision making methods?**

<details><summary>Solution</summary>

1. **"Which one" (net benefit).** Work out net benefit = benefit − cost for each option. Never choose an option with a negative net benefit; among the rest, choose the one with the **highest positive net benefit**. If every option is negative, choose none.
2. **"How many" (marginal analysis).** Take each extra unit only while its **marginal benefit is bigger than its marginal cost**, and stop at the first unit where it isn't.

</details>

### Question 2(f): parametric and non-parametric models (SSG 518 class test, 2026)

→ [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]]

**Differentiate parametric and non-parametric models.**

<details><summary>Solution</summary>

| | Parametric | Non-parametric |
|---|---|---|
| Form | Assumes a fixed shape for the data, such as a Gaussian bell | Assumes no fixed shape; the data decides it |
| Number of parameters | Fixed before training, whatever the amount of data (a Gaussian has a mean and a variance per feature) | Grows with the data (KNN keeps every training point) |
| Training data after training | Can be thrown away; only the parameters are kept | Must be kept, because predictions use it |
| Speed and memory | Fast and small | Slower and larger as the data grows |
| When it does well | When the assumed shape is right, even with little data | When the shape is unknown or odd, given enough data |
| Examples | Naive Bayes with Gaussians, the minimum-distance (nearest-mean) classifier, linear and logistic regression | KNN, Parzen windows, kernel density estimation, decision trees |

</details>

## About this question bank

The SSG 503 questions are copied from the papers, supplied as scans, with typos fixed. The leaf-classification chart is described in words because the original is a scan; its class centres are read off the chart and are approximate. Every calculation is computed and asserted by `scripts/diagrams/ai_question_bank.py` (run it from the vault root), which also draws the diagrams; the questions from the lessons, added 2026-12-08, are in its `check_new()`. The §06–08 questions added 2026-12-13 are computed and asserted by `scripts/diagrams/ai_logic.py` instead, since their lessons' machinery lives there. First added 2026-11-26 with the 2025/26 SSG 518 paper in it; that paper is now [[old-unilag-systems-engineering/500l/ssg-518-mock-exam-1|SSG 518 Mock Exam 1]].
