---
id: 09a5057c-7bef-48e5-9074-643ee78d93af
---

# Graph Theory

**A graph, in maths, is a set of points joined by lines, where the points are things and the lines are connections between them.**

## What a graph is
<!-- bite: 6fb644be-8206-403d-8c8e-3e0267f8f62a -->

How do you draw connections? Your friends on social media, the roads on a map app and the links between web pages are all graphs.

## Definitions
<!-- bite: d16869c8-7446-4a8d-bf1c-e21e7f0935cd -->

**A graph $G = (V, E)$ is a set of vertices and a set of edges between them.**

That's it. **Everything else is a qualifier**, and the reason graphs are everywhere is that "things and connections between them" describes an enormous amount of the world.

| Term | Meaning |
|---|---|
| **Directed / undirected** | edges have a direction, or don't |
| **Weighted** | edges carry a value (distance, cost, capacity) |
| **Degree** | edges at a vertex. Directed: **in-degree** and **out-degree** |
| **Path** | a sequence of vertices connected by edges |
| **Cycle** | a path returning to its start |
| **Connected** | a path exists between every pair |
| **Simple** | no self-loops, no multi-edges |

**The handshake lemma**, which is the first thing to prove and immediately useful:

$$\sum_{v \in V}\deg(v) = 2|E|$$

Each edge contributes 1 to each of its two endpoints. **Corollary: the number of odd-degree vertices is always even.** That fact alone settles the Königsberg bridge problem.

## Seeing the handshake lemma
<!-- bite: e9ef8de2-9e2b-4f28-a06f-1232df101b56 -->

![The handshake lemma on a graph with 5 vertices and 7 edges. The degrees are A 3, B 3, C 2, D 4, E 2, which add to 14 = 2 × 7, because every edge has two ends. The odd-degree vertices, A and B, come in an even number](../images/sweep-graph-handshake.svg)

Count the edges at each vertex and add them up: $3 + 3 + 2 + 4 + 2 = 14$. There are 7 edges, and each one has two ends, so it is counted twice: $14 = 2 \times 7$. Because the total is even, the odd degrees (A and B here) always come in an even number.

## The special shapes
<!-- bite: 9c4eb364-2a30-436d-a6e2-e39d00b5cfbc -->

Recognising these tells you which algorithms apply:

**Tree** — connected and acyclic. **Exactly $|V| - 1$ edges**, and a unique path between any two vertices. Adding any edge creates exactly one cycle; removing any edge disconnects it.

**DAG** — directed, acyclic. **The shape of every dependency structure**: build systems, task schedulers, git history, spreadsheet formulas, neural network computation graphs, Makefiles. **A DAG always has a topological order**, and the existence of that order is equivalent to acyclicity. → [[01-topological-sort|Topological Sort]]

**Bipartite** — vertices split into two sets with edges only between them. **Equivalent to having no odd-length cycle**, and equivalent to being 2-colourable. Matching problems (job assignment, stable marriage, ad auctions) live here.

**Complete ($K_n$)** — every pair connected. $\binom{n}{2}$ edges, which is where "$O(n^2)$ messages" in a fully-connected cluster comes from.

**Planar** — drawable without crossings. **Euler's formula:** $V - E + F = 2$. Circuit board routing, and it implies $E \leq 3V - 6$, so planar graphs are sparse.

## Seeing the special shapes
<!-- bite: e7cf1b47-250d-446d-b60b-91079e4833f3 -->

![Four special graph shapes. A tree on 5 vertices has 4 edges and no cycle. A DAG has arrows and no directed cycle. A bipartite graph has two sides with edges only across. The complete graph K4 joins every pair: C(4, 2) = 6 edges](../images/sweep-graph-shapes.svg)

A tree on 5 vertices has exactly 4 edges and no cycle. A DAG has arrows that never lead back to where they started. A bipartite graph splits into two sides with edges only across. $K_4$ joins every pair, $\binom{4}{2} = 6$ edges.

## Representation
<!-- bite: 74d03dec-cdae-4e59-88d1-efe67d78a170 -->

**The choice that determines your complexity**, and it's the first decision in any graph problem:

| | Adjacency matrix | Adjacency list |
|---|---|---|
| Space | $O(V^2)$ | $O(V+E)$ |
| Edge exists? | $O(1)$ | $O(\deg v)$ |
| Iterate neighbours | $O(V)$ | $O(\deg v)$ |
| Best for | **dense**, frequent edge queries | **sparse** — almost everything real |

> **Real graphs are overwhelmingly sparse.** A social network has billions of users and hundreds of friends each, not billions. **Adjacency list is the default**; reach for a matrix only when the graph is dense or you need matrix operations (as in [[dsa/02-data-structures/09-graphs/index|Floyd–Warshall]] or spectral methods).

## Traversal
<!-- bite: 20418dea-1e05-46b5-99c6-ac4d7b2ad095 -->

**BFS** — explore level by level with a queue. **Finds shortest paths in unweighted graphs**, because it reaches every vertex at its minimum edge-distance first. → [[02-breadth-first-search|BFS]]

**DFS** — go deep with a stack or recursion. **Finds cycles, topological order, connected components, and bridges.** → [[01-depth-first-search|DFS]]

**Both are $O(V + E)$** — you touch each vertex and each edge a constant number of times. **That bound is worth internalising**, because it means traversal is essentially free relative to anything more complex.

**Which to use:** BFS when you want *shortest* or *nearest*. DFS when you want *structure* — cycles, ordering, components. **The only difference in the code is queue versus stack**, which is a nice illustration that the data structure is the algorithm.

## The classic problems
<!-- bite: 6426f8af-0498-4532-9d4a-18ea32b41e84 -->

**Shortest path**

| Algorithm | Handles | Complexity |
|---|---|---|
| **BFS** | unweighted | $O(V+E)$ |
| **Dijkstra** | non-negative weights | $O((V+E)\log V)$ |
| **Bellman–Ford** | **negative weights**, detects negative cycles | $O(VE)$ |
| **A\*** | with a heuristic | faster in practice |
| **Floyd–Warshall** | all pairs | $O(V^3)$ |

**Dijkstra fails on negative edges** — it commits to a vertex when first finalised, and a negative edge could improve it later. **This is a real trap**, and Bellman–Ford is the fix. → [[02-dijkstra|Dijkstra]]

**Minimum spanning tree** — Kruskal (sort edges, union-find) or Prim (grow from a vertex). Network design, clustering. → [[06-minimum-spanning-tree|MST]]

**Max flow / min cut** — Ford–Fulkerson, Edmonds–Karp, Dinic. **The max-flow min-cut theorem** says the maximum flow equals the minimum cut capacity, which is a beautiful duality and turns "how much can I push through" into "where's the bottleneck". Bipartite matching reduces to max flow.

**Graph colouring** — assign colours so no adjacent vertices match. **Register allocation in a [[compilers/08-code-generation|compiler]] is graph colouring** on the interference graph. **NP-hard in general** for $k \geq 3$, which is why compilers use heuristics.

**Four colour theorem:** every planar graph is 4-colourable. **The first major theorem proved by computer** (1976), and it caused a genuine philosophical argument about what counts as a proof.

## The hard ones
<!-- bite: a84b25f9-30c0-4d7d-8800-e27a08091fc3 -->

**Where graph theory meets [[theory-of-computation/07-complexity-classes|complexity]]**, and the pairs are instructive:

| Problem | Complexity |
|---|---|
| **Eulerian path** (every *edge* once) | **$O(E)$ — easy** |
| **Hamiltonian path** (every *vertex* once) | **NP-complete** |
| Shortest path | polynomial |
| **Longest simple path** | **NP-hard** |
| 2-colouring (bipartite check) | $O(V+E)$ |
| **3-colouring** | **NP-complete** |

> **These pairs are the best illustration in the subject that tiny changes to a problem statement change everything.** Euler's condition is local and checkable (all degrees even, connected). Hamilton's has no such characterisation, and 250 years of effort haven't found one. **"Edges" vs "vertices", "shortest" vs "longest", "2" vs "3" — each flips a polynomial problem into an intractable one.**

**Travelling salesman** — shortest cycle visiting every vertex. NP-hard, and the canonical hard optimisation problem. Solved in practice by heuristics, LP relaxation, and simulated annealing, not exactly.

**Clique, vertex cover, independent set** — all NP-complete, all reducible to each other, which is exactly what "NP-complete" means. → [[theory-of-computation/07-complexity-classes|Complexity Classes]]

## Where graphs model real systems
<!-- bite: f8a79e36-4553-4988-aafd-51dd1fb97217 -->

**The list is the argument for the domain.**

- **Networks** — routers and links. **Routing protocols are literally running Dijkstra (OSPF) or Bellman–Ford (RIP, BGP's path vector)** on the internet graph → [[networking/04-routing|Routing]]
- **Dependencies** — package managers, build systems, module imports. Cycle detection is why your build tool complains
- **Version control** — [[git/06-how-git-works|git's commit DAG]]. `git log --graph` draws it, merge-base is a lowest-common-ancestor query
- **Compilers** — control flow graphs, call graphs, [[compilers/06-intermediate-representations|SSA]], interference graphs
- **Databases** — query plans are DAGs; deadlock detection is cycle detection in the wait-for graph
- **Distributed systems** — the happens-before relation is a DAG, consensus depends on the connectivity of the node graph → [[architecture/04-distributed-systems/03-time-and-ordering|Time and Ordering]]
- **Social and web graphs** — PageRank is an eigenvector computation on the link graph
- **ML** — computation graphs for autodiff, and graph neural networks operating on the structure directly
- **Robotics** — [[robotics/15-localisation-and-slam|graph-based SLAM]] is literally optimising a pose graph
- **Filesystems** — a tree, except symlinks and hard links make it a general graph, which is why `find` needs cycle protection

## Practical notes
<!-- bite: 415eb460-0d89-4973-bff5-a19e50f3acf9 -->

**Model it as a graph early.** "Is this a graph problem?" is one of the highest-value questions in problem solving — the answer is yes more often than people expect, and once it's yes you have fifty years of algorithms available. → [[problem-solving/thinking-patterns|Thinking Patterns]]

**Ask three questions** to pick your algorithm: directed or not, weighted or not, can weights be negative. **Those three answers determine most of your choice.**

**Watch density.** $O(V^2)$ is fine at $V = 1{,}000$ and hopeless at $V = 10^6$. For large sparse graphs, anything touching all pairs is out.

**Check for cycles before assuming a DAG.** Dependency cycles are common and the failure mode is an infinite loop.

**Disconnected graphs are the case people forget.** Traversal from one vertex doesn't reach everything — loop over all vertices, skipping visited ones, if you need full coverage.

**Real graphs aren't random.** Power-law degree distributions, small-world properties, community structure. **A few vertices have enormous degree**, which breaks average-case analyses and matters for load balancing and cache behaviour.

---

## Related
<!-- bite: b98fd0c0-97e1-4ce9-b4ba-0b05be9b6847 -->
- [[dsa/02-data-structures/09-graphs/index|Graphs (data structure)]] — the implementation view
- [[02-dijkstra|Dijkstra]] · [[01-topological-sort|Topological Sort]] — the algorithms
- [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]] — a graph is a relation
- [[mathematics/02-discrete-math/index|Discrete maths map]]

## About this lesson
<!-- bite: 1cfe7f2f-d800-4733-8b2a-6a9f3cafa72c -->

**Level:** Intermediate. **Covers:** The single most reusable modelling tool in the subject, and the vocabulary behind half the algorithms you already use.
