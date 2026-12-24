---
id: 9aed2db9-4db0-4502-a4ab-76ce6283065d
kind: exam
minutes: 180
choose: 4
---

# SSG 518 Mock Exam 4: The 2015/2016 SSG 503 Paper

This is the real 2015/2016 first-semester SSG 503 (Artificial Intelligence) exam, set out as a timed paper. SSG 503 covered the same topics as SSG 518 does now. Take it after Mock 3. Sit it closed book, on paper, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Question 1 carries 34 marks and the others 22 each, so the paper is out of 100 marks. Time allowed: **3 hours**: about 60 minutes for Question 1 and 40 minutes for each of the others. The app counts your best four questions, so make sure Question 1 is one of them. The paper prints no marks at all, so all the marks are ours, shared out like the 2016/2017 paper. Worked answers open after you submit; mark your answers against them honestly, step by step.

## Question 1

Consider the tree shown below. The numbers on the arcs are the arc lengths.

![The search tree: A to B costs 1 and A to C 3; B to D 1 and B to E 1; C to G 1 and C to H 2; D to F 1; F to K 2 and F to L 2; H to I 1 and H to J 1.](../../artificial-intelligence/images/qb-1516-tree.svg)

Assume that the nodes are expanded in alphabetical order when no other order is specified by the search, and that the goal is state G. No visited or expanded lists are used. What order would the states be expanded by each type of search? Stop when you expand G. Write only the sequence of states expanded by each search.

### (a) Breadth-first search
<!-- q: open id="0acb7993" marks="8" -->

Write the sequence of states expanded by breadth-first search. (8 marks)

<details><summary>Solution</summary>

**A, B, C, D, E, G**

**Marks:** one for each state in its right place (6 marks), and two for stopping at G (2 marks).

**How to get it.** Breadth-first search finishes one level before it goes down to the next. New states join the **back** of the waiting line, and you always expand the one at the front.

| Step | Expand | Waiting line after it |
| --- | --- | --- |
| 1 | A | B, C |
| 2 | B | C, D, E |
| 3 | C | D, E, G, H |
| 4 | D | E, G, H, F |
| 5 | E | G, H, F |
| 6 | G | stop |

![Breadth-first search on the tree: A, B, C, D, E, G are expanded in that order, one level at a time](../../artificial-intelligence/images/ssg518-m4-bfs.svg)

**Revise:** [[artificial-intelligence/02-uninformed-search/03-breadth-first-search|Breadth-First Search]].

</details>

### (b) Depth-first search
<!-- q: open id="29bbcde1" marks="9" -->

Write the sequence of states expanded by depth-first search. (9 marks)

<details><summary>Solution</summary>

**A, B, D, F, K, L, E, C, G**

**Marks:** one for each state in its right place (9 marks).

**How to get it.** Depth-first search goes down one branch to the bottom before it tries the next. New states join the **front** of the waiting line.

| Step | Expand | Waiting line after it |
| --- | --- | --- |
| 1 | A | B, C |
| 2 | B | D, E, C |
| 3 | D | F, E, C |
| 4 | F | K, L, E, C |
| 5 | K | L, E, C |
| 6 | L | E, C |
| 7 | E | C |
| 8 | C | G, H |
| 9 | G | stop |

![Depth-first search on the tree: A, B, D, F, K, L, E, C, G are expanded in that order, the whole left branch first](../../artificial-intelligence/images/ssg518-m4-dfs.svg)

K, L and E have no children, so the search backs up from each of them.

**Revise:** [[artificial-intelligence/02-uninformed-search/04-depth-first-search|Depth-First Search]].

</details>

### (c) Uniform-cost search
<!-- q: open id="83136228" marks="9" -->

Write the sequence of states expanded by uniform-cost search. (9 marks)

<details><summary>Solution</summary>

**A, B, D, E, C, F, G**

**Marks:** one for each state in its right place (7 marks), and two for stopping when G is expanded, not when it is first seen (2 marks).

**How to get it.** Uniform-cost search always expands the waiting state that is cheapest to reach from A. The number in brackets is that cost: add up the arcs on the way. When two costs are equal, take the letters in alphabetical order.

| Step | Expand | Waiting line after it, cheapest first |
| --- | --- | --- |
| 1 | A (0) | B (1), C (3) |
| 2 | B (1) | D (2), E (2), C (3) |
| 3 | D (2) | E (2), C (3), F (3) |
| 4 | E (2) | C (3), F (3) |
| 5 | C (3) | F (3), G (4), H (5) |
| 6 | F (3) | G (4), H (5), K (5), L (5) |
| 7 | G (4) | stop |

![Uniform-cost search on the tree: A at cost 0, B at 1, D and E at 2, C and F at 3, then G at 4](../../artificial-intelligence/images/ssg518-m4-ucs.svg)

**The trap:** G is seen at step 5, but F costs only 3, so F comes first. Without it you would lose two marks.

**Revise:** [[artificial-intelligence/02-uninformed-search/07-uniform-cost-search-1|Uniform-Cost Search 1]].

</details>

### (d) Iterative deepening search
<!-- q: open id="08fad585" marks="8" -->

Write the sequence of states expanded by iterative deepening search, round by round. (8 marks)

<details><summary>Solution</summary>

**How to get it.** Do a depth-first search that may not go below a depth limit. If G isn't found, raise the limit by 1 and start again from A.

| Limit | States expanded | Marks |
| --- | --- | --- |
| 0 | A | (1 mark) |
| 1 | A, B, C | (2 marks) |
| 2 | A, B, D, E, C, G | (5 marks) |

So the full sequence is **A; A, B, C; A, B, D, E, C, G**.

![The last round of iterative deepening, with limit 2: A, B, D, E, C, G are expanded in that order, and nothing below the dashed line is opened](../../artificial-intelligence/images/ssg518-m4-ids.svg)

F is at depth 3, below the limit, so the last round never opens it.

**Revise:** [[artificial-intelligence/02-uninformed-search/06-iterative-deepening-search|Iterative Deepening Search]].

</details>

## Question 2

### (i) Depth-first and iterative deepening search
<!-- q: open id="26ca4234" marks="11" -->

Explain briefly the difference between depth-first search and iterative deepening search. (11 marks)

<details><summary>Solution</summary>

**Depth-first search follows one branch to the bottom, then backs up and tries the next (2 marks).**

**Iterative deepening search is depth-first search done again and again with a depth limit: 0, then 1, then 2, until the goal is found (2 marks).**

**The differences (6 marks, two for each of the first three rows).** Here $b$ is the number of children of each node, $d$ is the depth of the nearest goal and $m$ is the greatest depth:

| | Depth-first | Iterative deepening |
| --- | --- | --- |
| Always finds a goal? | no, it can go down an endless branch | yes, if $b$ is finite |
| Which goal does it find? | the first on its way, maybe a deep one | the nearest one |
| Time | $O(b^m)$ | $O(b^d)$ |
| Memory | $O(bm)$ | $O(bd)$ |

**What is the same (1 mark).** Both use little memory. Iterative deepening repeats the top levels, but those have few nodes, so the extra work is small.

![Iterative deepening on a tree of 15 nodes: dashed lines show the limits 0, 1, 2 and 3, and the goal M on the bottom level is found only when the limit reaches 3](../../artificial-intelligence/images/se-ids-tree.svg)

**Think of it like this:** you lost your key. Depth-first walks down one road to its very end before it tries another. Iterative deepening checks everything within one street of home, then everything within two streets.

**Revise:** [[artificial-intelligence/02-uninformed-search/06-iterative-deepening-search|Iterative Deepening Search]], [[artificial-intelligence/02-uninformed-search/04-depth-first-search|Depth-First Search]].

</details>

### (ii) State space search and game trees
<!-- q: open id="9c0c6c0c" marks="11" -->

Explain briefly the difference between state space search and game tree evaluation. (11 marks)

<details><summary>Solution</summary>

**State space search looks for a path of moves from a start state to a goal state (2 marks).** One player makes every move. Finding a road from Lagos to Abuja is an example.

**Game tree evaluation scores the possible positions of a two-player game to choose the best move now (2 marks).** The other player also moves, and wants you to lose. Ayo and chess are examples.

**The differences (6 marks, two for each of the first three rows):**

| | State space search | Game tree evaluation |
| --- | --- | --- |
| Who moves? | only you | you (MAX) and your opponent (MIN), in turn |
| How is a state judged? | a goal test, and the cost so far | a score for each end position |
| What is the answer? | a whole path to the goal | the best next move |
| Usual methods | breadth-first, depth-first, A\* | minimax, alpha-beta pruning |

![Left, a state space search where the answer is the path A, C, F. Right, a game tree where MIN takes 3 and 2, so MAX plays left for 3](../../artificial-intelligence/images/ssg518-m4-search-vs-game.svg)

**Why the answer differs (1 mark).** In a game you can't plan a full path, because you don't control the other player's moves. You choose one move, wait for the reply, then search again.

**Revise:** [[artificial-intelligence/04-adversarial-search/01-games-as-search|Games as Search]], [[artificial-intelligence/02-uninformed-search/01-what-search-is|What Search Is]].

</details>

## Question 3

### (a) Artificial intelligence and agent
<!-- q: open id="0fedec02" marks="12" -->

Define in your own words: artificial intelligence and agent. (12 marks)

<details><summary>Solution</summary>

**Artificial intelligence (AI) is the field of building computer systems that do things we would call intelligent if a person did them (3 marks).**

- **Examples (2 marks):** planning a route, understanding speech, recognising a face.
- **Why we say it this way (1 mark):** nobody can define intelligence exactly, so we judge a system by what it does.

**An agent is anything that senses its environment through sensors and acts on it through actuators (3 marks).**

- **Sensors** take things in, such as a camera or a thermometer. **Actuators** do things, such as wheels or a switch **(1 mark)**.
- **Example (1 mark):** a robot vacuum. Its bump sensor feels a wall, its program decides to turn, and its wheels turn it.

![An agent takes percepts from its environment through sensors, its agent program decides, and actuators send actions back into the environment.](../../artificial-intelligence/images/ai-agent-loop.svg)

**How they join up (1 mark).** AI can be described as building agents that act well: each one picks the action it expects to work best, given what it has sensed.

**Revise:** [[artificial-intelligence/01-foundations/01-what-ai-is|What AI Is]], [[artificial-intelligence/01-foundations/07-agents-and-environments|Agents and Environments]].

</details>

### (b) Weak and strong AI
<!-- q: open id="813901fb" marks="10" -->

Explain the difference between weak and strong AI. (10 marks)

<details><summary>Solution</summary>

**Weak AI, also called narrow AI, does one kind of task well and nothing outside it (2 marks).**

**Strong AI, also called general AI, could do any mental task that a person can (2 marks).** Some writers go further and say that it would really have a mind and understand, not only act as if it does.

**The differences (6 marks, two for each row):**

| | Weak AI | Strong AI |
| --- | --- | --- |
| Range | one kind of task | any task, even a new one |
| Understanding | acts as if it understands | would really understand |
| Does it exist? | yes: chess programs, spam filters, map apps | no, not yet |

**Example:** a chess program can beat the best player in the world, but it can't tell you how to boil yam. A strong AI could learn both.

**Revise:** [[machine-learning/01-foundations-of-ml/01-what-is-ai|What is AI, actually]].

</details>

## Question 4

### (a) Stochastic search
<!-- q: open id="5c292573" marks="12" -->

Explain what a stochastic search technique is, and why it is useful. (12 marks)

<details><summary>Solution</summary>

**A stochastic search technique is a search that uses chance to choose some of its moves (2 marks).** "Stochastic" means random. Run it twice from the same start, and it may take two different paths **(1 mark)**.

**Examples (3 marks):**

1. **Simulated annealing** picks a random neighbour. It always takes a better one, and sometimes takes a worse one. It takes fewer worse ones as time goes on.
2. **Stochastic hill climbing** picks at random among the moves that go up.
3. **Genetic algorithms** keep a group of answers, mix the good ones, and make small random changes.

**Why it is useful (6 marks, two for each):**

1. **It can escape a trap.** Ordinary hill climbing stops on a small peak. A random step down lets the search leave it and find a higher one.
2. **It can handle huge problems.** It tries a sample of the states, not all of them, and keeps only a few in memory.
3. **It needs to know little about the problem.** You only need a way to score an answer and a way to change it a little.

![A landscape of values over states 0 to 12. A climber who starts on the left stops at the local maximum of 6 at state 2, though the highest point is 11 at state 9, with a flat plateau of 4 between them](../../artificial-intelligence/images/hs-landscape.svg)

In the picture, plain hill climbing from the left stops at 6. Only a search that sometimes steps down can cross the low ground to 11.

**The price:** it doesn't promise the best answer, only a good one most of the time.

**Revise:** [[artificial-intelligence/03-heuristic-search/10-simulated-annealing|Simulated Annealing]], [[artificial-intelligence/03-heuristic-search/08-hill-climbing-2|Hill Climbing 2]].

</details>

### (b)(i) Narrow intelligence
<!-- q: open id="33b500cd" marks="5" -->

Write a short note on narrow intelligence. (5 marks)

<details><summary>Solution</summary>

**Narrow intelligence, also called weak AI, is the ability to do one kind of task well and nothing outside it (2 marks).** Examples are a chess program, a spam filter and a map app **(1 mark)**. The chess program can't filter your email, however well it plays **(1 mark)**. Every AI system that exists today is usually counted as narrow. Its opposite is general (strong) AI, which could do any mental task a person can **(1 mark)**.

**Revise:** [[machine-learning/01-foundations-of-ml/01-what-is-ai|What is AI, actually]].

</details>

### (b)(ii) The Turing test
<!-- q: open id="3c62e995" marks="5" -->

Write a short note on the Turing test for machine intelligence. (5 marks)

<details><summary>Solution</summary>

**The Turing test, proposed by Alan Turing in 1950, says a machine is intelligent if a person chatting with it can't tell it from a human (2 marks).** The person types questions and reads the replies, without seeing who is answering **(1 mark)**. To pass, a machine needs language, stored knowledge, reasoning and learning **(1 mark)**. It judges only behaviour, not what goes on inside. So some people say that a machine could pass without understanding anything **(1 mark)**.

**Revise:** [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]].

</details>

## Question 5

### (a) The brute-force search algorithms
<!-- q: open id="24177096" marks="9" -->

Describe the brute-force search algorithms. (9 marks)

<details><summary>Solution</summary>

**A brute-force (blind) search tries states in a fixed order, with no idea of how near the goal is (1 mark).** Two marks for each of these:

1. **Breadth-first search (2 marks).** Visit every node on one level, then go down to the next. It finds the goal with the fewest steps, but needs a lot of memory.
2. **Depth-first search (2 marks).** Follow one branch to the bottom, then back up and try the next. It needs little memory, but may go down an endless branch.
3. **Uniform-cost search (2 marks).** Always visit the node that is cheapest to reach from the start. It finds the cheapest path.
4. **Iterative deepening search (2 marks).** Do depth-first search with a limit of 0, then 1, then 2, until the goal is found. It finds the nearest goal and needs little memory.

![One tree searched three ways for the goal F. Breadth-first visits A, B, C, D, E, F. Depth-first visits A, B, D, E, C, F. Uniform-cost visits A, B, C, F, because the path to F costs 5 while D costs 6 and E costs 7](../../artificial-intelligence/images/ssg518-m2-blind-methods.svg)

Depth-limited search and bidirectional search are brute-force searches too, and can take the place of any of these.

**Revise:** [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]].

</details>

### (b) The steps of a brute-force algorithm
<!-- q: open id="e1f4fcbf" marks="5" -->

Highlight the steps involved in the implementation of a brute-force algorithm. (5 marks)

<details><summary>Solution</summary>

One mark for each step:

1. **First:** make the first possible answer (1 mark).
2. **Valid:** test whether it solves the problem (1 mark).
3. **Output:** if it does, give it as the answer, and stop if one is enough (1 mark).
4. **Next:** if it doesn't, make the next possible answer, in an order that misses none and repeats none (1 mark).
5. **Repeat** steps 2 to 4 until an answer is found or none are left. If none are left, say that there is no answer (1 mark).

**Example:** to open a lock with a 3-digit code, try 000, then 001, then 002, and go on until it opens, or until 999 fails.

![Generate and test for a two-digit number whose digits sum to 10 and multiply to 21, where an exhaustive generator testing every number from 10 upward reaches 37 on test 28 and a smart generator testing only 19, 28 and then 37 reaches it on test 3.](../../artificial-intelligence/images/hs-generate-test.svg)

The picture shows the same steps on another problem. The brute-force way needs 28 tests to reach 37. A smarter way of making answers needs 3.

**Revise:** [[artificial-intelligence/03-heuristic-search/02-generate-and-test|Generate and Test]].

</details>

### (c) Combinatorial explosion and NP-completeness
<!-- q: open id="7ae62e81" marks="8" -->

Discuss the phenomenon of combinatorial explosion and NP-completeness. (8 marks)

<details><summary>Solution</summary>

**Combinatorial explosion is the very fast growth in the number of possible answers as a problem gets a little bigger (2 marks).**

**Example (2 marks).** A driver must visit $n$ towns once each and come back home. Start from home and don't count the same loop driven backwards. Then there are $(n - 1)! \div 2$ different trips. Take a computer that checks a million trips a second:

| Towns, $n$ | Trips | Time to check them all |
| --- | --- | --- |
| 10 | 181,440 | about 0.18 seconds |
| 15 | 43,589,145,600 | about 12 hours |
| 20 | 60,822,550,204,416,000 | about 1,900 years |

A faster computer doesn't save you, because a few more towns eat up the gain.

**A problem is NP-complete if an answer is quick to check, and every other problem of that kind can be turned into it (2 marks).** "Is there a trip shorter than 500 km?" is one. Show me a trip and I can add up its roads quickly. But nobody knows a quick way to find one for every map.

- Nobody has proved that a quick way is impossible, either. If you find one for a single NP-complete problem, you have one for all of them **(1 mark)**.

**How they are linked (1 mark).** For NP-complete problems, every exact method known can explode as the problem grows. So in practice we use heuristics and accept a good answer in place of the best one.

![Combinations with 3 states per variable growing as 3 to the power n for n from 1 to 10, reaching 59,049 combinations at n equals 10, plotted against quadratic growth reaching only 100 at n equals 10 on a logarithmic scale.](../../artificial-intelligence/images/gp-explosion-z3.svg)

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]], [[theory-of-computation/07-complexity-classes|Complexity Classes]].

</details>

## Question 6

Give a brief answer to each of these questions.

### (i) True AI by the Turing test
<!-- q: open id="1b83b5c6" marks="5" -->

According to the Turing test, we would have a true AI if: (complete the statement) (5 marks)

<details><summary>Solution</summary>

**… a person who chats with it in writing can't reliably tell whether they are talking to a machine or to a human (3 marks).**

The person may ask anything, and sees only the typed replies **(1 mark)**. So the test looks at how the machine behaves, not at how it works inside **(1 mark)**.

**Revise:** [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]].

</details>

### (ii) The space needed by backtracking search
<!-- q: open id="e829d225" marks="9" -->

Imagine a backtracking depth-first search. It searches the tree in a depth-first manner, but only generates one child for each node. When it reaches a dead end, it backtracks to the last node that has unchecked children (deleting all lower nodes), generates the next child, and goes down that branch. The tree it is searching has a branching factor of $b$, a maximum depth of $m$, and the first goal node reached is at depth $d$. What is the space complexity of the backtracking depth-first search? (9 marks)

<details><summary>Solution</summary>

**The space complexity is $O(m)$ (3 marks).**

**Why (4 marks):**

1. It makes one child at a time, so it keeps only the nodes on the path it is on now.
2. When it backs up, it deletes the lower nodes, so nothing is left over from old branches.
3. The longest path has the root and $m$ nodes below it, so it keeps at most $m + 1$ nodes. The 1 doesn't matter when $m$ is big.
4. It is $m$, not $d$, because the search may go down a branch of full depth $m$ before it reaches the goal.

**Compare it with ordinary depth-first search (2 marks).** That one makes all $b$ children at once, and keeps the ones it hasn't tried, so it needs $O(bm)$. With $b = 3$ and $m = 3$:

- ordinary: $1 + 3 \times 3 = 10$ nodes;
- backtracking: $1 + 3 = 4$ nodes.

![Nodes in memory with 3 children per node and depth 3: ordinary depth-first search keeps 10, and backtracking keeps only the 4 on its path](../../artificial-intelligence/images/ssg518-m4-backtracking.svg)

**Revise:** [[artificial-intelligence/02-uninformed-search/04-depth-first-search|Depth-First Search]].

</details>

### (iii) Greedy search and local optima
<!-- q: open id="31c90821" marks="8" -->

Why are greedy search algorithms prone to ending in local optima rather than the global optimum of the search space? (8 marks)

<details><summary>Solution</summary>

**A local optimum is a state that is better than all its neighbours. The global optimum is the best state of all (2 marks).**

**Why greedy search gets stuck (4 marks):**

1. It looks only at the next step, and takes the one that looks best now.
2. It never takes a step that makes things worse, even if that step leads somewhere better.
3. It doesn't remember other choices, so it can't go back and try them.
4. So when every neighbour is worse, it stops there, whether or not a better state exists far away.

**Example (1 mark).** You climb a hill in thick fog by always stepping up. You will reach the top of some hill, but it may be a small one.

![A landscape of values over states 0 to 12. A climber who starts on the left stops at the local maximum of 6 at state 2, though the highest point is 11 at state 9, with a flat plateau of 4 between them](../../artificial-intelligence/images/hs-landscape.svg)

**What helps (1 mark).** Start again from random places, or sometimes accept a worse step, as simulated annealing does.

**Revise:** [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

## About this paper

The questions are copied from the 2015/2016 first-semester SSG 503 paper, with typing errors fixed. The paper prints no marks, so the marks for each question, part and step are ours; the 34 and 22 come from the 2014/2015 and 2016/2017 papers. Question 1 asks about "each type of search" without naming them, so the four used here are our choice. In Question 5(b) we take "brute-force algorithm" to mean any method that tries every possible answer. Every number is checked by `scripts/diagrams/ssg518_mocks.py`, which also draws the new pictures. More questions are in the [[artificial-intelligence/question-bank|AI question bank]].
