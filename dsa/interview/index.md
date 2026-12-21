---
id: 97d4b1e3-6cbf-4e96-bb63-211eefdc19f4
kind: reference
---

# DSA — Interview Prep

**The coding round is the interview where you solve a problem live while explaining your thinking, and it is graded on communication as much as on the answer.**

This bank draws on [[dsa/index|the DSA subject]] and [[dsa/04-patterns/index|the 15 patterns]]. It is about **how to run a coding interview**, not about grinding more problems; the problems live in [[dsa/neetcode-150/interview-playbook|the NeetCode playbook]].

## Files
1. [[dsa/interview/01-the-coding-round|01 — The Coding Round]] — the method, the pattern-recognition table, complexity talk, and the behaviours that get you rejected with a correct solution

## The uncomfortable truth about this round

**A correct solution reached in silence scores worse than a nearly-correct one narrated well.** The interviewer cannot read your mind and is explicitly grading communication. Most rejections at this stage are not "couldn't solve it" — they're "solved it in a way I couldn't follow" or "went silent for eight minutes."

## The 60-second pattern lookup

The most useful thing from [[dsa/04-patterns/index|LeetCode Patterns]]: what the problem's phrasing tells you to reach for:

| The problem says… | Reach for | Pattern |
|---|---|---|
| sorted array, find a pair/triplet | two pointers | [[dsa/04-patterns/02-two-pointers\|02]] |
| contiguous subarray, "longest/shortest with…" | sliding window | [[dsa/04-patterns/03-sliding-window\|03]] |
| range sums, queried repeatedly | prefix sum | [[dsa/04-patterns/01-prefix-sum\|01]] |
| cycle in a linked list, find the middle | fast/slow pointers | [[dsa/04-patterns/04-fast-slow-pointers\|04]] |
| "next greater/smaller element" | monotonic stack | [[dsa/04-patterns/06-monotonic-stack\|06]] |
| top/smallest K, or a running median | heap | [[dsa/04-patterns/07-top-k-elements\|07]] |
| merge/insert intervals | sort by start, then sweep | [[dsa/04-patterns/08-overlapping-intervals\|08]] |
| sorted, or a monotonic predicate | binary search — **including on the answer** | [[dsa/04-patterns/09-modified-binary-search\|09]] |
| shortest path, unweighted | BFS | [[dsa/04-patterns/12-bfs-pattern\|12]] |
| all paths / connected components / islands | DFS | [[dsa/04-patterns/11-dfs-pattern\|11]] |
| all combinations/permutations/subsets | backtracking | [[dsa/04-patterns/14-backtracking\|14]] |
| "how many ways", "min/max cost", overlapping subproblems | DP | [[dsa/04-patterns/15-dynamic-programming\|15]] |
| dependencies / ordering / prerequisites | topological sort | [[01-topological-sort\|topo sort]] |
| dynamic connectivity, grouping | union-find | [[dsa/02-data-structures/10-union-find\|union-find]] |

**"Binary search on the answer"** is the most under-used entry there — any problem of the form "find the minimum X such that a check passes," where the check is monotonic, is a binary search over the answer space rather than over an array. Recognising it turns a lot of hard-looking problems into medium ones.

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-the-coding-round-qb|The Coding Round: question bank]]

---

## Related
- [[dsa/index|Data Structures & Algorithms]] · [[dsa/04-patterns/index|LeetCode Patterns]]
- [[dsa/neetcode-150/interview-playbook|NeetCode 150 playbook]]
- [[languages/01-java/interview/01-language-and-collections|Java collections]] — know your language's data structures cold

## About this bank

- **Level:** intermediate; it assumes the patterns and data structures from the rest of the subject.
- **Format:** one lesson on the method, a lookup table from a problem's wording to the pattern it needs, and a question bank with the answers hidden behind toggles.
