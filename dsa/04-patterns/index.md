# LeetCode Patterns

**A problem-solving pattern is a standard technique, such as two pointers or sliding window, that fits a recognisable shape of problem.** Most "new" problems are a known pattern wearing a different costume, so recognising which one applies is most of the work.

Several patterns link back to a lesson in Data Structures or Algorithms for the underlying mechanics (traversal orders, DFS, BFS) rather than re-explaining them. This section is about _recognising which pattern applies and why_, not deriving the algorithm from scratch.

## What you'll be able to do

By the end of this section you will be able to:

- recognise the 15 patterns from the wording and constraints of a problem;
- write each one from scratch: prefix sums, two pointers, sliding window, fast and slow pointers, in-place reversal, monotonic stack, top-k with a heap, interval merging, modified binary search, tree traversal, DFS, BFS, matrix traversal, backtracking and dynamic programming;
- explain why each pattern beats the brute-force approach, in Big-O.

## The 15 patterns

Roughly ordered easiest to hardest to first get comfortable with — later ones lean on earlier ones (backtracking on DFS, for instance).

1. [[01-prefix-sum|01 — Prefix Sum]] — O(1) range-sum queries after O(n) preprocessing
2. [[02-two-pointers|02 — Two Pointers]] — converge from both ends of sorted data
3. [[03-sliding-window|03 — Sliding Window]] — contiguous subarray/substring, same-direction pointers
4. [[04-fast-slow-pointers|04 — Fast & Slow Pointers]] — cycle detection, O(1) space
5. [[05-linked-list-reversal|05 — Linked List In-place Reversal]] — in-place pointer rewiring
6. [[06-monotonic-stack|06 — Monotonic Stack]] — next greater/smaller element in O(n)
7. [[07-top-k-elements|07 — Top 'K' Elements]] — heap-based top/bottom k
8. [[08-overlapping-intervals|08 — Overlapping Intervals]] — sort by start, merge in one pass
9. [[09-modified-binary-search|09 — Modified Binary Search]] — binary search on rotated/modified sorted data
10. [[10-binary-tree-traversal-pattern|10 — Binary Tree Traversal]] — choosing pre/in/postorder for the problem at hand
11. [[11-dfs-pattern|11 — DFS as a Problem-Solving Pattern]] — explore every path/branch, topological sort
12. [[12-bfs-pattern|12 — BFS as a Problem-Solving Pattern]] — shortest path/level order in unweighted structures
13. [[13-matrix-traversal|13 — Matrix Traversal]] — grids as implicit graphs
14. [[14-backtracking|14 — Backtracking]] — explore + undo, generate all valid arrangements
15. [[15-dynamic-programming|15 — Dynamic Programming]] — cache overlapping subproblems, memoization vs tabulation

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-prefix-sum-qb|Prefix Sum: question bank]]
- [[02-two-pointers-qb|Two Pointers: question bank]]
- [[03-sliding-window-qb|Sliding Window: question bank]]
- [[04-fast-slow-pointers-qb|Fast & Slow Pointers: question bank]]
- [[05-linked-list-reversal-qb|Linked List Reversal: question bank]]
- [[06-monotonic-stack-qb|Monotonic Stack: question bank]]
- [[07-top-k-elements-qb|Top K Elements: question bank]]
- [[08-overlapping-intervals-qb|Overlapping Intervals: question bank]]
- [[09-modified-binary-search-qb|Modified Binary Search: question bank]]
- [[10-binary-tree-traversal-pattern-qb|Binary Tree Traversal Pattern: question bank]]
- [[11-dfs-pattern-qb|DFS Pattern: question bank]]
- [[12-bfs-pattern-qb|BFS Pattern: question bank]]
- [[13-matrix-traversal-qb|Matrix Traversal: question bank]]
- [[14-backtracking-qb|Backtracking: question bank]]
- [[15-dynamic-programming-qb|Dynamic Programming Pattern: question bank]]

---

## Related

- [[dsa/index|Data Structures & Algorithms]] — the whole subject

## About this section

- **Level:** beginner to advanced. Prefix Sum and Two Pointers are beginner; Modified Binary Search, Backtracking and Dynamic Programming are advanced; the rest are intermediate.
- **Sources:** based on ["LeetCode was HARD until I Learned these 15 Patterns" (Ashish Pratap Singh, blog.algomaster.io)](https://blog.algomaster.io/p/15-leetcode-patterns), reworked and expanded with the mechanics from the rest of this subject.
