---
id: fb4a14f2-e228-42c7-a647-ccabee1c283a
---

# Module: Connected Components (How Many Separate Groups Are There?)

**A connected component is a group of vertices that can all reach one another.**

---

## Before you start
<!-- bite: 3af5c232-17bf-49e2-820e-c6df172af840 -->

- You can implement [[01-depth-first-search|DFS]] and [[02-breadth-first-search|BFS]], and know why a graph traversal needs a visited set.
- You know what a **connected component** is — [[02-paths-cycles-and-connectivity|paths, cycles and connectivity]] defines it, along with strong versus weak connectivity.
- You have met [[10-union-find|union-find]], or are willing to meet it here.

**After this lesson you will be able to:**

1. Count components and list their members with **DFS, BFS or union-find**, and say which to use when.
2. Use the counting identity **components = V − (edges that merged something)**.
3. Explain why an isolated vertex is a component, and why forgetting it is the standard off-by-N.
4. Say what changes when the edges are **directed**, and pick weak or strong connectivity deliberately.

**Study route:** read 1–3, answer the prediction in section 4, then run the lab. Section 5 is the one that decides your implementation in a real system.

---

## What connected components are
<!-- bite: 087577c0-f7dc-40f4-bb02-09414610e518 -->

This lesson asks how many separate groups a graph falls into. Teams and the meetings between them. Users and their friendships. Servers and their network links. Pixels and their neighbours. It is the same question every time, it has three standard answers, and **choosing between them is decided by one thing: whether the edges are all known up front.**

## 1. The question, concretely
<!-- bite: ae720aa3-b22b-4d1f-add0-5e9baf22af43 -->

Seven teams. Three meetings happened:

![Seven teams as vertices and three meetings as edges: platform-payments-fraud in blue, design-brand in pink, legal alone in orange and research alone in grey, making 4 components. Legal and research attended nothing.](../../../images/graph-cc-teams.svg)

**How many separate clusters?**

The lab answers it three independent ways and they agree:

```text
   DFS        : 4 clusters
      ['brand', 'design']
      ['fraud', 'payments', 'platform']
      ['legal']
      ['research']
```

## 1. The question: four, not two
<!-- bite: cf5636df-d680-40d2-8a47-57b67ea667f2 -->

The answer surprises most people, and the reason is a matter of definition.

**Four, not two.** `legal` and `research` attended no meetings, and each is a connected component of one.

**That is the most common mistake in this problem**, and it is a mistake of definition rather than of code: a component is a *maximal set of mutually reachable vertices*, and a lone vertex satisfies that trivially. If your answer is driven by iterating over **edges**, isolated vertices are invisible and you will undercount. Iterate over **vertices**.

---

## Terms used here
<!-- bite: 6103a88a-4b14-47a2-9a18-9a90c83c7027 -->

1. **Connected component**: This is a maximal set of vertices that can all reach one another. "Maximal" means you cannot add any other vertex without breaking the property. **Every vertex is in exactly one component**, so the components partition the graph — nothing left over, nothing counted twice.
2. **Isolated vertex**: This is a vertex with no edges. It forms a component by itself.
3. **Flood fill**: This is the technique of starting at one vertex and traversing everything reachable from it, marking as you go. One flood fill discovers exactly one component, so the number of times you must start a fresh one *is* the component count.
4. **Union-find**: This is also known as **disjoint-set union (DSU)**. This is a structure maintaining a partition under two operations: `find` (which group is this in?) and `union` (merge these two groups). See [[10-union-find|union-find]].

## Terms used here: merges, direction and change over time
<!-- bite: 4da0af89-b3f0-4033-bd4c-d54dd5d2e1cd -->

These terms cover edges that merge nothing, directed graphs, and graphs that change.

5. **Redundant edge**: This is an edge whose endpoints are already in the same component. It merges nothing and leaves the count unchanged. **In a graph built only from merging edges, a redundant edge is exactly a cycle.**
6. **Weakly connected**: This describes components of a *directed* graph computed by ignoring edge direction.
7. **Strongly connected**: This describes a set of vertices in a directed graph that can all reach each other **respecting direction**. An **SCC (strongly connected component)** is a maximal such set.
8. **Incremental / dynamic connectivity**: This is the setting where edges arrive over time and you must answer after each one. It is the case that decides between traversal and union-find.

---

## 2. Method one and two: flood fill with DFS or BFS
<!-- bite: 15b1c468-d022-441c-ab5d-3d2a603ce01a -->

**The algorithm is one sentence: loop over every vertex; if it is unvisited, start a traversal from it and mark everything reachable — that is one component.**

```python
def components(graph):
    seen, comps = set(), []
    for start in graph:            # over VERTICES, not edges
        if start in seen:
            continue
        stack, group = [start], []
        seen.add(start)
        while stack:
            u = stack.pop()
            group.append(u)
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(group)
    return comps
```

## 2. Flood fill: BFS instead, and the cost
<!-- bite: 54455108-d20b-4635-b2f1-68ee5db41811 -->

The same loop works with a queue, and it is cheap.

**Swap the stack for a queue and it is BFS** — and the component list is identical, because *which* vertices are reachable does not depend on the order you visit them. The lab confirms DFS and BFS agree on every input.

**Cost:** $O(V + E)$. Every vertex is pushed once and every edge examined twice (once from each end). **You cannot do better** — you have to look at the whole graph to know it is all connected.

**Choose BFS over DFS when** you also want the *distance* between two members — BFS gives the fewest-meetings-apart path for free. Choose DFS when the graph is deep and you want $O(\text{depth})$ memory instead of $O(\text{width})$ — but note [[01-depth-first-search|recursive DFS dies at about 1,000 frames]], so use the explicit-stack form above on anything large.

---

## 3. Method three: union-find, and the counting identity
<!-- bite: 98df1536-8842-412b-bf01-e8e49498a18a -->

Union-find answers the same question without traversing anything.

**Start by assuming nothing is connected: $V$ components, everyone alone. Then process the edges. Each edge either joins two different groups — count drops by one — or joins two vertices already together, and changes nothing.**

The lab traces it:

```text
   start: 7 components
      platform -- payments  merged                       -> 6 components
      payments -- fraud     merged                       -> 5 components
        design -- brand     merged                       -> 4 components
      payments -- platform  redundant (already together) -> 4 components
```

Giving the identity worth remembering:

$$\text{components} = V - (\text{number of edges that actually merged two groups})$$

$7 - 3 = 4$. ✓

## 3. Union-find: two answers for free
<!-- bite: 31d07187-4e97-4852-8c20-fa8b36146245 -->

**Two things fall out of the same counter at no extra cost:**

1. **Cycle detection.** A redundant edge in an undirected graph means its endpoints were already connected, so adding it closes a cycle. `union` returning `False` *is* "this edge creates a cycle" — which is exactly how [[06-minimum-spanning-tree|Kruskal's algorithm]] avoids them.
2. **"Is this a tree?"** A graph is a tree iff it is connected and has $V-1$ edges — that is, the count reaches 1 and every edge merged.

**Cost:** with path compression and union by rank, effectively $O(\alpha(V))$ per operation — [[02-amortized-analysis|an amortised result that needs a potential argument to prove]], and below 5 for any $V$ that will ever exist.

---

## Seeing union-find merge the teams
<!-- bite: f88a4c5e-8884-4a18-b6d1-6a3e75b21edc -->

Each frame adds one edge from the trace above. Every component has one colour, and the new edge is orange. In the last frame payments–platform joins two teams that are already the same colour, so it is drawn dashed red and the count stays at 4.

![Union-find on the teams, one frame per edge: start with 7 components; platform-payments merges (6); payments-fraud merges (5); design-brand merges (4); payments-platform is redundant, shown dashed red, and the count stays 4.](../../../images/graph-cc-union-steps.svg)

## 4. Which method, and why it is not a matter of taste
<!-- bite: bc8d8646-7ce4-4e0e-8174-4309b97d5f62 -->

> **Predict before reading on.** 2,000 teams. Meetings arrive one at a time, and after each one you must report the current number of clusters. **Is re-running DFS after each meeting acceptable, and roughly how much slower is it than union-find?**

The lab measures it over 600 arriving edges:

```text
     union-find (incremental) : 0.0026s
     DFS re-run each time     : 1.2407s
     same answers throughout  : True
     ratio                    : 486x
```

**Around 500×, and the gap grows with both $V$ and the number of edges**, because re-running DFS is $O(V+E)$ *per edge* — $O(E(V+E))$ overall — while union-find pays $O(\alpha(V))$ per edge and never recomputes anything.

## 4. Which method: the decision table
<!-- bite: d79fbbf4-f4c1-4bf4-a377-3336c37349c5 -->

This table says which method to use in each situation.

**This is the decision, and it is structural rather than aesthetic:**

| Situation | Use | Why |
| :--- | :--- | :--- |
| All edges known, one answer needed | **DFS or BFS** | $O(V+E)$, simplest code, gives you the members directly |
| Edges **arrive over time** | **union-find** | incremental; no recomputation |
| Need the path between two vertices | **BFS** | fewest edges apart, for free |
| On a grid | **DFS/BFS flood fill** | neighbours are computed, not stored |
| Edges are also **removed** | **neither** | see below |

**The last row is the real limitation.** Union-find cannot un-merge — there is no `split` operation, because path compression has destroyed the information about *which* edge joined what. If edges can disappear, you are in **dynamic connectivity**, which needs considerably heavier machinery (link-cut trees, or Euler tour trees) or a rebuild from scratch.

---

## 5. Directed edges: two different answers to "connected"
<!-- bite: def0255e-46fe-497f-af30-0888a38cbdc2 -->

If meetings are directed — *A invited B* rather than *A and B met* — then "connected" splits into two genuinely different questions.

The lab runs both on `a→b, b→c, c→a, c→d, d→e, e→d`:

```text
   weakly connected components  (ignore direction): 1
      ['a', 'b', 'c', 'd', 'e']

   strongly connected components (mutual reachability): 2
      ['a', 'b', 'c']
      ['d', 'e']
```

**Ignoring direction, it is one blob. Respecting direction, `d` and `e` can be reached from `a`, `b`, `c` but cannot get back** — so they form a separate SCC.

## 5. Directed edges: which one you want
<!-- bite: df00f1df-68b5-4cd2-942b-1f403b947874 -->

Picking weak or strong components depends on the question you are asking.

**Which one you want is a modelling question, not an algorithmic one.** "Which teams share information at all?" is weak connectivity. "Which teams can all reach each other?" is strong. Asking for "the connected components" of a directed graph without saying which is ambiguous, and it is a reasonable thing to ask an interviewer to clarify.

**Weak components** are just the undirected algorithm on the underlying undirected graph. **SCCs** need [[03-traversal-trees-and-edge-classification|finish times]]: Kosaraju's algorithm runs a DFS to order vertices by decreasing finish time, then a second DFS on the *reversed* graph, and each tree of that second forest is one SCC. Both are $O(V+E)$.

---

## Seeing weak and strong components
<!-- bite: 7dd9b820-3513-4e93-8216-3e6c31e2ab79 -->

This is the same directed graph twice. Ignoring the arrows, everything is one colour. Following the arrows, d and e get their own colour, because no arrow leads from them back to c.

![The directed graph a to b to c to a, c to d, and d and e pointing at each other, drawn twice. Top, weakly connected: all five vertices one colour. Bottom, strongly connected components: a, b, c in blue and d, e in green, because d and e cannot get back to c.](../../../images/graph-cc-weak-strong.svg)

## 6. Worked example — complete runnable lab
<!-- bite: afdaabcf-8d8a-4013-bd28-5c5c81de8585 -->

Save as `connected_components.py`. Standard library only. All three methods are cross-checked against each other on 400 random graphs.

```python
"""Counting clusters: teams as vertices, meetings as edges.

Three ways to answer 'how many separate groups are there, and who is in each',
all cross-checked against one another.

Run:  python3 connected_components.py
"""

import random
import time
from collections import deque

# Teams, and the meetings that happened between them.
TEAMS = ["platform", "payments", "fraud", "design", "brand", "legal", "research"]
MEETINGS = [
    ("platform", "payments"),
    ("payments", "fraud"),
    ("design", "brand"),
]
# legal and research attended no meetings at all.


def build(vertices, edges):
    g = {v: set() for v in vertices}
    for a, b in edges:
        g[a].add(b)
        g[b].add(a)
    return g


# ------------------------------------------------------------ 1. DFS flood fill
def components_dfs(graph):
    seen, comps = set(), []
    for start in graph:
        if start in seen:
            continue
        stack, group = [start], []
        seen.add(start)
        while stack:
            u = stack.pop()
            group.append(u)
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(sorted(group))
    return sorted(comps)


# ------------------------------------------------------------ 2. BFS flood fill
def components_bfs(graph):
    seen, comps = set(), []
    for start in graph:
        if start in seen:
            continue
        q, group = deque([start]), []
        seen.add(start)
        while q:
            u = q.popleft()
            group.append(u)
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        comps.append(sorted(group))
    return sorted(comps)


# --------------------------------------------------------------- 3. union-find
class UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}
        self.count = len(items)          # every vertex starts as its own component

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path compression
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                 # already together: this edge is redundant
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.count -= 1                  # two groups became one
        return True


def components_union_find(vertices, edges):
    uf = UnionFind(vertices)
    for a, b in edges:
        uf.union(a, b)
    groups = {}
    for v in vertices:
        groups.setdefault(uf.find(v), []).append(v)
    return sorted(sorted(g) for g in groups.values()), uf.count


# ------------------------------------------------- directed: weak vs strong
def weakly_connected(vertices, directed_edges):
    return components_dfs(build(vertices, directed_edges))


def strongly_connected(vertices, directed_edges):
    """Kosaraju: DFS by finish time, then DFS on the reversed graph."""
    adj = {v: [] for v in vertices}
    rev = {v: [] for v in vertices}
    for a, b in directed_edges:
        adj[a].append(b)
        rev[b].append(a)

    seen, order = set(), []

    def visit(u):
        stack = [(u, iter(adj[u]))]
        seen.add(u)
        while stack:
            node, it = stack[-1]
            advanced = False
            for v in it:
                if v not in seen:
                    seen.add(v)
                    stack.append((v, iter(adj[v])))
                    advanced = True
                    break
            if not advanced:
                order.append(stack.pop()[0])

    for v in vertices:
        if v not in seen:
            visit(v)

    seen2, comps = set(), []
    for v in reversed(order):
        if v in seen2:
            continue
        stack, group = [v], []
        seen2.add(v)
        while stack:
            u = stack.pop()
            group.append(u)
            for w in rev[u]:
                if w not in seen2:
                    seen2.add(w)
                    stack.append(w)
        comps.append(sorted(group))
    return sorted(comps)


def main():
    graph = build(TEAMS, MEETINGS)

    print("=" * 76)
    print("1. THE QUESTION: which teams are connected, and how many clusters?")
    print("=" * 76)
    print(f"\n   teams    : {TEAMS}")
    print(f"   meetings : {MEETINGS}")
    print("\n   platform --- payments --- fraud        design --- brand")
    print("\n   legal        research        (attended nothing)")

    dfs = components_dfs(graph)
    bfs = components_bfs(graph)
    uf, uf_count = components_union_find(TEAMS, MEETINGS)

    print(f"\n   DFS        : {len(dfs)} clusters")
    for g in dfs:
        print(f"      {g}")
    print(f"\n   all three methods agree: {dfs == bfs == uf}")
    print(f"   union-find's running counter: {uf_count}")

    print("\n   -> note legal and research are each a cluster of ONE. A vertex with")
    print("      no edges is still a connected component, and forgetting that is")
    print("      the most common off-by-N in this problem.")

    print("\n" + "=" * 76)
    print("2. THE COUNTING SHORTCUT")
    print("=" * 76)
    print("\n   Start with V components -- everyone alone. Every edge that joins two")
    print("   DIFFERENT groups reduces the count by one. Edges inside a group change")
    print("   nothing.")
    uf2 = UnionFind(TEAMS)
    count = len(TEAMS)
    print(f"\n   start: {count} components")
    for a, b in MEETINGS:
        merged = uf2.union(a, b)
        count = uf2.count
        note = "merged" if merged else "redundant (already together)"
        print(f"     {a:>9} -- {b:<9} {note:<28} -> {count} components")
    extra = ("payments", "platform")
    merged = uf2.union(*extra)
    print(f"     {extra[0]:>9} -- {extra[1]:<9} "
          f"{'redundant (already together)' if not merged else 'merged':<28} -> {uf2.count} components")
    print("\n   -> components = V - (number of edges that actually merged something)")
    print(f"      {len(TEAMS)} teams - 3 merging meetings = {len(TEAMS) - 3} clusters")

    print("\n" + "=" * 76)
    print("3. WHICH METHOD TO USE")
    print("=" * 76)
    print("""
   all edges known up front, one answer   -> DFS or BFS, O(V+E), simplest
   edges ARRIVE over time                 -> union-find, O(alpha(V)) per edge
   need the actual path between two teams -> BFS (fewest meetings apart)
   need it on a grid                      -> DFS/BFS flood fill
   edges also get REMOVED                 -> neither; union-find cannot un-merge""")

    print("\n   The incremental case, measured -- 2,000 teams, edges arriving one")
    print("   at a time, recounting after each:")
    n = 2000
    random.seed(1)
    verts = list(range(n))
    arriving = [(random.randrange(n), random.randrange(n)) for _ in range(600)]

    t0 = time.perf_counter()
    uf3 = UnionFind(verts)
    uf_counts = []
    for a, b in arriving:
        uf3.union(a, b)
        uf_counts.append(uf3.count)
    t_uf = time.perf_counter() - t0

    t0 = time.perf_counter()
    dfs_counts, sofar = [], []
    for a, b in arriving:
        sofar.append((a, b))
        dfs_counts.append(len(components_dfs(build(verts, sofar))))
    t_dfs = time.perf_counter() - t0

    print(f"     union-find (incremental) : {t_uf:.4f}s")
    print(f"     DFS re-run each time     : {t_dfs:.4f}s")
    print(f"     same answers throughout  : {uf_counts == dfs_counts}")
    print(f"     ratio                    : {t_dfs / t_uf:.0f}x")
    print("   -> (timings vary by machine; the AGREEMENT is the part that reproduces)")

    print("\n" + "=" * 76)
    print("4. DIRECTED MEETINGS: 'attended' is not always mutual")
    print("=" * 76)
    directed = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d"), ("d", "e"), ("e", "d")]
    verts2 = ["a", "b", "c", "d", "e"]
    print(f"\n   directed edges: {directed}")
    weak = weakly_connected(verts2, directed)
    strong = strongly_connected(verts2, directed)
    print(f"\n   weakly connected components  (ignore direction): {len(weak)}")
    for g in weak:
        print(f"      {g}")
    print(f"\n   strongly connected components (mutual reachability): {len(strong)}")
    for g in strong:
        print(f"      {g}")
    print("\n   -> ignoring direction, everything is one blob. Respecting it, you")
    print("      cannot get back from d/e to a/b/c, so they are separate SCCs.")
    print("   -> 'are these teams connected?' has two different answers, and which")
    print("      one you want depends on whether the relation is symmetric.")

    print("\n" + "=" * 76)
    print("5. CROSS-CHECK ON RANDOM GRAPHS")
    print("=" * 76)
    bad = 0
    for t in range(400):
        random.seed(t + 31)
        k = random.randint(1, 12)
        vs = list(range(k))
        es = [(random.randrange(k), random.randrange(k))
              for _ in range(random.randint(0, 15))]
        a = components_dfs(build(vs, es))
        b = components_bfs(build(vs, es))
        c, cnt = components_union_find(vs, es)
        if not (a == b == c and len(a) == cnt):
            bad += 1
    print(f"\n   DFS, BFS and union-find agreed on {400 - bad}/400 random graphs,")
    print("   including the component COUNT from union-find's running counter.")


if __name__ == "__main__":
    main()
```

## 6. Worked example: what it prints
<!-- bite: 7be1c35b-592e-46b0-8e04-e6a08088c0f2 -->

When you run the lab, it prints this, block by block.

Generated by running the file above. The timing lines in block 3 are machine-dependent; every other number reproduces, and the lab says so itself:

```text
============================================================================
1. THE QUESTION: which teams are connected, and how many clusters?
============================================================================

   teams    : ['platform', 'payments', 'fraud', 'design', 'brand', 'legal', 'research']
   meetings : [('platform', 'payments'), ('payments', 'fraud'), ('design', 'brand')]

   platform --- payments --- fraud        design --- brand

   legal        research        (attended nothing)

   DFS        : 4 clusters
      ['brand', 'design']
      ['fraud', 'payments', 'platform']
      ['legal']
      ['research']

   all three methods agree: True
   union-find's running counter: 4

   -> note legal and research are each a cluster of ONE. A vertex with
      no edges is still a connected component, and forgetting that is
      the most common off-by-N in this problem.

============================================================================
2. THE COUNTING SHORTCUT
============================================================================

   Start with V components -- everyone alone. Every edge that joins two
   DIFFERENT groups reduces the count by one. Edges inside a group change
   nothing.

   start: 7 components
      platform -- payments  merged                       -> 6 components
      payments -- fraud     merged                       -> 5 components
        design -- brand     merged                       -> 4 components
      payments -- platform  redundant (already together) -> 4 components

   -> components = V - (number of edges that actually merged something)
      7 teams - 3 merging meetings = 4 clusters

============================================================================
3. WHICH METHOD TO USE
============================================================================

   all edges known up front, one answer   -> DFS or BFS, O(V+E), simplest
   edges ARRIVE over time                 -> union-find, O(alpha(V)) per edge
   need the actual path between two teams -> BFS (fewest meetings apart)
   need it on a grid                      -> DFS/BFS flood fill
   edges also get REMOVED                 -> neither; union-find cannot un-merge

   The incremental case, measured -- 2,000 teams, edges arriving one
   at a time, recounting after each:
     union-find (incremental) : 0.0026s
     DFS re-run each time     : 1.2407s
     same answers throughout  : True
     ratio                    : 486x
   -> (timings vary by machine; the AGREEMENT is the part that reproduces)

============================================================================
4. DIRECTED MEETINGS: 'attended' is not always mutual
============================================================================

   directed edges: [('a', 'b'), ('b', 'c'), ('c', 'a'), ('c', 'd'), ('d', 'e'), ('e', 'd')]

   weakly connected components  (ignore direction): 1
      ['a', 'b', 'c', 'd', 'e']

   strongly connected components (mutual reachability): 2
      ['a', 'b', 'c']
      ['d', 'e']

   -> ignoring direction, everything is one blob. Respecting it, you
      cannot get back from d/e to a/b/c, so they are separate SCCs.
   -> 'are these teams connected?' has two different answers, and which
      one you want depends on whether the relation is symmetric.

============================================================================
5. CROSS-CHECK ON RANDOM GRAPHS
============================================================================

   DFS, BFS and union-find agreed on 400/400 random graphs,
   including the component COUNT from union-find's running counter.
```

---

## 7. Common pitfalls and traps
<!-- bite: d0fc6f75-6046-4a82-bec3-0902ddfc5b65 -->

1. **Iterating over edges instead of vertices.** Isolated vertices have no edges, so they never appear, and you undercount. The lab's `legal` and `research` exist only because the loop runs over vertices.
2. **Forgetting that a lone vertex is a component.** Same bug, stated as a definition error. Seven teams and three meetings give **four** clusters, not two.
3. **Recursive DFS on a large graph.** [[01-depth-first-search|About 1,000 frames in CPython]]; a 5,000-vertex chain is one component and one `RecursionError`. Use the explicit stack.
4. **Re-running a traversal per edge in an incremental setting.** Measured at ~500× slower than union-find, and it degrades further as the graph grows.

## 7. Common pitfalls and traps: union-find and direction
<!-- bite: c6d8ec37-dd1b-461a-96f2-009152c5c98b -->

The last four traps are about union-find's limits and about direction.

5. **Expecting union-find to handle deletions.** There is no un-merge. Edge removal is dynamic connectivity, which is a different and much harder problem.
6. **Using union-find when you need the actual members and never get another edge.** It works, but you must group by root afterwards; a single DFS hands you the groups directly and is simpler.
7. **Saying "connected components" of a directed graph without qualifying it.** Weak and strong give different answers — 1 versus 2 in the lab. Decide which the problem means.
8. **Counting a redundant edge as a merge.** `union` must report whether it actually merged; incrementing blindly breaks both the count and the cycle detection built on it.

---

## Check your understanding
<!-- bite: 7a2a3657-8f54-4082-9517-1b6c831f3f8e -->

Try each one before you open the answer.

1. <!-- q: exact id="42c5ad71" answer="4" -->
   Seven teams hold three meetings: platform–payments, payments–fraud and design–brand. Legal and research attend nothing. How many separate clusters (connected components) are there?

   <details><summary>Answer</summary>

   4: {platform, payments, fraud}, {design, brand}, {legal} and {research}. A vertex with no edges is a component on its own; forgetting that is the classic undercount.

   </details>

2. <!-- q: mcq id="078c1ab4" -->
   Why do DFS and BFS always find exactly the same components?

   - [x] A component is defined by which vertices can reach each other, which does not depend on visit order
   - [ ] Because both use a queue
   - [ ] They don't; BFS finds more
   - [ ] Because both sort the vertices first

   <details><summary>Answer</summary>

   Reachability is a fact about the graph. Both traversals reach everything connected to the start and nothing else; only the order inside each component differs.

   </details>

3. <!-- q: mcq id="f80dbd7c" -->
   Edges arrive one at a time and after each you must report the current number of components. Which approach fits?

   - [ ] Re-run DFS over the whole graph after every edge
   - [x] Union-find, adding each edge with one union
   - [ ] BFS from every vertex after every edge
   - [ ] Sort the edges first

   <details><summary>Answer</summary>

   Re-running a traversal costs O(V + E) per edge. Union-find handles each new edge in nearly constant amortised time; the lesson measured it about 500 times faster. It cannot handle edge deletions, though.

   </details>

4. <!-- q: mcq id="b3f2bf13" -->
   In an undirected graph, `union(a, b)` finds that a and b are already in the same set. What does that tell you?

   - [ ] There is an error in the data
   - [x] A path already joins them, so this edge closes a cycle and merges nothing
   - [ ] a and b are the same vertex
   - [ ] The component count drops by one

   <details><summary>Answer</summary>

   The edge is redundant: the count stays the same, and adding it creates a cycle. That is how union-find doubles as a cycle detector.

   </details>

5. <!-- q: gap id="b08a576a" answers="1;2" -->
   Fill in the gaps. A directed graph has the edges a→b, b→c, c→a, c→d, d→e, e→d. It has ___ weakly connected component(s) and ___ strongly connected component(s).

   <details><summary>Answer</summary>

   1 weak and 2 strong. Ignoring direction everything is joined. Respecting direction, {a, b, c} reach each other and {d, e} reach each other, but d and e can't get back to c.

   </details>

6. <!-- q: open id="a03c0a99" -->
   A component-counting function loops over the edge list and runs a traversal from each edge's endpoints. Why does it give the wrong answer, and what is the fix?

   <details><summary>Answer</summary>

   Isolated vertices have no edges, so they never appear in the edge list and are never counted. Loop over every vertex instead, starting a traversal from each one that is not yet visited.

   </details>

## Check your understanding: worked problems
<!-- bite: 268600ba-efc8-4433-ac75-e26fccf52b5c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="50463313" answer="4" -->
   A graph has vertices 1 to 9 and the undirected edges 1–2, 2–3, 4–5, 3–1, 6–7, 5–4, 7–8. How many connected components does it have?

   <details><summary>Answer</summary>

   4: {1, 2, 3}, {4, 5}, {6, 7, 8} and {9}. Vertex 9 has no edges, so it is a component by itself.

   </details>

2. <!-- q: gap id="19670d8b" answers="5;2" -->
   Fill in the gaps. Union-find starts with vertices 1 to 9, each alone, and processes the edges 1–2, 2–3, 4–5, 3–1, 6–7, 5–4, 7–8 in that order. ___ of the edges merge two groups, and ___ are redundant.

   <details><summary>Answer</summary>

   5 merge and 2 are redundant. 3–1 joins vertices already connected through 2, and 5–4 repeats 4–5. Components = 9 − 5 = 4.

   </details>

3. <!-- q: exact id="fe4ca0e1" answer="6" -->
   A graph has 10 vertices. Union-find processes 7 edges, and 3 of them turn out to be redundant. How many components are there at the end?

   <details><summary>Answer</summary>

   6. Only 7 − 3 = 4 edges merged anything, and components = V − merges = 10 − 4 = 6.

   </details>

4. <!-- q: sketch id="273033d9" -->
   A graph has the vertices A, B, C, D, E, F, G and H. Union-find processes these edges in order: A–B, C–D, B–C, E–F, A–D. Draw the graph on paper, colour (or circle) each connected component, and mark the one edge that union-find finds redundant. How many components are there?

   <details><summary>Answer</summary>

   ![Answer: four components, {A, B, C, D} in blue, {E, F} in green, G alone and H alone. The edge A-D is dashed red because A and D were already connected through B and C.](../../../images/graph-sketch-components.svg)

   What to check:
   - There are 4 components: {A, B, C, D}, {E, F}, {G} and {H}.
   - G and H are drawn as components of their own, even with no edges.
   - A–D is the redundant edge: by then A–B–C–D are already joined, so it closes a cycle.
   - The count matches 8 vertices − 4 merging edges = 4.

   </details>

## 9. Practice — independent task
<!-- bite: f265450d-c899-4445-93f9-a94a21910c7e -->

**Part 1 — three implementations.** `components(vertices, edges)` returning the groups, via DFS, BFS and union-find. Assert all three agree on 500 random graphs **including graphs with isolated vertices, self-loops and parallel edges** — each of which breaks a naive implementation differently.

**Part 2 — the identity.** Instrument union-find to count merging versus redundant edges. Verify `components == V - merges` on every test graph, and confirm that the redundant count equals the number of independent cycles ($E - V + \text{components}$, the cycle rank).

**Part 3 — the incremental measurement.** Reproduce the lab's comparison at $V \in \{100, 1000, 10000\}$. Plot or tabulate the ratio and state how it scales. **Predict the trend before measuring.**

## 9. Practice: parts 4 to 6
<!-- bite: 93b0815c-93fe-4e5a-b795-ec1b794bd400 -->

The next three parts take the problem to grids, directed graphs and deletions.

**Part 4 — on a grid.** "Number of islands": count connected regions of `1`s in a grid of `0`/`1`, 4-connected. Do it by flood fill **and** by union-find over cell indices. Then the follow-up that decides the method: **islands are added one at a time and you must report the count after each** — say which implementation you would ship and why.

**Part 5 — directed.** Implement weakly connected components and Kosaraju's SCC. On 300 random directed graphs assert `#SCC >= #weak`, and that condensing the SCCs yields a graph with no directed cycle. **Explain in one sentence why that inequality must hold.**

**Part 6 — the limitation.** Attempt to support edge *removal* with union-find. Document precisely where it breaks, then implement the naive alternative (rebuild and re-traverse) and measure what it costs.

## 9. Practice: edge cases and when you are done
<!-- bite: 3e3405bf-d21e-46e4-9b86-5978a679db2b -->

Test your code on these awkward inputs before you call the task finished.

**Edge cases:** the empty graph; one vertex, no edges; every vertex isolated; a complete graph; a self-loop; parallel edges; a graph that is already one component.

**Done when:** part 1 agrees on all 500 graphs including the awkward ones; part 2's identity holds everywhere; part 3's trend matches your prediction; part 4 has a defended choice; part 5's assertions pass with the inequality explained; and part 6 documents the break point with a measurement.

Then find it worked: [[090-number-of-connected-components|Number of Connected Components]], [[080-number-of-islands|Number of Islands]], [[091-graph-valid-tree|Graph Valid Tree]], [[089-redundant-connection|Redundant Connection]].

---

## Before moving on
<!-- bite: f34f6787-ab3f-4acb-a092-e779f1366818 -->

You can count components and list their members three ways, use the counting identity, explain why an isolated vertex counts, and choose weak or strong connectivity for a directed graph.

**Recap:** a connected component is a maximal mutually-reachable set, and the components **partition** the vertices — so **iterate over vertices, not edges**, or isolated vertices vanish and you undercount (seven teams, three meetings, **four** clusters). **Flood fill** with DFS or BFS is $O(V+E)$, gives the members directly, and both orders produce identical components because reachability does not depend on visit order. **Union-find** starts at $V$ components and decrements on every merging edge, giving **components = V − merges**; a non-merging edge is exactly a cycle, which is how Kruskal's rejects them. **The choice is structural:** all edges known up front → traversal; edges arriving over time → union-find, measured ~500× faster; edges being **removed** → neither, that is dynamic connectivity. For directed graphs, **weak** ignores direction and **strong** requires mutual reachability — 1 component versus 2 on the lab's graph — and SCCs need finish times, via Kosaraju's two passes.

**Next:** [[01-topological-sort|Topological Sort]] — the next-simplest thing you can compute from a traversal, and the first that needs the graph to be acyclic.

---

## Related
<!-- bite: 2b72ac4f-53f0-4d65-9155-f5129f95e73f -->

- [[02-paths-cycles-and-connectivity|Paths, Cycles and Connectivity]] — where component, weak and strong are defined
- [[01-depth-first-search|DFS]] · [[02-breadth-first-search|BFS]] — the two traversals this is the first application of
- [[10-union-find|Union-Find]] — the structure, its complexity, and path compression
- [[06-minimum-spanning-tree|Minimum Spanning Tree]] — Kruskal's, which is this cycle check plus a sort
- [[02-amortized-analysis|Amortised Analysis]] — why union-find is $O(\alpha(V))$ and why only a potential argument proves it
- [[03-traversal-trees-and-edge-classification|Traversal Trees and Edge Classification]] — the finish times SCCs are built on
- [[06-algorithms/index|the graph algorithms index]]

## About this lesson
<!-- bite: 9805bac1-2893-4bd3-9674-6476c254d312 -->

**Level:** Intermediate. **Covers:** The simplest question you can ask about a graph, and the one asked most often in practice: **given these things and the connections between them, how many separate clusters are there, and who is in each?**
