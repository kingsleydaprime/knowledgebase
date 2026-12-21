# Graphs

**A graph is a set of things (vertices) and the connections between them (edges); it is the structure for when the relationships matter as much as the things.**

Graphs carry more vocabulary than any other structure here, and nearly every later confusion traces back to a term used loosely: *path* meaning two different things in two textbooks, *connected* meaning four different things in a directed graph, *spanning* and *induced* being opposite kinds of subgraph. So the terms come first, precisely, in four lessons, and the two folders after them, [[05-traversal/index|Traversal]] and [[06-algorithms/index|Graph Algorithms]], state every algorithm in those terms.

## What you'll be able to do

By the end of this section you will be able to:

- use the graph vocabulary exactly: walk, trail, path, cycle, and the four meanings of "connected";
- tell a tree from a forest from a general graph, using any of six equivalent definitions;
- store a graph five ways and choose between them by cost;
- search a graph depth-first and breadth-first, and read the traversal tree it leaves behind;
- pick the right algorithm for shortest paths, dependency order, cycles and minimum cost.

## Reading order

1. [[01-what-a-graph-is|01 — What a Graph Is]] — vertex, edge, incident, adjacent, degree, self-loop, parallel edges, simple graph vs multigraph, the four dimensions, and the handshake lemma
2. [[02-paths-cycles-and-connectivity|02 — Paths, Cycles and Connectivity]] — walk / trail / path / simple path and their closed counterparts; connected components; **strongly vs weakly connected**; SCCs; DAGs
3. [[03-subgraphs-trees-and-forests|03 — Subgraphs, Trees and Forests]] — subgraph, induced, spanning; forest and tree; **six equivalent definitions of a tree**; spanning trees; how this relates to rooted [[06-trees/01-trees|trees]]
4. [[04-representations|04 — Representations]] — edge list, adjacency list, adjacency map, adjacency matrix, incidence matrix; costs and how to choose; implicit graphs
5. [[05-minimum-spanning-trees|05 — Minimum Spanning Trees]] — coming soon — connecting every vertex at least cost: Kruskal's and Prim's algorithms
6. [[05-traversal/index|05 — Traversal]] — a folder, mirroring [[04-traversal/index|the one under trees]]: depth-first search, breadth-first search, and what the search leaves behind — traversal trees, discovery/finish times, and the four edge kinds
7. [[06-algorithms/index|06 — Graph Algorithms]] — a folder: topological sort, Dijkstra, minimum spanning trees, and the rest of the shortest-path family

> **Lessons 01–04 are the vocabulary; the two folders are what you do with it.** Nothing in them introduces a graph term that is not defined in the first four lessons, which is the whole reason they are ordered this way.

## The vocabulary, in one place

Which lesson defines each term.

| Term | Lesson |
| :--- | :--- |
| vertex, edge, incident, adjacent, degree, in/out-degree | 01 |
| self-loop, parallel edges, simple graph, multigraph, weighted | 01 |
| complete graph, dense, sparse, handshake lemma | 01 |
| walk, trail, path, simple path | 02 |
| closed walk, circuit, cycle, simple cycle | 02 |
| directed path, directed cycle, DAG | 02 |
| connected, connected component | 02 |
| strongly connected, weakly connected, SCC, condensation | 02 |
| subgraph, induced subgraph, spanning subgraph, clique | 03 |
| forest, tree, spanning tree | 03 |
| edge list, adjacency list, adjacency map | 04 |
| adjacency matrix, incidence matrix, implicit graph | 04 |
| visited set, traversal tree, traversal forest | 05 |
| discovery time, finish time, ancestor, descendant | 05 |
| tree edge, back edge, forward edge, cross edge | 05 |
| white / grey / black colouring, parenthesis theorem | 05 |

## Which algorithm for which question

| Question / goal | Reach for |
| :--- | :--- |
| **Is there any path between A and B?** | [[01-depth-first-search|DFS]] or [[02-breadth-first-search|BFS]] — folder 05 |
| **Shortest path, unweighted graph or grid** | [[02-breadth-first-search|BFS]] — folder 05 |
| **Shortest path, weighted with non-negative weights** | [[02-dijkstra|Dijkstra]] — BFS plus a [[07-heaps|min-heap]] |
| **A valid order of dependencies** | [[01-topological-sort|Topological sort]] — needs a DAG |
| **Detect a cycle, directed** | DFS back edges — [[03-traversal-trees-and-edge-classification|folder 05, lesson 3]] |
| **Detect a cycle, undirected** | [[10-union-find|Union-find]], or DFS ignoring the parent edge |
| **Connect everything at minimum total cost** | [[06-minimum-spanning-tree|Minimum spanning tree]] |
| **Which groups are mutually reachable?** | SCCs — lesson 02, computed with finish times |
| **Is the graph bipartite?** | BFS levels — no edge may join two vertices on the same level |

## Question banks

One bank per lesson: micro-questions with the answers hidden behind toggles, for closed-book recall rather than reading. Method explained in [[dsa/02-data-structures/01-arrays-qb|the arrays bank]].

- [[01-what-a-graph-is-qb|What a Graph Is: question bank]]
- [[02-paths-cycles-and-connectivity-qb|Paths, Cycles and Connectivity: question bank]]
- [[03-subgraphs-trees-and-forests-qb|Subgraphs, Trees and Forests: question bank]]
- [[04-representations-qb|Graph Representations: question bank]]
- [[05-traversal/index|05 — Traversal]] — banks for that folder's lessons
- [[06-algorithms/index|06 — Graph Algorithms]] — banks for that folder's lessons

---

## Related

- [[02-data-structures/index|Data Structures]] — the parent section
- [[06-trees/01-trees|Trees]] — the special case: connected and acyclic, plus a root
- [[10-union-find|Union-Find]] — connected components, maintained incrementally
- [[02-discrete-math/07-graph-theory|Discrete maths: graph theory]] — the proofs behind these facts
- [[05-traversal/index|05 — Traversal]] · [[06-algorithms/index|06 — Graph Algorithms]] — the two sub-folders
- [[04-patterns/11-dfs-pattern|DFS pattern]] · [[04-patterns/12-bfs-pattern|BFS pattern]] — the problem-solving layer above

## About this section

- **Level:** beginner to advanced. What a Graph Is is beginner, the rest intermediate, and Bellman–Ford, Floyd–Warshall and A\* in Graph Algorithms are advanced.
- **Sources:** written against a Codility course, then checked against the NeetCode 150 list; the proofs live in Discrete maths: graph theory.
- **Checked:** every lab was run and its expected output taken from that run. The labs confirm:
  - **The handshake lemma**, including that a self-loop adds two to a degree.
  - **Six route types distinguished** on one bowtie graph — walk, trail, path, cycle, circuit, and a sequence that is not even a walk.
  - **Condensing SCCs always yields a DAG**, checked on a graph with two separate cycles.
  - **Four definitions of a tree computed independently** on six graphs, agreeing every time.
  - **Cayley's formula** $n^{n-2}$, confirmed by exhaustive search up to $K_5$.
  - **$M^k$ counts walks of length $k$**, and the measured cost gap between edge list, adjacency list and adjacency map on a 2,000-vertex graph.
- **Not covered yet:** Minimum Spanning Trees as a vocabulary lesson (Kruskal's and Prim's are taught in Graph Algorithms).
