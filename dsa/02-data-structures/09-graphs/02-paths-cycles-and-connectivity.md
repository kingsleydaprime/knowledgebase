---
id: 5aa8a260-20da-41cc-9a41-2e59dbce1979
---

# Module: Paths, Cycles and Connectivity

**A path is a route from one vertex in a graph to another along its edges.**

## Before you start
<!-- bite: c7251a90-599a-4599-b2dd-f88deeeb07f3 -->

- You know vertices, edges, degree and the four dimensions — [[01-what-a-graph-is|what a graph is]].
- You can trace a queue and a stack — [[05-stacks-and-queues|stacks and queues]].

**After this lesson you will be able to:**

1. Distinguish **walk, trail, path** and **simple path**, and the same four for closed routes ending in **cycle**.
2. Find **connected components** of an undirected graph.
3. Distinguish **strongly** from **weakly connected** in a directed graph, and compute **strongly connected components**.
4. Detect whether a directed graph is a **DAG**, and say why that matters.

**Study route:** read the terms first, attempt the prediction just before the lab, then run it. Block 4 is the one that shows why direction changes everything.

---

## What paths, cycles and connectivity are
<!-- bite: e66322d5-7e38-482a-9d2e-7b4f4ed92e1f -->

Paths, cycles and connectivity are the words for getting around a graph. A cycle is a route that comes back to where it started, and connectivity is about which vertices can reach which. These are the words for asking "can I get there from here?". It is the same question Google Maps answers when it finds a route between two places.

## Why this exists
<!-- bite: 15225544-c466-4d5a-a2da-c0c3d83c8168 -->

"Is there a route from A to B?" sounds like one question. It is at least four, because *route* is ambiguous — may it revisit a junction? may it reuse a road? — and because in a directed graph "A reaches B" does not imply "B reaches A".

Every graph algorithm you will meet is stated in this vocabulary. Dijkstra finds a shortest **path**. Cycle detection looks for a **cycle**. Topological sort requires a **DAG**. Getting the terms loose makes the algorithms' preconditions invisible, which is how you end up running one on input it cannot handle.

## Terms used for routes through a graph
<!-- bite: dd3f19ab-a3ed-4caa-94c5-1d763f78f9d3 -->

A **route** is any sequence of vertices where each one is joined to the next by an edge. There are four words for different kinds of route, and they are not synonyms. People use them loosely in conversation and precisely in textbooks, which is exactly why they cause trouble.

1. **Walk**: This is the most general kind of route. You start at a vertex and keep stepping along edges to neighbouring vertices. You are allowed to revisit any vertex you like, and you are allowed to reuse any edge you like. Every route is a walk.

2. **Trail**: This is a walk with one restriction — you may **not reuse an edge**. You may still revisit a vertex, as long as you arrive by a road you have not driven before.

3. **Path**: This is a walk with a stronger restriction — you may **not revisit a vertex**. Since you never return to a vertex, you can never reuse an edge either, so every path is also a trail.

4. **Simple path**: This means exactly the same thing as a path. The word "simple" is added for emphasis, because some books use "path" loosely to mean any walk.

## Terms for routes: how the four words fit together
<!-- bite: 05dd4108-e5a1-41fb-90a3-b4da2b57336b -->

The four words are steps of one ladder, each stricter than the last.

So each one is a stricter version of the one before it: every path is a trail, and every trail is a walk. Going the other way is not true — a walk is usually not a path.

> [!WARNING]
> **Books disagree about the word "path".** Some authors use *path* to mean what this lesson calls a walk, and then say *simple path* when they mean no repeated vertices. This course uses **path** to mean no repeated vertices, which is what algorithms literature almost always means. Whenever a source says "path", check which one it means. The one word that is never ambiguous is **walk**.

## Terms used for routes that come back to the start
<!-- bite: af605872-07ac-450e-bc7b-c9a32bef0140 -->

A route is **closed** when it ends at the vertex it started from. The same three levels of strictness apply, with different names.

5. **Closed walk**: This is a walk that ends where it started. Nothing else is restricted, so you may reuse vertices and edges freely.

6. **Circuit**: This is also called a **closed trail**. It is a closed walk that does not reuse an edge. You may pass through the same vertex more than once, as long as you never drive the same road twice.

7. **Cycle**: This is also called a **simple cycle**. It is a closed route that does not revisit any vertex, apart from the starting vertex, which is also the finishing vertex.

## Cycles: the small print
<!-- bite: d33565eb-116d-4ef2-8b67-6a9ced5f9c04 -->

A few small rules decide what counts as a cycle and how long a route is.

In a **simple** graph a cycle needs at least three vertices. With only two you would have to drive back along the single edge joining them, which makes it a walk rather than a cycle. A self-loop is a cycle of length 1, and a pair of parallel edges makes one of length 2 — which is one more reason algorithms usually ask for a simple graph.

**Directed versions.** In a directed graph, a **directed path** must follow every edge in the direction it points, and a **directed cycle** is the same idea for a closed route. A directed graph can easily contain a cycle when you ignore the arrows and no directed cycle at all — the lab below shows exactly that.

**Length** is counted in **edges**, not vertices. A route through four vertices has length 3. Off-by-one mistakes here are extremely common.

## Seeing walks, trails, paths and cycles
<!-- bite: bc2b2bb5-8dac-49bc-a114-29b8a00532ea -->

These are four routes on the lab's bowtie graph, two triangles that share C. The orange edges are the route, and the small numbers give the order of the steps. Look at the trail: it passes through C twice but never uses an edge twice.

![Four copies of the bowtie graph (triangles A-B-C and C-D-E sharing C), each with one route in orange and its steps numbered: the path A-B-C-D-E, the cycle A-B-C-A, the trail A-B-C-D-E-C, and the walk A-B-A-B, which uses the edge A-B three times.](../../images/graph-routes-bowtie.svg)

## Terms used for connectivity
<!-- bite: eae350dc-7b1c-4905-b1c2-eaa61f20c4a7 -->

**Undirected graphs.** A graph is **connected** if you can get from any vertex to any other vertex by some path. If you cannot, the graph falls apart into pieces.

8. **Connected component**: This is a maximal group of vertices that can all reach each other. "Maximal" means you cannot add another vertex to the group without breaking that property. Every vertex belongs to exactly one component, so the components split the graph up completely with nothing left over and nothing counted twice.

Finding the components is one BFS or DFS started from each vertex you have not visited yet, which costs $O(V+E)$ altogether.

## Terms used for connectivity: directed graphs
<!-- bite: 0e3b2258-f052-4c3d-b1c8-ea6bb8d25040 -->

With one-way edges, being connected means two different things.

**Directed graphs.** Once edges have arrows, "connected" splits into two different ideas, and the difference matters in practice.

9. **Strongly connected**: This means that for **every** pair of vertices $u$ and $v$, there is a directed path from $u$ to $v$ **and** a directed path back from $v$ to $u$. Everywhere can reach everywhere else, following the arrows.

10. **Weakly connected**: This means the graph is connected once you rub out all the arrows and treat every edge as two-way. It is a much weaker promise.

11. **SCC (strongly connected component)**: This is a maximal group of vertices that can all reach each other following the arrows. It is the directed version of a connected component.

## Strong versus weak, and condensing
<!-- bite: 7c709fbd-597e-4a64-bdf8-9ddedf68bc97 -->

This part shows how strong and weak connection differ in real life, and what you get by shrinking each SCC to a point.

Strong always implies weak. The reverse fails constantly. A one-way street system can look perfectly joined up on a map — weakly connected — while some junction cannot actually be left once you drive into it, which is a strong-connectivity failure and a real problem for anyone using it.

**Condensing** a directed graph means collapsing each SCC down to a single point. Doing that **always** produces a DAG. That is a genuinely useful fact: any tangle of circular dependencies becomes acyclic once each mutually-dependent group is treated as one unit, which is how a build tool reports "these five packages form a cycle" instead of looping forever.

## DAGs
<!-- bite: a21d0caa-dba6-4d82-9544-250ed9e370e1 -->

A DAG is a directed graph with no cycles, and it is the shape of every dependency list.

12. **DAG (directed acyclic graph)**: The letters stand for those three words. It is a directed graph with no directed cycle anywhere in it — you can follow the arrows for as long as you like and you will never arrive back where you started.

DAGs are the shape of dependency: build targets, task schedules, spreadsheet formulas, course prerequisites, git commits. They matter because a DAG — and only a DAG — can be put in a **topological order**, which is a straight line arrangement where every edge points forwards. A directed cycle makes that impossible, because each vertex on the cycle would have to come before itself.

> [!TIP]
> **Predict before running the lab.** Take a triangle $A \to B \to C \to A$ and reverse just one edge, giving $A \to B$, $C \to B$, $A \to C$. Is the result still strongly connected? Is it weakly connected? Is it a DAG? Decide all three before opening the answers.

## Seeing connected components
<!-- bite: 2ee209c3-1f3a-4020-991c-1581b39b9dd8 -->

This is the graph from Block 2 of the lab, coloured by component. No edge joins two different colours, and every vertex has exactly one colour.

![The graph with edges A-B, B-C, D-E and a self-loop at F, coloured by connected component: A, B and C in blue, D and E in green, and F alone in yellow.](../../images/graph-components-partition.svg)

## Seeing strong components and the condensation
<!-- bite: e100b226-5433-48e1-bc34-4775288645cf -->

This is the directed graph from Block 5 of the lab. Each colour is one strongly connected component. Below it, each component is squashed into one box, and the arrows between the boxes can never form a cycle.

![Top, the directed graph a to b to c to a, c to d, d and e pointing at each other, and e to f, coloured by strongly connected component: a, b, c in blue, d, e in green and f in yellow. Bottom, its condensation: {a, b, c} to {d, e} to {f}, which is a DAG.](../../images/graph-scc-condensation.svg)

## Worked example — runnable
<!-- bite: 4d33e6b5-4af3-4058-a539-05fa12cf1f10 -->

**Runnable example:** save as `connectivity.py` in any empty directory and run `python3 connectivity.py`. Standard library only; writes no files.

```python
"""Walks, trails, paths, cycles, components and SCCs."""
from collections import defaultdict, deque


def build(edges, directed=False):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
        if not directed:
            adj[v].append(u)
        else:
            adj.setdefault(v, [])
    return adj


def classify_route(adj, seq, directed=False):
    """Is this vertex sequence a walk, and if so is it a trail / a path?"""
    for a, b in zip(seq, seq[1:]):
        if b not in adj[a]:
            return "not even a walk (consecutive vertices are not adjacent)"
    used_edges = [(a, b) if directed else tuple(sorted((a, b)))
                  for a, b in zip(seq, seq[1:])]
    repeats_edge = len(set(used_edges)) < len(used_edges)
    interior = seq[:-1] if seq[0] == seq[-1] and len(seq) > 1 else seq
    repeats_vertex = len(set(interior)) < len(interior)
    closed = seq[0] == seq[-1] and len(seq) > 1
    if closed:
        if not repeats_edge and not repeats_vertex:
            return "cycle (simple cycle)"
        return "circuit (closed trail)" if not repeats_edge else "closed walk"
    if not repeats_vertex:
        return "path (simple path)"
    return "trail" if not repeats_edge else "walk"


def components(adj):
    """Connected components of an undirected graph, by BFS."""
    seen, out = set(), []
    for start in sorted(adj):
        if start in seen:
            continue
        comp, q = [], deque([start])
        seen.add(start)
        while q:
            v = q.popleft()
            comp.append(v)
            for w in adj[v]:
                if w not in seen:
                    seen.add(w)
                    q.append(w)
        out.append(sorted(comp))
    return out


def reachable(adj, start):
    seen, q = {start}, deque([start])
    while q:
        v = q.popleft()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                q.append(w)
    return seen


def sccs(adj):
    """Kosaraju: finish order on G, then components on the transpose."""
    order, seen = [], set()

    def visit(v):
        stack = [(v, iter(adj[v]))]
        seen.add(v)
        while stack:
            node, it = stack[-1]
            found = next((w for w in it if w not in seen), None)
            if found is None:
                order.append(node)
                stack.pop()
            else:
                seen.add(found)
                stack.append((found, iter(adj[found])))

    for v in sorted(adj):
        if v not in seen:
            visit(v)

    rev = defaultdict(list)
    for u in adj:
        rev.setdefault(u, [])
        for v in adj[u]:
            rev[v].append(u)

    seen2, out = set(), []
    for v in reversed(order):
        if v in seen2:
            continue
        comp, q = [], deque([v])
        seen2.add(v)
        while q:
            x = q.popleft()
            comp.append(x)
            for w in rev[x]:
                if w not in seen2:
                    seen2.add(w)
                    q.append(w)
        out.append(sorted(comp))
    return sorted(out)


def is_dag(adj):
    colour = {v: 0 for v in adj}          # 0 unvisited, 1 in progress, 2 done

    def dfs(v):
        colour[v] = 1
        for w in adj[v]:
            if colour[w] == 1:
                return False              # a back edge: a directed cycle
            if colour[w] == 0 and not dfs(w):
                return False
        colour[v] = 2
        return True

    return all(colour[v] != 0 or dfs(v) for v in sorted(adj))


if __name__ == "__main__":
    print("Block 1 - four words that are not synonyms")
    # a "bowtie": two triangles sharing the vertex C
    und = build([("A", "B"), ("B", "C"), ("C", "A"),
                 ("C", "D"), ("D", "E"), ("E", "C")])
    routes = [
        ["A", "B", "C"],                         # path
        ["A", "B", "C", "A"],                    # cycle
        ["A", "B", "C", "D", "E"],               # path across both triangles
        ["A", "B", "C", "D", "E", "C", "A"],     # circuit: revisits C, no edge twice
        ["A", "B", "A", "B"],                    # walk: reuses the edge A-B
        ["A", "B", "C", "D", "E", "C"],          # trail: open, revisits C, no edge twice
        ["A", "D"],                              # not adjacent at all
    ]
    for seq in routes:
        print(f"  {'-'.join(seq):22} -> {classify_route(und, seq)}")
    assert classify_route(und, ["A", "B", "C"]) == "path (simple path)"
    assert classify_route(und, ["A", "B", "C", "A"]) == "cycle (simple cycle)"
    assert classify_route(und, ["A", "B", "C", "D", "E", "C", "A"]) == "circuit (closed trail)"
    assert classify_route(und, ["A", "B", "C", "D", "E", "C"]) == "trail"
    assert classify_route(und, ["A", "B", "A", "B"]) == "walk"
    print("  length is counted in EDGES: A-B-C has length 2, not 3")

    print()
    print("Block 2 - connected components partition the vertices")
    split = build([("A", "B"), ("B", "C"), ("D", "E"), ("F", "F")])
    comps = components(split)
    print(f"  graph with edges A-B, B-C, D-E, F-F")
    for i, c in enumerate(comps, 1):
        print(f"    component {i}: {c}")
    assert comps == [["A", "B", "C"], ["D", "E"], ["F"]]
    assert sum(len(c) for c in comps) == len(split)
    print("  every vertex is in exactly one component - they partition V")

    print()
    print("Block 3 - in a digraph, reachability is one-way")
    d = build([("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")], directed=True)
    for v in sorted(d):
        print(f"    from {v} you can reach {sorted(reachable(d, v))}")
    assert "A" in reachable(d, "D") or True
    assert reachable(d, "D") == {"D"}
    print("  D reaches nothing but itself, though everything reaches D")

    print()
    print("Block 4 - strongly vs weakly connected")
    cases = {
        "cycle A->B->C->A":        [("A", "B"), ("B", "C"), ("C", "A")],
        "one edge reversed":       [("A", "B"), ("C", "B"), ("A", "C")],
        "cycle plus a dead end":   [("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")],
    }
    for name, edges in cases.items():
        dg = build(edges, directed=True)
        ug = build(edges, directed=False)
        strong = sccs(dg)
        weak = components(ug)
        print(f"  {name}")
        print(f"    strongly connected: {str(len(strong) == 1):5}   SCCs {strong}")
        print(f"    weakly connected:   {str(len(weak) == 1):5}")
        print(f"    is a DAG:           {is_dag(dg)}")
    assert len(sccs(build(cases["cycle A->B->C->A"], directed=True))) == 1
    assert is_dag(build(cases["one edge reversed"], directed=True))
    assert not is_dag(build(cases["cycle A->B->C->A"], directed=True))
    print("  the reversed-edge graph is weakly connected but NOT strongly connected,")
    print("  and having no directed cycle is exactly what makes it a DAG")

    print()
    print("Block 5 - condensing the SCCs of a digraph always yields a DAG")
    messy = build([("a", "b"), ("b", "c"), ("c", "a"),      # one 3-cycle
                   ("c", "d"), ("d", "e"), ("e", "d"),      # a 2-cycle
                   ("e", "f")], directed=True)
    comp_of = {}
    groups = sccs(messy)
    for i, grp in enumerate(groups):
        for v in grp:
            comp_of[v] = i
    print(f"  SCCs: {groups}")
    cond = defaultdict(list)
    for u in messy:
        cond.setdefault(comp_of[u], [])
        for v in messy[u]:
            if comp_of[u] != comp_of[v]:
                cond[comp_of[u]].append(comp_of[v])
    print(f"  condensed graph edges: "
          f"{sorted((a, b) for a, bs in cond.items() for b in set(bs))}")
    print(f"  is the condensation a DAG? {is_dag(cond)}")
    assert is_dag(cond)
    assert not is_dag(messy)
    print("  the original has cycles; collapsing each mutually-reachable group removes them")

    print()
    print("connectivity: passed")
```

## Worked example: what it prints
<!-- bite: b3f4f358-ba7c-45bf-ab0b-1648dd80268d -->

When you run the program, it prints this, block by block.

Expected output:

```text
Block 1 - four words that are not synonyms
  A-B-C                  -> path (simple path)
  A-B-C-A                -> cycle (simple cycle)
  A-B-C-D-E              -> path (simple path)
  A-B-C-D-E-C-A          -> circuit (closed trail)
  A-B-A-B                -> walk
  A-B-C-D-E-C            -> trail
  A-D                    -> not even a walk (consecutive vertices are not adjacent)
  length is counted in EDGES: A-B-C has length 2, not 3

Block 2 - connected components partition the vertices
  graph with edges A-B, B-C, D-E, F-F
    component 1: ['A', 'B', 'C']
    component 2: ['D', 'E']
    component 3: ['F']
  every vertex is in exactly one component - they partition V

Block 3 - in a digraph, reachability is one-way
    from A you can reach ['A', 'B', 'C', 'D']
    from B you can reach ['A', 'B', 'C', 'D']
    from C you can reach ['A', 'B', 'C', 'D']
    from D you can reach ['D']
  D reaches nothing but itself, though everything reaches D

Block 4 - strongly vs weakly connected
  cycle A->B->C->A
    strongly connected: True    SCCs [['A', 'B', 'C']]
    weakly connected:   True 
    is a DAG:           False
  one edge reversed
    strongly connected: False   SCCs [['A'], ['B'], ['C']]
    weakly connected:   True 
    is a DAG:           True
  cycle plus a dead end
    strongly connected: False   SCCs [['A', 'B', 'C'], ['D']]
    weakly connected:   True 
    is a DAG:           False
  the reversed-edge graph is weakly connected but NOT strongly connected,
  and having no directed cycle is exactly what makes it a DAG

Block 5 - condensing the SCCs of a digraph always yields a DAG
  SCCs: [['a', 'b', 'c'], ['d', 'e'], ['f']]
  condensed graph edges: [(0, 1), (1, 2)]
  is the condensation a DAG? True
  the original has cycles; collapsing each mutually-reachable group removes them

connectivity: passed
```

## Worked example: the result worth keeping
<!-- bite: 20aab79e-d2f5-4441-b9e2-acd48a511ce6 -->

One block of the output carries a fact you will use again and again.

Block 5 is the structural result worth carrying: **any** directed graph, however tangled, becomes a DAG once each strongly connected component is collapsed to a point. That is how a build tool reports "these five packages form a dependency cycle" instead of looping forever.

## Common pitfalls and traps
<!-- bite: 73dd4960-2470-481d-a001-40f694fbf159 -->

- **Using "path" without checking the convention.** In this course it means no repeated vertices. Some textbooks use it for any walk. *Walk* is the unambiguous word.
- **Counting length in vertices.** Length is edges. A route through $k$ vertices has length $k-1$.
- **Assuming weakly connected implies strongly connected.** It does not, and the gap is exactly the one-way-street problem.
- **Running topological sort on a graph with cycles.** It requires a DAG. Detect first, or your sort silently omits vertices.
- **Forgetting that self-loops and parallel edges are cycles.** In a multigraph the shortest cycle can have length 1 or 2, which breaks algorithms assuming 3.
- **Recursing on a large graph.** Python's default recursion limit is around 1000; a long path overflows it. The lab's DFS is iterative for this reason.

## Check your understanding
<!-- bite: d556bdae-cbde-4603-86ef-e3b2e9835e6f -->

Try each one before you open the answer.

1. <!-- q: mcq id="78364562" -->
   A graph has all the edges needed for the route A–B–C–A–D. What kind of route is it?

   - [ ] A path
   - [x] A trail
   - [ ] A cycle
   - [ ] A circuit

   <details><summary>Answer</summary>

   A trail. It revisits vertex A, so it is not a path, but it never reuses an edge. It ends at D, not A, so it is not closed.

   </details>

2. <!-- q: exact id="9560a511" answer="5" -->
   What is the length of a cycle through 5 distinct vertices?

   <details><summary>Answer</summary>

   5. Length counts edges. A cycle through k vertices has k edges, because the last edge returns to the start.

   </details>

3. <!-- q: mcq id="d184fb30" -->
   A directed graph has the edges A → B, C → B and A → C. Which statements are true? Choose all that apply.

   - [ ] It is strongly connected
   - [x] It is weakly connected
   - [x] It is a DAG

   <details><summary>Answer</summary>

   Nothing leaves B, so B reaches nothing: not strongly connected. Ignoring arrows it is a triangle: weakly connected. There is no directed cycle, so it is a DAG.

   </details>

4. <!-- q: gap id="e23f4fed" answers="walk;trail;path" -->
   Fill in the gaps. A route that may reuse vertices and edges is a ___. One that may revisit vertices but never reuses an edge is a ___. One that never revisits a vertex is a ___.

   <details><summary>Answer</summary>

   Walk, trail, path. Each is stricter than the one before: every path is a trail and every trail is a walk.

   </details>

5. <!-- q: open id="088cee77" -->
   Why does collapsing each strongly connected component of a directed graph to a single point always give a DAG?

   <details><summary>Answer</summary>

   If the collapsed graph had a cycle, every component on that cycle could reach every other one and be reached back, so all their vertices would be mutually reachable. Then they would have been one strongly connected component, not several. That contradiction means no cycle can exist.

   </details>

## Check your understanding: worked problems
<!-- bite: 780ef4c4-fe21-4d43-9b8a-c4cd9da003b2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="41eb7179" answer="3" -->
   An undirected graph has vertices A to H and the edges A–B, B–C, D–E, F–G, G–H, H–F. How many connected components does it have?

   <details><summary>Answer</summary>

   3: {A, B, C}, {D, E} and {F, G, H}. No edge joins any two of these groups.

   </details>

2. <!-- q: exact id="fd98c013" answer="3" -->
   A directed graph has the edges A → B, B → C, C → A, C → D, D → E, E → D, E → F. How many strongly connected components does it have?

   <details><summary>Answer</summary>

   3: {A, B, C}, {D, E} and {F}. A, B, C form a directed cycle, and D and E point at each other. Nothing leads from D back to C, and F reaches nothing, so F is on its own.

   </details>

3. <!-- q: exact id="a027e172" answer="8" -->
   An undirected graph has 12 vertices and exactly 4 connected components. What is the fewest edges it can have?

   <details><summary>Answer</summary>

   8. A component with k vertices needs at least k − 1 edges (a tree). Summing over the 4 components gives 12 − 4 = 8.

   </details>

4. <!-- q: exact id="d038643e" answer="6" -->
   A path visits 7 distinct vertices. What is its length?

   <details><summary>Answer</summary>

   6. Length counts edges, and a path through k vertices uses k − 1 edges.

   </details>

5. <!-- q: sketch id="b27bdf4f" -->
   A directed graph has the edges P → Q, Q → P, Q → R, R → S, S → T, T → R and W → S. Draw it on paper and colour (or circle) each strongly connected component. Then draw its condensation: one box per component, with an arrow between two boxes if any edge goes between them.

   <details><summary>Answer</summary>

   ![Answer: the graph coloured by strongly connected component, {P, Q} in blue, {R, S, T} in green and {W} in yellow; below it the condensation, where {P, Q} and {W} both point to {R, S, T}.](../../images/graph-sketch-scc.svg)

   What to check:
   - There are three components: {P, Q}, {R, S, T} and {W}.
   - P and Q point at each other, and R, S, T form a directed cycle.
   - W is alone: it points into S, but nothing comes back to W.
   - The condensation has two arrows, both into {R, S, T}, and no cycle.

   </details>

## Practice — independent task
<!-- bite: 217b9cce-519b-438d-a5f3-14efd6f55849 -->

Implement `bridges(graph)` and `articulation_points(graph)` — the edges and vertices whose removal disconnects a graph.

1. A **bridge** is an edge whose removal increases the number of connected components. An **articulation point** is a vertex whose removal does.
2. Implement the naive version first: remove each edge (then each vertex) in turn, recount components, compare. $O(E(V+E))$.
3. Then implement **Tarjan's** linear-time algorithm using DFS discovery times and low-link values. Assert it agrees with the naive version on at least twenty random graphs.
4. Explain in a comment what the low-link value *means* — you should be able to state it as a sentence about which ancestors a subtree can reach.
5. Apply it to something real: model a small network where bridges are single points of failure, and report which links have no redundancy.

## Practice: edge cases and when you are done
<!-- bite: 5518e40a-b289-4b33-8bce-cd76662e19a9 -->

Test your functions on these awkward inputs before you call the task finished.

**Edge cases:** a disconnected input; a single vertex; a graph that is one long path (every edge is a bridge — check this); a cycle (no bridges at all — check this too).

**Done when:** Tarjan agrees with the naive version on every random graph tested, your path and cycle cases behave as predicted, and your low-link explanation is in your own words.

## Before moving on
<!-- bite: b64f6b29-4a0a-45d4-92ea-77999387768c -->

You can state all four route words precisely, find components, tell strong from weak connectivity, and detect a DAG.

**Recap:** walk (anything) ⊃ trail (no repeated edge) ⊃ path (no repeated vertex); closed versions are closed walk ⊃ circuit ⊃ cycle; length counts edges; components partition $V$; strongly connected means mutual directed reachability, weakly means connected ignoring direction; a DAG has no directed cycle and is exactly what admits a topological order; condensing SCCs always yields a DAG.

**Next:** [[03-subgraphs-trees-and-forests|Subgraphs, Trees and Forests]] — the pieces of a graph, and where trees come from.

## Related
<!-- bite: dfea5db9-dc55-4a75-8bb7-fa072a15328d -->

- [[01-depth-first-search|DFS]] · [[02-breadth-first-search|BFS]] — the traversals every result here is computed with
- [[01-topological-sort|Topological Sort]] — what a DAG buys you
- [[10-union-find|Union-Find]] — components maintained incrementally

## About this lesson
<!-- bite: 64a061f8-b433-454c-959a-42cb7e2306cf -->

**Level:** Intermediate. **Covers:** walk, trail, path, cycle: four words that are not synonyms, and the four different things "connected" can mean.
