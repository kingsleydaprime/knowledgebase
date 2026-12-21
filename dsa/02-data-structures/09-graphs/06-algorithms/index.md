# Graph Algorithms

**A graph algorithm is a procedure that answers a question about a graph: how many clusters, what order, which shortest path, what cheapest connection.** It builds on the vocabulary of [[01-what-a-graph-is|lessons 01–04]] and on the two searches in [[05-traversal/index|Traversal]].

These sit next to the graph structure rather than under [[03-algorithms/index|Algorithms]], because there are enough of them to form their own body of knowledge, they all assume the same vocabulary, and every one is a modification of DFS or BFS rather than a fresh idea.

For the general theory (what an algorithm is, how to count its cost, $O$ / $\Omega$ / $\Theta$, recurrences and amortised analysis) read [[01-complexity-analysis/index|Complexity Analysis]] first. Everything below is quoted in that vocabulary.

## What you'll be able to do

By the end of this section you will be able to:

- count connected components with a traversal or with union-find;
- produce a valid dependency order with Kahn's algorithm or DFS finish times, and detect when none exists;
- find shortest paths with Dijkstra, Bellman–Ford, Floyd–Warshall and A\*, and say when each one silently gives a wrong answer;
- build a minimum spanning tree with Prim's or Kruskal's algorithm and explain the cut property behind both.

## Reading order

Start with lesson 00: it is the simplest algorithm here, and counting clusters is the first thing anyone does with a traversal.

### Grouping

0. [[00-connected-components|00 — Connected Components]] — how many separate clusters, and who is in each. Flood fill with DFS or BFS, union-find and the identity **components = V − merges**, why an isolated vertex counts, and the measured ~500× gap when edges arrive over time. Plus weak versus strong connectivity for directed graphs.

### Ordering

1. [[01-topological-sort|01 — Topological Sort]] — a valid order for a set of dependencies. Kahn's algorithm with in-degree counts, and the DFS variant that is just "decreasing finish time". Both detect a cycle for free, and a cycle is exactly when no order exists.

### Shortest paths

2. [[02-dijkstra|02 — Dijkstra's Algorithm]] — the shortest path when edges have non-negative weights. BFS with the queue replaced by a [[07-heaps|min-heap]], plus a lab showing it return $0$ where the true distance is $-9$ on a graph with one negative edge.

3. [[03-bellman-ford|03 — Bellman–Ford]] — shortest paths that survive **negative weights**, in $O(VE)$, with no priority queue and no finalisation. Why $V-1$ rounds, and the extra pass that detects a negative cycle — including a lab where Dijkstra silently returns 3 for a distance that is really 1.
4. [[04-floyd-warshall|04 — Floyd–Warshall]] — **every** pair at once in $\Theta(V^3)$, by permitting one more intermediate vertex per round. Negative cycles on the diagonal, path recovery via a `next` matrix, and a lab showing the wrong loop order failing on **105 of 200** random graphs.
5. [[05-a-star|05 — A\*]] — Dijkstra with the queue keyed on $f = g + h$. Admissible versus consistent, building a heuristic by relaxing the problem, weighted A\*, and **tie-breaking** — which takes the lab from 233 expanded cells to 38 for the identical path.

### Structure

6. [[06-minimum-spanning-tree|06 — Minimum Spanning Tree]] — connecting everything at minimum total cost. Prim's and Kruskal's, the cut property that makes both correct, and why one wants a heap and the other a [[10-union-find|union-find]].

## Which algorithm answers which question

| Question | Reach for | Cost |
| :--- | :--- | :--- |
| Is there **any** path from A to B? | [[01-depth-first-search\|DFS]] or [[02-breadth-first-search\|BFS]] | $O(V+E)$ |
| Shortest path, **unweighted** graph or grid | [[02-breadth-first-search\|BFS]] | $O(V+E)$ |
| Shortest path, **non-negative** weights | [[02-dijkstra\|Dijkstra]] | $O(E \log V)$ |
| Shortest path, weights may be **negative** | [[03-bellman-ford\|Bellman–Ford]] | $O(VE)$ |
| Shortest path between **every** pair | [[04-floyd-warshall\|Floyd–Warshall]] | $\Theta(V^3)$ |
| Shortest path with a **known goal and a distance estimate** | [[05-a-star\|A\*]] | depends on the heuristic |
| **All pairs**, sparse graph, negative weights | Johnson's — [[04-floyd-warshall\|see lesson 04]] | $O(VE\log V)$ |
| A valid **dependency order** | [[01-topological-sort\|Topological sort]] | $O(V+E)$ |
| Does a **directed cycle** exist? | DFS back edges, or Kahn's leftover count | $O(V+E)$ |
| Does an **undirected cycle** exist? | [[10-union-find\|Union-find]], or DFS ignoring the parent edge | $O(E\,\alpha(V))$ |
| Connect everything at **minimum total cost** | [[06-minimum-spanning-tree\|MST]] | $O(E \log V)$ |
| **How many separate clusters?** | [[00-connected-components\|Connected components]] | $O(V+E)$ |
| Which vertices are **mutually reachable**? | SCCs — [[00-connected-components\|lesson 00]] | $O(V+E)$ |

**The row that catches people out is the third versus the fourth.** "Dijkstra is the shortest-path algorithm" is a half-truth; it is the shortest-path algorithm *for non-negative weights*, and it fails silently — returning a wrong number rather than an error — the moment that assumption breaks.

## The pattern underneath all of them

Every algorithm in this section is a traversal with one thing changed:

| Algorithm | Is BFS/DFS with... |
| :--- | :--- |
| BFS | a queue |
| DFS | a stack |
| Dijkstra | a min-heap keyed by distance |
| A\* | a min-heap keyed by distance **plus an estimate of what remains** |
| Prim | a min-heap keyed by edge weight, not path length |
| Kahn's topological sort | a queue, fed by vertices whose in-degree has dropped to zero |

**Bellman–Ford and Floyd–Warshall are the two that break the pattern**: they are dynamic programs over the graph rather than traversals — no frontier, no finalisation, just repeated relaxation — and that is exactly why they tolerate negative weights. A\* is the opposite extreme: a traversal so aggressively steered that it may touch only a tenth of the graph.

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[00-connected-components-qb|Connected Components: question bank]]
- [[01-topological-sort-qb|Topological Sort: question bank]]
- [[02-dijkstra-qb|Dijkstra's Algorithm: question bank]]
- [[03-bellman-ford-qb|Bellman–Ford: question bank]]
- [[04-floyd-warshall-qb|Floyd–Warshall: question bank]]
- [[05-a-star-qb|A\* Search: question bank]]
- [[06-minimum-spanning-tree-qb|Minimum Spanning Tree: question bank]]

---

## Related

- [[09-graphs/index|Graphs]] — the vocabulary and representations these assume
- [[05-traversal/index|05 — Traversal]] — DFS and BFS, which all of these modify
- [[01-complexity-analysis/index|Complexity Analysis]] — what $O(E \log V)$ means and how it was derived
- [[07-heaps|Heaps]] · [[10-union-find|Union-Find]] — the two structures these lean on
- [[03-algorithms/index|Algorithms]] — the non-graph algorithms

## About this section

- **Level:** intermediate to advanced. Connected Components and Topological Sort are intermediate; Dijkstra onwards is advanced.
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list.
- **Checked:** the labs show DFS, BFS and union-find agreeing on 400 of 400 random graphs, and union-find beating a re-run traversal by about 500× when edges arrive over time (lesson 00); Dijkstra silently returning 3 where the true distance is 1, and the $V-1$ bound being tight under a worst-case edge order (lesson 03); the wrong loop order in Floyd–Warshall disagreeing with Bellman–Ford on 105 of 200 random graphs (lesson 04); and tie-breaking alone cutting A\* expansions from 233 to 38 (lesson 05).
- **Not covered yet:** building Johnson's algorithm; lesson 04 describes it but does not implement it.
