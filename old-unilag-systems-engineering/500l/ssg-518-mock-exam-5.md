---
id: b230ade1-f53a-4d35-be7a-0c8204316f85
kind: exam
minutes: 180
choose: 4
---

# SSG 518 Mock Exam 5: The 2014/2015 SSG 503 Paper

This is the real 2014/2015 first-semester SSG 503 (Artificial Intelligence) exam, set out as a timed paper. SSG 503 covered the same topics as SSG 518 does now. Take it after Mock 4. Sit it closed book, on paper, with a calculator and a ruler, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Question 1 carries 34 marks and the others 22 each, so the paper is out of 100 marks. Time allowed: **3 hours**: about 60 minutes for Question 1 and 40 minutes for each of the others. The app counts your best four questions, so make sure Question 1 is one of them. The paper prints only the total for each question, so the marks for each part are ours. Worked answers open after you submit; mark your answers against them honestly, step by step.

## Question 1

### (a) Defining intelligence and AI
<!-- q: open id="f3c8093f" marks="10" -->

Despite the difficulty in defining intelligence, computer scientists, cognitive scientists and engineers still have a great need to define artificial intelligence (AI). Explain how this problem is solved to facilitate a working definition for AI. Hence or otherwise, provide practical definitions for intelligence and artificial intelligence. (10 marks)

<details><summary>Solution</summary>

**The problem (2 marks).** Nobody has one exact definition of intelligence that everyone accepts. We can't see it or measure it directly, as we can a length.

**How it is solved (4 marks):**

1. We can't define intelligence exactly, but we can **recognise** it when we see it.
2. What we recognise is **behaviour**: what a person does with what they know.
3. So we define intelligence by **intelligent behaviour**, not by what goes on inside the head.
4. We then judge a machine the same way, by what it does. The Turing test is one example: if you can't tell the machine's replies from a person's, it passes.

This is called a working definition. It isn't perfect, but it is clear enough to build and test systems with.

**Intelligence is the ability to acquire knowledge and use it to solve problems and act well in new situations (2 marks).**

**Artificial intelligence is the field of building computer systems that do things we would call intelligent if a person did them (2 marks).** Planning a route and understanding speech are examples.

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]], [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]].

</details>

### (b)(i) The three ways of knowing
<!-- q: open id="6ccc1de6" marks="6" -->

Humans can answer the question "How do you know?" in three primary ways. Enumerate the three primary ways, explaining which among them demands intelligence. (6 marks)

<details><summary>Solution</summary>

1. **Recall (1 mark)** is knowing by remembering. "What is your mother's name?"
2. **Calculation (1 mark)** is knowing by working it out with a fixed method. "What is 37 times 12?"
3. **Reasoning (1 mark)** is knowing by drawing a new conclusion from what you already know. "The road is flooded and the bus is full. How will you get to the wedding?"

**Reasoning is the one that demands intelligence (1 mark).** A database can recall better than we can, and a calculator can calculate faster **(1 mark)**. But both do only what somebody planned for. Reasoning handles a case that nobody prepared you for **(1 mark)**.

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (b)(ii) Knowing, deciding and acting
<!-- q: open id="c06d15cf" marks="7" -->

Humans know things in three primary ways. Relate these three primary ways of knowing to the ways humans interact with their environment to make decisions and take actions. (7 marks)

<details><summary>Solution</summary>

**We need to know so that we can decide, and we decide so that we can act (1 mark).** It happens in a loop:

1. **Sensing (1 mark).** Your eyes, ears and other senses pick up something from the environment: light, sound, heat.
2. **Perception (1 mark).** You make sense of it: that light is a red traffic lamp.
3. **Knowing (2 marks).** You use one or more of the three ways. **Recall:** red means stop. **Calculation:** at this speed, I need 20 metres to stop. **Reasoning:** the lamp has been red for ten minutes and nobody is crossing, so it must be broken.
4. **Decision and action (1 mark).** You choose what to do, and do it: slow down, look both ways, then go.

**Then it starts again (1 mark).** Your action changes the environment, so you sense something new.

![How a person turns the environment into action: sensing, then perception, then knowing by recall, calculation or reasoning, then a decision and an action.](../../artificial-intelligence/images/gp-knowing-loop.svg)

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (b)(iii) The data-knowledge continuum
<!-- q: open id="25187d60" marks="6" -->

Humans use three primary ways of knowing to interact with their environment, make decisions and take actions. Explain this relationship in the light of the data-knowledge continuum. (6 marks)

<details><summary>Solution</summary>

**The data-knowledge continuum is a line that runs from raw data, through information, to knowledge (1 mark).** "Continuum" means that one grows into the next, with no sharp break.

![The data to knowledge continuum: data, raw facts and figures, becomes information when processed and organised, and information becomes knowledge when it comes with rules for applying it.](../../artificial-intelligence/images/gp-data-knowledge.svg)

Follow one case along the line:

| Step | What it is | Example | Way of knowing |
| --- | --- | --- | --- |
| Data | raw facts and figures | the thermometer reads 39 °C | recall brings it back **(1 mark)** |
| Information | data that has been worked on | that is 2 °C above normal, a high fever | calculation makes it **(1 mark)** |
| Knowledge | information with rules for using it | a high fever here may be malaria, so test for it | reasoning uses it **(1 mark)** |

**The link to the environment (2 marks).** Sensing gives us data. Perception and calculation turn it into information. Reasoning turns that into knowledge we can act on. The further along the line you go, the more intelligence it takes.

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

### (c) Knowing and understanding
<!-- q: open id="ee28dc67" marks="5" -->

Explain the difference between knowing and understanding. (5 marks)

<details><summary>Solution</summary>

**Knowing is having a fact or a method in your mind (1 mark). Understanding is seeing why it is true and how it connects to other things (1 mark).**

| | Knowing | Understanding |
| --- | --- | --- |
| Answers | "what?" and "how?" | "why?" |
| Comes from | recall or calculation | reasoning |
| In a new case | often fails | still works |

One mark for the difference in where they come from **(1 mark)**, and one for what happens in a new case **(1 mark)**.

**Example (1 mark).** A pupil knows that the area of a rectangle is length times width, because the teacher said so. A pupil who understands it can see the rows of small squares, and can work out the area of an L-shaped room that nobody has shown them.

A computer can store every fact in a library, so it knows a lot. That doesn't mean it understands any of it.

**Revise:** [[artificial-intelligence/01-foundations/02-ways-of-knowing|Ways of Knowing]].

</details>

## Question 2

### (a) Combinatorial explosion
<!-- q: open id="23a5140e" marks="11" -->

Describe the phenomenon of combinatorial explosion and explain its relevance to algorithms for problems that require intelligence. (11 marks)

<details><summary>Solution</summary>

**Combinatorial explosion is the very fast growth in the number of possible answers as a problem gets a little bigger (2 marks).**

**The formula (1 mark).** With $z$ choices for each of $n$ things, there are $z^n$ possible answers. A search tree with $b$ children per node has $b^d$ nodes at depth $d$.

**Example (3 marks).** A code has $n$ digits, with 10 choices for each, so there are $10^n$ codes. Take a computer that tries a million codes a second:

| Digits, $n$ | Codes | Time to try them all |
| --- | --- | --- |
| 4 | 10,000 | about 0.01 seconds |
| 8 | 100,000,000 | about 100 seconds |
| 12 | 1,000,000,000,000 | about 12 days |
| 16 | 10,000,000,000,000,000 | about 320 years |

Each new digit makes the work 10 times bigger. So a computer that is 10 times faster gives you only one more digit in the same time.

![Combinations with 3 states per variable growing as 3 to the power n for n from 1 to 10, reaching 59,049 combinations at n equals 10, plotted against quadratic growth reaching only 100 at n equals 10 on a logarithmic scale.](../../artificial-intelligence/images/gp-explosion-z3.svg)

**Why it matters for problems that need intelligence (5 marks):**

1. These problems, such as playing chess or planning a timetable, have no formula. We have to search through the possible answers.
2. The number of answers explodes, so trying them all works only for tiny cases.
3. A faster computer doesn't fix it.
4. So the algorithm must use knowledge to skip most of the answers. A rule of thumb that does this is called a heuristic.
5. People do the same. A chess player looks at a few good moves, not at every move.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### (b) When search doesn't work
<!-- q: open id="d5c26b06" marks="11" -->

Certain problems yield to closed-form algebraic solutions while another set are solved by numerical methods. However, problems that demand intelligence usually depend on search. Explain why search may not always work and what is usually done to make the search approach viable. (11 marks)

<details><summary>Solution</summary>

**The three kinds of problem (3 marks, one for each):**

| How it is solved | What that means | Example |
| --- | --- | --- |
| Closed form | a formula gives the exact answer | $x^2 - 5x + 6 = 0$ |
| Numerical method | repeat a calculation until the answer is close enough | $x = \cos x$ |
| Search | try possible answers until one works | the best next move in chess |

**Why search may not always work (4 marks):**

1. **There are too many states.** The number explodes, so the search runs out of time.
2. **It runs out of memory.** Breadth-first search, for example, must store every waiting node.
3. **It may never end.** Depth-first search can go down an endless branch.
4. **It may stop at a poor answer.** Hill climbing can stop on a small peak.

**What is done to make it work (4 marks):**

1. **Use a heuristic,** to try the most promising states first.
2. **Prune:** cut off branches that can't change the answer, as alpha-beta pruning does.
3. **Set the problem up well,** leaving out details that don't matter, so there are fewer states.
4. **Accept a good answer** in place of the best one, or stop at a depth limit.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]], [[artificial-intelligence/03-heuristic-search/01-heuristics-and-heuristic-search|Heuristics and Heuristic Search]].

</details>

## Question 3

### (a) Three brute-force searches
<!-- q: open id="6f9f899f" marks="10" -->

Describe three brute-force search algorithms. (10 marks)

<details><summary>Solution</summary>

**A brute-force (blind) search tries states in a fixed order, with no idea of how near the goal is (1 mark).**

1. **Breadth-first search (3 marks).** Visit every node on one level, then go down to the next. The waiting nodes stand in a queue: first in, first out. It finds the goal with the fewest steps, but needs a lot of memory, about $b^d$ nodes.
2. **Depth-first search (3 marks).** Follow one branch to the bottom, then back up and try the next. The waiting nodes are in a stack: last in, first out. It needs little memory, about $bm$ nodes, but may never end, and may miss the best path.
3. **Uniform-cost search (3 marks).** Always visit the node that is cheapest to reach from the start. The waiting nodes are in a priority queue, cheapest first. It finds the cheapest path if every step costs something, but needs a lot of memory.

Here $b$ is the number of children of each node, $d$ is the depth of the nearest goal and $m$ is the greatest depth.

![One tree searched three ways for the goal F. Breadth-first visits A, B, C, D, E, F. Depth-first visits A, B, D, E, C, F. Uniform-cost visits A, B, C, F, because the path to F costs 5 while D costs 6 and E costs 7](../../artificial-intelligence/images/ssg518-m2-blind-methods.svg)

You may give iterative deepening, depth-limited or bidirectional search in place of any of these.

**Revise:** [[artificial-intelligence/02-uninformed-search/10-comparing-uninformed-search|Comparing Uninformed Search Methods]].

</details>

### (b) A search tree for `RED + ROE = DEER`
<!-- q: sketch id="2f558e3b" marks="12" -->

Without necessarily solving the problem, draw a search tree for the solution of the following cryptarithmetic problem: (12 marks)

```
    R E D
  + R O E
  -------
  D E E R
```

<details><summary>Solution</summary>

**What to branch on (2 marks).** Work one column at a time, from the right. What we don't know in each column is whether it gives a carry. A carry can only be 0 or 1, so each level splits in two: **no carry** and **carry**. A branch dies when its column can't be true. Call the carries out of the columns $c_1$, $c_2$ and $c_3$.

![The search tree for `RED` plus `ROE` equals `DEER`, branching on the carry out of each column: D is 1; the units column with a carry fails because R would be 0; with no carry R is E plus 1; the tens column with a carry fails because O would be 10; with no carry O is 0; the hundreds column then gives E equals 8 and R equals 9.](../../artificial-intelligence/images/gp-red-roe-tree.svg)

**The root (2 marks).** Write the whole puzzle here. `DEER` is one digit longer than the numbers added, so its first letter is the last carry: **D = 1**, and $c_3 = 1$.

**Level 1, the units (3 marks).** The column says $D + E = R + 10c_1$, so $1 + E = R + 10c_1$.

- **Carry, $c_1 = 1$:** only E = 9 can give a carry, and then R = 0. But `RED` can't start with 0. This branch is dead.
- **No carry, $c_1 = 0$:** R = E + 1. Go on.

**Level 2, the tens (3 marks).** With $c_1 = 0$, the column says $E + O = E + 10c_2$, so $O = 10c_2$.

- **Carry, $c_2 = 1$:** O = 10, which is not a digit. This branch is dead.
- **No carry, $c_2 = 0$:** O = 0. Go on.

**Level 3, the hundreds (2 marks).** With $c_2 = 0$ and $c_3 = 1$, the column says $R + R = E + 10$. The tree can stop here, because the question doesn't ask for the answer.

**To check your tree,** put in $R = E + 1$ from level 1:

$$\begin{aligned}
R + R &= E + 10 &&\text{put } E + 1 \text{ in place of } R \\
E + 1 + E + 1 &= E + 10 &&\text{add the like terms on the left} \\
2E + 2 &= E + 10 &&\text{subtract } E \text{ from both sides} \\
E + 2 &= 10 &&\text{subtract 2 from both sides} \\
E &= 8
\end{aligned}$$

So R = 9, and 981 + 908 = 1889.

**What to check in your drawing:**

- The puzzle and D = 1 are in the root.
- Each level is labelled with its column, and each branch says "carry" or "no carry".
- Each box has the column's equation and what it gives.
- The two dead branches are crossed out, each with its reason.

**Revise:** [[artificial-intelligence/05-constraint-satisfaction/03-cryptarithmetic-2|Cryptarithmetic 2]].

</details>

## Question 4

### (a) The worst case of Mancala
<!-- q: open id="46a27e0c" marks="14" -->

Derive the worst-case time complexity for the African game Mancala (Ayo, Awari etc.). Explain why it may be necessary to consider the worst case. (14 marks)

<details><summary>Solution</summary>

**Step 1: the choices at each turn (3 marks).** Each player has 6 holes, and a move is choosing one of them to sow from. So there are at most 6 moves. The branching factor is $b = 6$ in the worst case.

**Step 2: count the positions (5 marks).** Look $m$ moves ahead. There is 1 position now, at most 6 after one move, $6 \times 6 = 6^2$ after two, and $6^m$ after $m$ moves. Let $N$ be all of them together.

$$\begin{aligned}
N &= 1 + 6 + 6^2 + \dots + 6^m &&\text{multiply both sides by 6} \\
6N &= 6 + 6^2 + 6^3 + \dots + 6^{m+1} &&\text{subtract the first line from this one} \\
5N &= 6^{m+1} - 1 &&\text{divide both sides by 5} \\
N &= \frac{6^{m+1} - 1}{5}
\end{aligned}$$

Check with $m = 2$: $(216 - 1) \div 5 = 43$, and $1 + 6 + 36 = 43$.

**Step 3: the time (2 marks).** The program does a fixed amount of work at each position. For a big $m$, $N$ is about $1.2 \times 6^m$. The 1.2 never changes, so we drop it:

$$\text{worst-case time} = O(6^m)$$

At 10 moves ahead there are already $6^{10} = 60{,}466{,}176$ last positions to score.

**Why the worst case may be needed (4 marks):**

1. **It is a promise.** The program will never take longer than this, whatever the position.
2. **There is a time limit.** A game program must answer in a fixed time on every turn.
3. **Hard positions matter most.** The ones with all 6 moves open often decide the game.
4. **The average is hard to know.** You would need to know how often each position comes up.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

### (b) The empty-holes heuristic
<!-- q: open id="1e4fd9af" marks="8" -->

A common heuristic used in Mancala is to avoid a stage with contiguous empty holes. Explain how this heuristic reduces the search space of the game. (8 marks)

<details><summary>Solution</summary>

**A heuristic is a rule of thumb that usually helps, but isn't always right (1 mark).** "Contiguous" means side by side.

**What the rule says (1 mark).** Don't make a move that leaves empty holes next to each other on your side, because they make it easy for the other player to capture your seeds.

**How it cuts the search (3 marks):**

1. Before the program looks deeper, it checks each move against the rule.
2. A move that breaks the rule is dropped.
3. Everything below that move is dropped too: every reply, every answer to that reply, and so on.

**How much it saves (2 marks).** Say the rule drops 2 of the 6 moves on a typical turn, so 4 are left. Looking 10 moves ahead:

| Moves tried each turn | Last positions |
| --- | --- |
| 6 | $6^{10}$ = 60,466,176 |
| 4 | $4^{10}$ = 1,048,576 |

That is about 58 times fewer.

![Mancala worst-case leaf positions counted as 6 to the power m for m moves ahead: 6, 36, 1,296, 60,466,176 at 10 moves ahead and 3,656,158,440,062,976 at 20 moves ahead, beside a pruned tree with branching factor 4 giving 1,048,576 leaf positions at 10 moves ahead.](../../artificial-intelligence/images/gp-mancala-tree.svg)

**The price (1 mark).** A rule of thumb can be wrong. Now and then the best move does leave empty holes side by side, and the program will miss it.

**Revise:** [[artificial-intelligence/01-foundations/10-combinatorial-explosion|Combinatorial Explosion]].

</details>

## Question 5

### (a) Hill climbing
<!-- q: open id="1ea9bd08" marks="4" -->

Write a short note on hill climbing. (4 marks)

<details><summary>Solution</summary>

**Hill climbing moves from the current state to its best neighbour, again and again, until no neighbour is better (2 marks).** It keeps only one state, so it is fast and uses very little memory **(1 mark)**. But it never steps down, so it can stop below the best answer: on a foothill, a plateau or a ridge **(1 mark)**.

![A landscape of values over states 0 to 12. A climber who starts on the left stops at the local maximum of 6 at state 2, though the highest point is 11 at state 9, with a flat plateau of 4 between them](../../artificial-intelligence/images/hs-landscape.svg)

**Revise:** [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

### (b) Foothills
<!-- q: open id="54e3b011" marks="3" -->

Write a short note on foothills. (3 marks)

<details><summary>Solution</summary>

**A foothill, also called a local maximum, is a small peak: every neighbour is lower, but a higher peak exists somewhere else (1 mark).** Hill climbing stops there and takes it for the top **(1 mark)**. A common cure is to start again from random places and keep the best result **(1 mark)**.

![A landscape of values over states 0 to 12, with a foothill of height 6 at state 2 and the highest peak of 11 at state 9](../../artificial-intelligence/images/hs-landscape.svg)

In the picture, state 2 is a foothill. Its height is 6, but the real top is 11.

**Revise:** [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

### (c) Plateaus
<!-- q: open id="68ff6e84" marks="3" -->

Write a short note on plateaus. (3 marks)

<details><summary>Solution</summary>

**A plateau is flat ground: the neighbours all have the same value as the current state (1 mark).** No step looks better than another, so hill climbing doesn't know which way to go, and stops or wanders **(1 mark)**. A cure is to allow a few sideways steps, or one big jump, to get off the flat part **(1 mark)**.

![A landscape of values over states 0 to 12, with a flat plateau of height 4 from state 4 to state 6](../../artificial-intelligence/images/hs-landscape.svg)

In the picture, states 4 to 6 are a plateau. All of them have the value 4.

**Revise:** [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

### (d) Ridges
<!-- q: open id="7fa01c5d" marks="3" -->

Write a short note on ridges. (3 marks)

<details><summary>Solution</summary>

**A ridge is a narrow strip of high ground that rises in a direction you aren't allowed to step in (1 mark).** Every single step goes down the side, so hill climbing stops, though the ridge itself goes on rising **(1 mark)**. A cure is to allow more kinds of move, or two steps at a time **(1 mark)**.

![A grid of heights with a ridge along the diagonal: 10, 12, 14, 16, 18. From 14 the four allowed steps lead to 12, 12, 10 and 10, though 16 is one diagonal step away](../../artificial-intelligence/images/ssg518-m5-ridge.svg)

In the picture you may step up, down, left or right. From 14, all four steps go down, but 16 is just across the corner.

**Revise:** [[artificial-intelligence/03-heuristic-search/07-hill-climbing-1|Hill Climbing 1]].

</details>

### (e) Beam search
<!-- q: open id="3d33884c" marks="3" -->

Write a short note on beam search. (3 marks)

<details><summary>Solution</summary>

**Beam search goes down level by level, like breadth-first search, but keeps only the best $k$ states on each level (1 mark).** The number $k$ is called the beam width, and a heuristic decides which states are best. It needs little memory, because it never holds many states **(1 mark)**. But it may throw away the state that leads to the best answer, or to the only one **(1 mark)**.

![Beam search with beam width 2 keeping Benin at heuristic 370 and Ibadan at 450 at level 1, keeping Lokoja at 165 and Ilorin at 300 at level 2 while dropping Akure at 360, and then keeping Abuja the goal at 0, giving the 830 km route.](../../artificial-intelligence/images/hs-beam-levels.svg)

**Revise:** [[artificial-intelligence/03-heuristic-search/09-beam-search|Beam Search]].

</details>

### (f) Window search
<!-- q: open id="4f1c8d25" marks="3" -->

Write a short note on window search. (3 marks)

<details><summary>Solution</summary>

**Window search is alpha-beta search that starts with a guess: it looks only for a value inside a small range, called the window (1 mark).** A small window cuts off more branches, so the search is faster **(1 mark)**. If the true value turns out to be outside the window, the guess was wrong, and you search again with a wider one **(1 mark)**.

**Example:** the last search said that the position is worth 5, so guess that it is now between 4 and 6. If the search says 5, you are done. If it says "6 or more", search again with a wider window.

**Revise:** [[artificial-intelligence/04-adversarial-search/06-alpha-beta-pruning-2|Alpha-Beta Pruning 2]].

</details>

### (g) Best-first search
<!-- q: open id="ff71a719" marks="3" -->

Write a short note on best-first search. (3 marks)

<details><summary>Solution</summary>

**Best-first search always opens the waiting node that looks most promising, using an evaluation function $f$ (1 mark).** Greedy best-first search uses $f = h$, the estimated distance left. It is quick, but may miss the best path **(1 mark)**. A\* uses $f = g + h$, which adds the cost already paid, so it finds the cheapest path when $h$ is never too big **(1 mark)**.

![Greedy best-first search follows the smallest h: Lagos to Benin to Lokoja to Abuja, 830 km, highlighted.](../../artificial-intelligence/images/hs-greedy-route.svg)

**Revise:** [[artificial-intelligence/03-heuristic-search/03-greedy-best-first-search|Greedy Best-First Search]], [[artificial-intelligence/03-heuristic-search/04-a-star-search-1|A* Search 1]].

</details>

## Question 6

The chart below shows the two-dimensional plot of two features of samples of an object. Each sample belongs to class 1, class 2 or class 3.

![A plot of feature 2 against feature 1, both in millimetres. Class 1, ten crosses, lies between 8.5 and 13 across and 9 and 12.5 up. Class 2, nine dots, lies between 10 and 14.5 across and 3.5 and 5.5 up. Class 3, ten triangles, lies between 28 and 36.5 across and 14.5 and 19 up.](../../artificial-intelligence/images/ssg518-m5-chart.svg)

Classify each of the following samples using both the nearest neighbour and centroid methods.

### (a) The sample at 14 mm and 6.5 mm
<!-- q: open id="5d933fb7" marks="10" -->

Classify the sample with feature 1 = 14 mm and feature 2 = 6.5 mm, using both methods. Show how you find the centroids. (10 marks)

<details><summary>Solution</summary>

**The two methods (2 marks).** **Nearest neighbour:** find the one plotted point closest to the sample, and take its class. **Centroid:** find the centre of each class, and take the class whose centre is closest.

**The centroids (3 marks).** The centroid is the average point of a class: add up the values and divide by how many there are. Read the points off the chart:

| Class | Points | Sum of feature 1 | Sum of feature 2 | Centroid |
| --- | --- | --- | --- | --- |
| 1 | 10 | 102 | 110.5 | (10.2, 11.05) |
| 2 | 9 | 110.5 | 39 | (12.28, 4.33) |
| 3 | 10 | 307.5 | 162 | (30.75, 16.2) |

Your readings may differ a little. That is fine: the answers don't change. In an exam you can also mark each centre by eye.

**One distance worked in full (2 marks),** from the sample to the centroid of class 2:

- $x_1 = 14$, $y_1 = 6.5$ (the sample)
- $x_2 = 12.28$, $y_2 = 4.33$ (the centroid)
- $d = ?$

$$\begin{aligned}
d &= \sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2} &&\text{put in the values} \\
d &= \sqrt{(14 - 12.28)^2 + (6.5 - 4.33)^2} &&\text{do the brackets} \\
d &= \sqrt{1.72^2 + 2.17^2} &&\text{square each number} \\
d &= \sqrt{2.9584 + 4.7089} &&\text{add} \\
d &= \sqrt{7.6673} &&\text{take the square root} \\
d &= 2.77
\end{aligned}$$

**All the distances (2 marks):**

| Class | Its nearest point | Distance to that point | Distance to the centroid |
| --- | --- | --- | --- |
| 1 | (11, 9) | 3.91 | 5.93 |
| 2 | (14, 5.5) | **1.00** | **2.77** |
| 3 | (28, 14.5) | 16.12 | 19.36 |

**Class 2, by both methods (1 mark).**

![The same plot with the three samples and the centre of each class: a lies just above class 2, b just above class 1, and c inside class 3](../../artificial-intelligence/images/ssg518-m5-chart-solved.svg)

**Revise:** [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]], [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

</details>

### (b) The sample at 10 mm and 13.5 mm
<!-- q: open id="82b8e4bb" marks="6" -->

Classify the sample with feature 1 = 10 mm and feature 2 = 13.5 mm, using both methods. (6 marks)

<details><summary>Solution</summary>

The centroids are (10.2, 11.05) for class 1, (12.28, 4.33) for class 2 and (30.75, 16.2) for class 3.

| Class | Its nearest point | Distance to that point | Distance to the centroid |
| --- | --- | --- | --- |
| 1 | (10, 12.5) | **1.00** | **2.46** |
| 2 | (14, 5.5) | 8.94 | 9.45 |
| 3 | (28, 14.5) | 18.03 | 20.92 |

- **Nearest neighbour:** the closest point is (10, 12.5), a class 1 point **(2 marks)**.
- **Centroid:** the closest centre is that of class 1, at 2.46 **(2 marks)**.

**Class 1, by both methods (2 marks).**

![The same plot with the three samples and the centre of each class: b lies just above class 1](../../artificial-intelligence/images/ssg518-m5-chart-solved.svg)

**Revise:** [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]], [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

</details>

### (c) The sample at 35 mm and 18 mm
<!-- q: open id="13a14183" marks="6" -->

Classify the sample with feature 1 = 35 mm and feature 2 = 18 mm, using both methods. (6 marks)

<details><summary>Solution</summary>

The centroids are (10.2, 11.05) for class 1, (12.28, 4.33) for class 2 and (30.75, 16.2) for class 3.

| Class | Its nearest point | Distance to that point | Distance to the centroid |
| --- | --- | --- | --- |
| 1 | (13, 12.5) | 22.68 | 25.76 |
| 2 | (14.5, 5) | 24.27 | 26.52 |
| 3 | (35, 19) | **1.00** | **4.62** |

- **Nearest neighbour:** the closest point is (35, 19), a class 3 point **(2 marks)**.
- **Centroid:** the closest centre is that of class 3, at 4.62 **(2 marks)**.

**Class 3, by both methods (1 mark).**

**Why the methods agree (1 mark).** The three classes are far apart. They could disagree for a sample near the edge of a long, thin class, where one point is close but the centre is far away.

![The same plot with the three samples and the centre of each class: c lies inside class 3](../../artificial-intelligence/images/ssg518-m5-chart-solved.svg)

**Revise:** [[machine-learning/06-classical-ml/33-pattern-recognition-2|Pattern Recognition 2]], [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]].

</details>

## About this paper

The questions are copied from the 2014/2015 first-semester SSG 503 paper, with typing errors fixed. The paper prints 34 marks for Question 1 and 22 for each of the others, with nothing for the parts, so the marks for each part and step are ours. The chart is redrawn from a clearer print of the same one in the 2012/2013 paper, with each point read to the nearest half millimetre. Some points overlap on the print, so class 2 may have one more. "Window search" has more than one meaning, and the paper doesn't say which it wants; the answer takes it as alpha-beta search with a small window. Every number is checked by `scripts/diagrams/ssg518_mocks.py`, which also draws the new pictures. More questions are in the [[artificial-intelligence/question-bank|AI question bank]].
