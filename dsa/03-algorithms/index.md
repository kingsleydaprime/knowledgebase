# Algorithms

**An algorithm is a step-by-step procedure that works on data, as opposed to the ways of storing it in [[02-data-structures/index|Data Structures]].**

An algorithm that belongs to exactly one structure sits with that structure: tree traversal under [[04-traversal/index|Trees]], and graph traversal and graph algorithms under [[05-traversal/index|Graphs]] and [[06-algorithms/index|Graph Algorithms]]. What is here is everything that is not the property of a single structure: the measuring system, the general problem-solving techniques, and the number and bit work.

## What you'll be able to do

By the end of this section you will be able to:

- describe how code grows with its input using $O$, $\Omega$ and $\Theta$, and cost a sequence of operations with amortised analysis;
- write recursive functions, draw their recursion trees and solve their recurrences with the Master Theorem;
- search, split and sort, and say which sort fits which data;
- tell when a greedy choice is provably right, and when a problem needs dynamic programming instead;
- use the classic number, bit and array techniques: sieves, GCD, majority vote, Kadane's algorithm, masks.

## Reading order

### The foundation: read this before any data structure

1. [[01-complexity-analysis/index|01 — Complexity Analysis]] — a folder. $O$, $\Omega$ and $\Theta$ and why they are not interchangeable; best, average and worst case; space complexity; and **amortised analysis with all three methods** — aggregate, accounting and potential.

Everything in this subject is written in the vocabulary of that folder, so it comes first, right after [[01-loops-and-what-they-cost|loops and what they cost]].

### Recursion

2. [[02-recursion/index|02 — Recursion]] — a folder: the three questions that produce a recursive function; the call stack and why space is the depth; **recursion trees and recurrence relations**; and **the Master Theorem**, including the two famous recurrences it cannot solve.

### Searching, splitting and sorting

3. [[03-searching/index|03 — Searching]] — a folder: linear and binary search over a collection, binary search on the answer, and state-space search — the frontier, the explored set, heuristics and tie-breaking.
4. [[04-divide-and-conquer|04 — Divide and Conquer]] — split, solve, combine, and **why the combine step is the whole algorithm**; choosing $a$, $b$ and $f$ deliberately; why reducing the number of subproblems changes the *exponent* (Karatsuba, Strassen) while a cheaper combine changes at most a log factor; and a case where the technique applies and is still the wrong tool.
5. [[05-sorting/index|05 — Sorting]] — a folder: the $\Omega(n\log n)$ lower bound and what it actually forbids, the elementary sorts, merge, quick, and the non-comparison sorts (counting, radix, bucket) that beat the bound by not comparing.

### Techniques

6. [[06-greedy-algorithms/index|06 — Greedy Algorithms]] — a folder: when the locally best choice is provably right and the exchange argument that proves it; the coin-change trap; and the **selection and scheduling** family — hire-K-workers, where a group's cost is a product rather than a sum, and interval scheduling, where only one of three plausible sort keys is correct.
7. [[07-dynamic-programming/index|07 — Dynamic Programming]] — a folder: the two properties that make DP apply (both *measured*, not asserted); state, transition and base case; memoisation versus tabulation and why the transition dictates the fill order; space optimisation; and the classic one- and two-dimensional problems with reconstruction.

### Number and bit work, and classic problems

8. [[08-number-theory-basics|08 — Number Theory Basics]] — primes, sieves, GCD, modular arithmetic.
9. [[09-leader-algorithm|09 — Leader / Majority]] — Boyer–Moore voting in $O(1)$ space.
10. [[10-max-slice-algorithms|10 — Max Slice]] — Kadane's algorithm and the maximum-subarray family.
11. [[11-bit-manipulation|11 — Bit Manipulation]] — masks, shifts, and the tricks worth recognising.
12. [[12-math-and-geometry|12 — Math and Geometry]] — matrix rotation, spiral traversal, coordinate reasoning.

## What lives elsewhere, and where

| If you are looking for | Go to |
| :--- | :--- |
| Pre-, in-, post-order, level-order on a tree | [[04-traversal/index\|Tree Traversal]] |
| DFS, BFS, edge classification | [[05-traversal/index\|Graph Traversal]] |
| Topological sort, Dijkstra, MST, shortest paths, A\* | [[06-algorithms/index\|Graph Algorithms]] |
| Backtracking, sliding window, two pointers, and the other recognition patterns | [[04-patterns/index\|LeetCode Patterns]] |

## How these pair with the structures

| Algorithm | Wants |
| :--- | :--- |
| Counting / radix sort | arrays as buckets |
| Merge sort | a scratch array of size $n$ |
| Quicksort | the call stack, $O(\log n)$ deep if you recurse on the smaller side |
| Binary search | a **sorted** random-access container |
| Dynamic programming | a table, or a memo dictionary |
| Sieve of Eratosthenes | a boolean array of size $n$ |

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[04-divide-and-conquer-qb|Divide and Conquer: question bank]]
- [[08-number-theory-basics-qb|Number Theory Basics: question bank]]
- [[09-leader-algorithm-qb|The Leader Algorithm: question bank]]
- [[10-max-slice-algorithms-qb|Max Slice Algorithms: question bank]]
- [[11-bit-manipulation-qb|Bit Manipulation: question bank]]
- [[12-math-and-geometry-qb|Math & Geometry: question bank]]
- [[01-complexity-analysis/index|01 — Complexity Analysis]] — banks for that folder's lessons
- [[02-recursion/index|02 — Recursion]] — banks for that folder's lessons
- [[05-sorting/index|05 — Sorting]] — banks for that folder's lessons
- [[03-searching/index|03 — Searching]] — banks for that folder's lessons
- [[07-dynamic-programming/index|07 — Dynamic Programming]] — banks for that folder's lessons
- [[06-greedy-algorithms/index|06 — Greedy Algorithms]] — banks for that folder's lessons

---

## Related

- [[dsa/index|Data Structures & Algorithms]] — the whole subject and its full reading order
- [[02-data-structures/index|Data Structures]] — what these operate on
- [[04-patterns/index|LeetCode Patterns]] — the problem-recognition layer above both

## About this section

- **Level:** beginner to advanced. Recursion fundamentals and the elementary sorts are beginner, quicksort is advanced, and most other lessons are intermediate, with the recursion, amortised analysis, greedy and dynamic-programming folders reaching advanced by their last lessons.
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list.
- **Checked:** every lab's expected output came from running the code. Several labs exist to **break** the algorithm rather than to show it working:

| Lesson | What the lab demonstrates |
| :--- | :--- |
| [[01-growth-and-asymptotic-notation\|complexity]] | the ratio per doubling *is* the complexity — 2.00x for $O(n)$, 4.01x for $O(n^2)$ — and growing an array by one instead of doubling makes append $O(n)$ |
| [[02-amortized-analysis\|amortised analysis]] | a charge of **2** per append going into debt at $-510$ while a charge of 3 never does; and the potential function holding the amortised cost at a flat 3 while actual costs run 1, 2, 3, 1, 5 |
| [[01-recursion-fundamentals\|recursion]] | `getrecursionlimit()` reporting 1,000 while only **996** frames are usable; and naive Fibonacci making 242,785 calls for **26** distinct subproblems |
| [[03-the-master-theorem\|Master Theorem]] | the $n\log n$ gap case measuring doubling ratios of 2.55/2.49/2.44 — distinguishable from the wrong Case-3 answer by the numbers alone |
| [[04-divide-and-conquer\|04 — Divide and Conquer]] | the $O(n\log n)$ max-subarray solution losing to Kadane's linear scan by ~20x at $n=64{,}000$ — applicable is not optimal |
| [[02-binary-search-on-the-answer\|binary search on the answer]] | the floor/ceil midpoint bug hanging at `hi == lo + 1`, and 300 random instances cross-checked against linear scan |
| [[03-state-space-search\|state-space search]] | tree search costing **60x** graph search by solution depth 10, because the state space is finite while the search tree is not |
| [[02-selection-and-scheduling\|greedy selection]] | hire-K greedy agreeing with brute force **400/400** while "take the K cheapest wages" is wrong on **130/400**; two plausible interval sort keys each failing on one input and tying on another |
| [[07-dynamic-programming/index\|dynamic programming]] | a reversed fill order returning **0** instead of 34 with no error; the rolling knapsack's upward loop returning **15** where the answer is 5; and merge sort's subproblem redundancy measured at exactly 1.0x |
| [[01-linear-and-binary-search\|searching]] | all three classic binary-search bugs failing: an infinite loop, a missed single element, and the JDK's nine-year overflow |
| [[09-leader-algorithm\|09 — Leader / Majority]] | the voting phase confidently returning a candidate that is not a majority |
| [[10-max-slice-algorithms\|10 — Max Slice]] | `max(0, ...)` Kadane's answering a different question on all-negative input |
| [[01-when-greedy-works\|greedy]] | greedy coin change failing on $\{1,3,4\}$ and $\{1,7,10\}$, and 0/1 knapsack failing on the rule that is optimal for the fractional version |
| [[12-math-and-geometry\|12 — Math and Geometry]] | float slopes calling three points collinear when exact integer cross products say otherwise |

- **Not covered yet:** fast text searching (the KMP algorithm).
