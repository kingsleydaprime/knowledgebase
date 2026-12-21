# Data Structures

**A data structure is a way of laying out information in memory so that some jobs on it are fast.** This section covers the eleven core ones, from arrays to union-find.

This section is about *how each structure works and what it costs*. The companion section [[dsa/04-patterns/index|LeetCode Patterns]] is about recognising which structure or technique a problem calls for; several patterns there link back here rather than working the mechanics out again.

## What you'll be able to do

By the end of this section you will be able to:

- say what each of the eleven structures makes cheap and what it makes expensive, in Big-O;
- explain the mechanism behind each one: contiguous memory, hashing, pointers, the heap property, shared prefixes, path compression;
- build each structure by hand and check it against expected output;
- choose a structure by asking which operation your code does most.

## The structures

Ordered so each builds on the last: dynamic arrays assume arrays, graph searching uses stacks and queues, heaps assume trees, and tries assume both trees and hash maps.

1. [[01-arrays|01 — Arrays]] — contiguous memory, O(1) indexing, and why insertion in the middle is O(n)
2. [[02-dynamic-arrays|02 — Dynamic Arrays]] — geometric growth, and the amortised argument that makes `append` O(1)
3. [[03-hash-maps|03 — Hash Maps & Hash Sets]] — hashing, collision resolution, load factor, and when O(1) degrades
4. [[04-linked-lists|04 — Linked Lists]] — pointer-based nodes, O(1) splicing, and the cost of losing random access
5. [[05-stacks-and-queues|05 — Stacks and Queues]] — LIFO and FIFO, and the problems whose shape each one matches
6. [[06-trees/01-trees|01 — Trees]] — hierarchy, height vs. size, and why an unbalanced BST degenerates to a list
   - [[06-trees/04-traversal/index|04 — Tree Traversal]] — pre-order, in-order, post-order, level-order, and what each one is *for*
7. [[07-heaps|07 — Heaps & Priority Queues]] — the heap property, sift-up/sift-down, and O(log n) extreme-value access
8. [[08-tries|08 — Tries / Prefix Trees]] — shared prefixes, and trading memory for prefix queries
9. [[09-graphs/index|09 — Graphs]] — vertices and edges, adjacency list vs. matrix, and the space/time tradeoff between them
10. [[10-union-find|10 — Union-Find / Disjoint Set Union]] — dynamic connectivity, path compression, and union by rank
11. [[11-sparse-matrices|11 — Sparse Matrices]] — coming soon — storing matrices that are mostly zeros

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-arrays-qb|Arrays: question bank]]
- [[02-dynamic-arrays-qb|Dynamic Arrays: question bank]]
- [[03-hash-maps-qb|Hash Maps & Hash Sets: question bank]]
- [[04-linked-lists-qb|Linked Lists: question bank]]
- [[05-stacks-and-queues-qb|Stacks and Queues: question bank]]
- [[07-heaps-qb|Heaps & Priority Queues: question bank]]
- [[08-tries-qb|Tries / Prefix Trees: question bank]]
- [[10-union-find-qb|Union-Find: question bank]]
- [[06-trees/index|06 — Trees]] — banks for that folder's lessons
- [[09-graphs/index|09 — Graphs]] — banks for that folder's lessons

---

## Related

- [[dsa/index|Data Structures & Algorithms]] — the whole subject
- [[dsa/04-patterns/index|LeetCode Patterns]] — the 15 recurring problem-solving patterns
- [[01-growth-and-asymptotic-notation|01 — Growth and Asymptotic Notation]] — the Big-O notation every cost on this page is written in

## About this section

- **Level:** intermediate; the graphs lessons run from beginner (what a graph is) to advanced (Bellman–Ford, Floyd–Warshall, A\*).
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list.
- **Checked:** every lab has been run and its output checked against the lesson's "Expected output".
- **Not covered yet:** Sparse Matrices; segment trees and Fenwick trees.
