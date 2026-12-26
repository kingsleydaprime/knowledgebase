# Artificial Intelligence

## What artificial intelligence is

**Artificial intelligence is building computer systems that do things we'd call intelligent if a person did them: finding a route, playing a game, solving a puzzle, making a sensible decision.**

You use it every day without calling it AI. The map app that finds you the fastest way from Lagos to Abuja, the computer opponent in a game of draughts or chess, the program that builds an exam timetable with no clashes: none of these learn from data, and all of them are AI. They work by describing the problem exactly and then searching through the possibilities, smartly enough to find a good answer fast.

That's the side of AI this subject teaches. It's often called **classical AI**: describing problems, searching for solutions, and playing games against an opponent. The other side, where the system learns its rules from examples, is the [[machine-learning/index|Machine Learning]] subject.

## What you'll be able to do

By the end you will be able to:

- say what AI is, how it differs from machine learning, and where it came from;
- describe any agent and the world it works in, and turn a real task into a problem a computer can solve;
- run the main search methods by hand on a map, and say which one to use when;
- use a rule of thumb to make search much faster, and know when it still gives the best answer;
- choose the best move in a two-player game by looking ahead, and skip the parts of the game that can't change the answer;
- solve puzzles defined by rules, such as map colouring and cryptarithmetic, by backtracking.

## Where to start

**Before you start:** nothing beyond school maths. A few lessons use simple sums and the idea of a tree (a diagram that branches). If you've met graphs, queues and stacks in [[dsa/index|Data Structures and Algorithms]], the search lessons will feel familiar, but they explain everything they use.

Read the sections in order. Section 01 sets up the words every later lesson uses. One example runs through the whole subject: a trip from Lagos to Abuja on a small map of seven cities.

### 01. Foundations

0. [[artificial-intelligence/00-introduction|00 — Introduction to Artificial Intelligence]]: what this subject is about, the classical side it covers, its eight sections, and what to have ready before lesson 01.
1. [[artificial-intelligence/01-foundations/01-what-ai-is|01 — What Artificial Intelligence Is]]: the definition, the two words in the name, symbolic versus learned AI, and the areas of the field.
2. [[artificial-intelligence/01-foundations/02-ways-of-knowing|02 — Ways of Knowing: Recall, Calculation and Reasoning]]: the three ways people know things, which one needs intelligence, and data, information and knowledge.
3. [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|03 — The Four Approaches to AI]]: thinking or acting, like a human or rationally; the Turing test; and why we build rational agents.
4. [[artificial-intelligence/01-foundations/04-foundations-of-ai|04 — Foundations of AI]]: the six fields AI borrows from, the thinkers before computers, and AI's pros and cons.
5. [[artificial-intelligence/01-foundations/05-history-of-ai-1|05 — History of AI 1: From Turing to the First AI Winter]]: Turing's machine and his question "can machines think?", Dartmouth naming the field in 1956, the first search programs, and the crash of the 1970s.
6. [[artificial-intelligence/01-foundations/06-history-of-ai-2|06 — History of AI 2: From Expert Systems to Deep Learning]]: expert systems and the second winter, neural nets returning, Deep Blue winning by search, deep learning, and why each new kind of AI replaced the last.
7. [[artificial-intelligence/01-foundations/07-agents-and-environments|07 — Agents and Environments]]: sensors, actuators and the agent loop; describing a task; the kinds of world an agent can live in.
8. [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|08 — Problem Solving in AI]]: the five steps, and the five parts every problem needs, on a Lagos-to-Abuja road map.
9. [[artificial-intelligence/01-foundations/09-types-of-problems-and-techniques|09 — Types of Problems and Techniques]]: problems you can ignore, undo or never undo, and the families of technique that solve them.
10. [[artificial-intelligence/01-foundations/10-combinatorial-explosion|10 — Combinatorial Explosion]]: why the possibilities multiply out of reach, with the game of ayo as the example.
- [[artificial-intelligence/checkpoint-1|Checkpoint 1: Foundations]]: a 1-hour test on everything in section 01.

### 02. Uninformed search

11. [[artificial-intelligence/02-uninformed-search/01-what-search-is|01 — What Search Is]]: search trees, the frontier, and searching forward from the data or backward from the goal.
12. [[artificial-intelligence/02-uninformed-search/02-measuring-a-search-method|02 — Measuring a Search Method]]: the four questions for judging any search, and why the tree grows so fast.
13. [[artificial-intelligence/02-uninformed-search/03-breadth-first-search|03 — Breadth-First Search]]: level by level with a queue; finds the fewest steps but uses a lot of memory.
14. [[artificial-intelligence/02-uninformed-search/04-depth-first-search|04 — Depth-First Search]]: one path as deep as it goes, then back up; tiny memory, no guarantees.
15. [[artificial-intelligence/02-uninformed-search/05-depth-limited-search|05 — Depth-Limited Search]]: depth-first with a maximum depth, and its two ways of failing.
16. [[artificial-intelligence/02-uninformed-search/06-iterative-deepening-search|06 — Iterative Deepening Search]]: deeper and deeper limits; the best of breadth-first and depth-first.
17. [[artificial-intelligence/02-uninformed-search/07-uniform-cost-search-1|07 — Uniform-Cost Search 1: The Cheapest Path First]]: always extend the cheapest path, traced on a small example graph.
18. [[artificial-intelligence/02-uninformed-search/08-uniform-cost-search-2|08 — Uniform-Cost Search 2: The Road Trip and When to Stop]]: the 790 km route, and why the goal test waits.
19. [[artificial-intelligence/02-uninformed-search/09-bidirectional-search|09 — Bidirectional Search]]: search from both ends and meet in the middle.
20. [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|10 — Comparing Uninformed Search Methods]]: all six side by side, and how to choose.
21. [[artificial-intelligence/02-uninformed-search/11-river-crossing-puzzles|11 — River-Crossing Puzzles: Formulating and Solving with Search]]: the goat, yam and lion, and the missionaries and cannibals, solved with breadth-first search.
22. [[artificial-intelligence/02-uninformed-search/12-water-jugs-and-tower-of-hanoi|12 — Puzzles as Search: Water Jugs and the Tower of Hanoi]]: measuring water with unmarked jugs, and moving a tower of discs; when there is no answer, and why Hanoi takes 2ⁿ − 1 moves.
- [[artificial-intelligence/checkpoint-2|Checkpoint 2: Uninformed Search]]: a 1-hour test on everything in sections 01 and 02.

### 03. Heuristic search

23. [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|01 — Heuristics and Heuristic Search]]: what a heuristic is, straight-line distance, and trading guarantees for speed.
24. [[artificial-intelligence/03-heuristic-search/02-generate-and-test|02 — Generate and Test]]: guess, check, guess again, and why a smart generator matters.
25. [[artificial-intelligence/03-heuristic-search/03-greedy-best-first-search|03 — Greedy Best-First Search]]: always head for whatever looks closest; fast but not optimal.
26. [[artificial-intelligence/03-heuristic-search/04-a-star-search-1|04 — A\* Search 1: Cost So Far Plus Estimate to Go]]: the method that adds both, traced on a small example graph.
27. [[artificial-intelligence/03-heuristic-search/05-a-star-search-2|05 — A\* Search 2: The Road Trip and When A\* Is Optimal]]: the 790 km route, and the rule that makes A\* trustworthy.
28. [[artificial-intelligence/03-heuristic-search/06-heuristics-for-the-8-puzzle|06 — Heuristics for the 8-Puzzle]]: inventing good estimates for a puzzle, and how much a better one saves.
29. [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|07 — Hill Climbing 1: Climbing to the Nearest Peak]]: always step uphill, and the three places it gets stuck.
30. [[artificial-intelligence/03-heuristic-search/08-hill-climbing-2|08 — Hill Climbing 2: Shoulders and the Three Types]]: the other regions of the landscape, and simple, steepest-ascent and stochastic hill climbing.
31. [[artificial-intelligence/03-heuristic-search/09-beam-search|09 — Beam Search]]: keep only the few most promising states at each level.
32. [[artificial-intelligence/03-heuristic-search/10-simulated-annealing|10 — Simulated Annealing]]: sometimes step downhill on purpose, less and less as things cool.
33. [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|11 — Genetic Algorithms]]: evolve a population of solutions, and how to choose among this section's methods.
34. [[artificial-intelligence/03-heuristic-search/12-genetic-algorithms-by-hand|12 — Genetic Algorithms by Hand]]: decoding, fitness for minimising, the roulette wheel, crossover, mutation and elitism on paper.

- [[artificial-intelligence/checkpoint-3|Checkpoint 3: Heuristic Search]]: a 1-hour test on everything in sections 01 to 03.

### 04. Adversarial search

35. [[artificial-intelligence/04-adversarial-search/01-games-as-search|01 — Games as Search]]: what changes when someone is playing against you, and how big game trees get.
36. [[artificial-intelligence/04-adversarial-search/02-minimax-1|02 — Minimax 1: Choosing the Best Move]]: pick the move whose worst case is best, worked on the class-notes tree.
37. [[artificial-intelligence/04-adversarial-search/03-nim|03 — Nim: Solving a Whole Game with Minimax]]: a small game solved to the end, and who wins with perfect play.
38. [[artificial-intelligence/04-adversarial-search/04-minimax-2|04 — Minimax 2: Cost, Cut-offs and Evaluation Functions]]: solving tic-tac-toe, and estimating positions when the tree is too big.
39. [[artificial-intelligence/04-adversarial-search/05-alpha-beta-pruning-1|05 — Alpha-Beta Pruning 1: Skipping What Can't Matter]]: alpha, beta and the pruning rule, traced step by step.
40. [[artificial-intelligence/04-adversarial-search/06-alpha-beta-pruning-2|06 — Alpha-Beta Pruning 2: Move Ordering and How Much It Saves]]: why the order of moves decides the saving, and searching twice as deep.

### 05. Constraint satisfaction

41. [[artificial-intelligence/05-constraint-satisfaction/01-constraint-satisfaction-problems|01 — Constraint Satisfaction Problems]]: variables, domains and constraints; backtracking, and crossing values off ahead of time.
42. [[artificial-intelligence/05-constraint-satisfaction/02-cryptarithmetic-1|02 — Cryptarithmetic 1: The Rules and a Worked Sum]]: sums in letters, solved column by column.
43. [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|03 — Cryptarithmetic 2: The Exam Puzzles and the Search Tree]]: the two puzzles the past papers set, and how to draw the search tree.

### 06. Logic and knowledge

44. [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|01 — Representing Knowledge]]: ways to write down what a program knows: rules, frames, semantic nets and logic.
45. [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|02 — The Case for Logic]]: why logic is a good language for knowledge.
46. [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|03 — Reasoning with Knowledge]]: inference: getting new facts from known ones.
47. [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|04 — Logic Programming]]: programs written as facts and rules, run by search.
48. [[artificial-intelligence/06-logic-and-knowledge/05-prolog|05 — Prolog]]: writing and running logic programs in Prolog.
49. [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|06 — AI Applications of Logic Programming]]: where logic programs are used in AI.
50. [[artificial-intelligence/06-logic-and-knowledge/07-lisp|07 — Lisp]]: the list-processing language of classical AI.
51. [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|08 — Implementing Expert Systems]]: building a rule-based expert system: knowledge base, inference engine, explanation.

### 07. Planning

52. [[artificial-intelligence/07-planning/01-planning|01 — Planning]]: states, actions and goals, and searching for a plan.

### 08. Reasoning under uncertainty

53. [[artificial-intelligence/08-reasoning-under-uncertainty/01-reasoning-under-uncertainty|01 — Reasoning Under Uncertainty]]: why rules need degrees of belief, and the main ways to represent them.
54. [[artificial-intelligence/08-reasoning-under-uncertainty/02-certainty-factors|02 — Certainty Factors]]: the MYCIN way of combining evidence in an expert system.
55. [[artificial-intelligence/08-reasoning-under-uncertainty/03-fuzzy-sets|03 — Fuzzy Sets]]: membership by degree, fuzzy rules and fuzzy inference.

### Coming later

Everything SSG 518 covers in this subject is now written, plus the SSG 503 topics its exams still ask. The subject will grow into the rest of classical AI: more constraint satisfaction, inference and reasoning under uncertainty. Sections 06 (logic and knowledge, with expert systems) and 07 (planning) are planned from the SSG 524 outline; their lessons show as Coming soon until they are written.

## Test yourself

Besides the quiz at the end of every lesson, the subject has two ways to test yourself:

- [[artificial-intelligence/question-bank|AI question bank]]: extra practice questions for every section, each solved step by step, including the ones that keep coming back in the older SSG 503 papers. Try a section's questions when you finish it.
- **Checkpoint exams**: 1-hour papers after sections 01, 02 and 03, each covering everything so far. All three are ready, and each sits in the lesson list above at the end of its section: [[artificial-intelligence/checkpoint-1|Checkpoint 1: Foundations]], [[artificial-intelligence/checkpoint-2|Checkpoint 2: Uninformed Search]] and [[artificial-intelligence/checkpoint-3|Checkpoint 3: Heuristic Search]].

The mock exams (five real papers, from 2025/26, 2019/20, 2016/17, 2015/16 and 2014/15, and three of ours in the real exam's format) are on the course page, [[old-unilag-systems-engineering/500l/ssg-518-artificial-intelligence-ii|SSG 518 Artificial Intelligence II]], because they follow that course's papers. Six more of ours are on two other course pages: 3 for [[old-unilag-systems-engineering/500l/ssg-524-automated-reasoning|SSG 524 Automated Reasoning]] (logic, Prolog, Lisp and planning) and 3 for [[unilag-ccmas-systems-engineering/500l/ssg-518-machine-learning-and-ai|SSG 518 Machine Learning and AI]].

## SSG 518 week by week

The University of Lagos SSG 518 course (Artificial Intelligence II) is spread across three subjects. Here's where each week lives:

1. **Week 1, introduction to search methods**: [[artificial-intelligence/02-uninformed-search/index|Uninformed Search]] and [[artificial-intelligence/03-heuristic-search/index|Heuristic Search]].
2. **Week 2, self-organising systems**: [[machine-learning/11-other-architectures/04-self-organising-systems-1|Self-Organising Systems 1]], [[machine-learning/11-other-architectures/05-self-organising-systems-2|Self-Organising Systems 2]] and [[machine-learning/11-other-architectures/06-self-organising-systems-3|Self-Organising Systems 3]].
3. **Week 3, information theory**: the [[information-theory/index|Information Theory]] subject, especially [[information-theory/02-entropy-joint-conditional-and-mutual|Entropy, Joint, Conditional and Mutual Information]].
4. **Week 4, rational decision making**: [[machine-learning/11-other-architectures/07-rational-decision-making-1|Rational Decision Making 1]], [[machine-learning/11-other-architectures/08-rational-decision-making-2|Rational Decision Making 2]] and [[machine-learning/11-other-architectures/09-rational-decision-making-3|Rational Decision Making 3]].
5. **Weeks 5–6, pattern recognition**: [[machine-learning/06-classical-ml/32-pattern-recognition-1|Pattern Recognition 1]], [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]] and [[machine-learning/06-classical-ml/34-pattern-recognition-3|Pattern Recognition 3]]. **Weeks 8–9, parametric and non-parametric classifiers**: [[machine-learning/06-classical-ml/35-parametric-and-non-parametric-classifiers-1|Parametric and Non-Parametric Classifiers 1]], [[machine-learning/06-classical-ml/36-parametric-and-non-parametric-classifiers-2|Parametric and Non-Parametric Classifiers 2]], [[machine-learning/06-classical-ml/37-parametric-and-non-parametric-classifiers-3|Parametric and Non-Parametric Classifiers 3]] and [[machine-learning/06-classical-ml/38-parametric-and-non-parametric-classifiers-4|Parametric and Non-Parametric Classifiers 4]]. All seven are in the Machine Learning subject, after its other classifier lessons.
6. **Week 10, problem solving**: [[artificial-intelligence/01-foundations/08-problem-solving-in-ai|Problem Solving in AI]] and [[artificial-intelligence/01-foundations/09-types-of-problems-and-techniques|Types of Problems and Techniques]]. They come first here, because search depends on them.
7. **Weeks 11–13, minimax, alpha-beta and heuristic approaches to state space search**: [[artificial-intelligence/03-heuristic-search/index|Heuristic Search]] for the heuristic approaches, and [[artificial-intelligence/04-adversarial-search/index|Adversarial Search]] for minimax and alpha-beta.

## Related

- [[machine-learning/index|Machine Learning]]: the learning side of AI.
- [[ai-engineering/index|AI Engineering]]: building products on top of today's large language models.
- [[dsa/index|Data Structures and Algorithms]]: graphs, queues, stacks and priority queues, the data structures search is built from.
- [[information-theory/index|Information Theory]]: measuring information and uncertainty, week 3 of SSG 518.

## About this course

**Level:** third/fourth-year undergraduate. Built from the author's University of Lagos materials for **SSG 518 (Artificial Intelligence II)**: the Module 1 slides (*Introduction/History*, following Ben Coppin's *Artificial Intelligence Illuminated*), the *Introduction to Search Methods in AI* slides, and the author's handwritten class notes for 2025/26. The SSG 503 (Artificial Intelligence) notes will feed the later classical-AI sections.

**Order:** the lessons follow a learning order, not the lecture order. Problem solving (week 10) comes before search (week 1), because search uses its terms.

**How it is checked:** every path cost and search result in the lessons is computed and asserted before any picture is drawn: `scripts/diagrams/artificial_intelligence.py` (the map and section 01) `scripts/diagrams/ai_search.py` (section 02, which implements all six uninformed methods) `scripts/diagrams/ai_heuristic.py` (section 03: greedy search, A\*, beam search, hill climbing, annealing, a genetic algorithm and an 8-puzzle solver) and `scripts/diagrams/ai_games.py` (section 04: minimax, alpha-beta and a tic-tac-toe solver). Every quiz answer with a number is asserted too. The Python examples in the lessons were run and their printed output is copied exactly. Run it from the vault root. The Nigeria map's distances are rounded road distances chosen for hand tracing, not survey figures.

**Trace conventions:** neighbours are tried in alphabetical order; breadth-first search tests for the goal when a node is generated, uniform-cost search when it is taken off the frontier; depth-limited search skips states already on the current path.

**Judgement calls worth knowing:**

1. The class notes' "translation model" is taught as the standard **transition model**.
2. The class notes list game playing as a recoverable problem; lesson 01-09 classifies chess as irrecoverable, the standard view, and explains why.
3. The A\* example graph is read from the edge labels on the *Introduction to Search* slide; taking B–C as the cost-1 edge reproduces every number in the slide's comparison table.
4. The class notes' minimax step 4 names the minimising player at the root; lesson 04-02 corrects this to the maximising player, as in the notes' own example.
5. The straight-line distances to Abuja are rounded and chosen to be admissible and consistent on the lesson map; the script checks both.
6. Two dates from the Module 1 slides are corrected in lesson 01-05 (History of AI 1): *Perceptrons* is from 1969, and the 1966 US funding cut followed the ALPAC report.

**Status:** sections 01–04 (31 lessons) written 2026-11-25, covering all of SSG 518's AI topics; the 2025/26 SSG 518 paper as Mock Exam 1, the 2019/20 and 2016/17 SSG 503 papers as Mock Exams 2 and 3, and the AI question bank, starting with the SSG 503 questions from six older papers, added 2026-11-26 and checked by `scripts/diagrams/ai_question_bank.py`. The wider classical-AI sections, using the SSG 503 notes, come later.
