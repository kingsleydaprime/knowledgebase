---
id: 519d928b-9acf-4330-8749-692195baecc6
---

# Game AI 1: Pathfinding

The goat in Rooftop Runner walked straight at Ada. In the market a stall is in the way, then another. Walking straight at her walks into a wall. How does the goat find the way round?

## Before you start
<!-- bite: 40bfc118-3972-45b7-985f-8eba14bf2024 -->

You've done [[game-development/13-enemy-state-machines|Enemy State Machines]] and [[game-development/07-tile-maps|Tile Maps]]. [[dsa/02-data-structures/09-graphs/05-traversal/02-breadth-first-search|Breadth-First Search]] helps: A* is a smarter version of it.

After this lesson you will be able to:

- turn a level into a graph a search can walk;
- run A* by hand on a small grid with $f = g + h$;
- say why the guess $h$ must never be too big;
- say what a navigation mesh is and when games use one instead of a grid.

## What pathfinding is
<!-- bite: 5c65a91e-abd9-42b6-8021-92d820e644e2 -->

**Pathfinding** is finding a short route from one place to another that goes round whatever is in the way. In games it's the most-used piece of AI there is: every enemy that comes after you round a corner, every unit that marches across a map, is running it.

The usual method is **A\*** (said "A star"). It explores outwards from the start like breadth-first search, but it always looks next at the cell that seems most promising: closest to the start *plus* closest to the goal. So it heads towards the goal and wastes less time on cells behind it.

## Think of it like this
<!-- bite: bf138bbe-7d70-4564-8ae4-52ea2b6fbe95 -->

Think of finding the pepper seller in a market you don't know. You don't walk every aisle in order (that's breadth-first search). You keep an eye on where the pepper smell is coming from and pick the turning that takes you that way, while remembering how far you've already walked. If an aisle dead-ends, you go back to the best turning you passed. That's A*: distance walked so far, plus a guess at the distance left.

Where the picture stops working: your nose can be wrong in a way that sends you the long way round. A*'s guess must never say the goal is further than it really is.

## Terms used in this lesson
<!-- bite: 884607be-642d-4d47-badf-a23e7e2fefbf -->

1. **Graph**: A graph is a set of places (nodes) and which ones connect (edges). A grid of walkable cells is a graph: each cell connects to its walkable neighbours.
2. **g**: $g$ is the cost of the best route found so far from the start to a cell (here, steps).
3. **h (heuristic)**: $h$ is a guess at the cost from a cell to the goal.
4. **f**: $f = g + h$ is the guess at the whole route's cost through that cell. A* always opens the cell with the smallest $f$ next.
5. **Admissible**: A heuristic is admissible when it never guesses more than the real cost.
6. **Navigation mesh (navmesh)**: A navmesh is the walkable floor of a 3D level cut into flat convex shapes, used as the graph instead of a grid.

## 1. The method
<!-- bite: b8ffe345-17bb-4b0d-84f8-a8732381195e -->

1. Put the start in the **open** list with $g = 0$.
2. Take the open cell with the smallest $f = g + h$. If it's the goal, stop.
3. For each walkable neighbour: $g$ through here is this cell's $g + 1$. If that's better than the neighbour's best so far, record it, remember this cell as the way you came, and put the neighbour in the open list.
4. Go to 2.

At the end, follow the "came from" links back from the goal to get the path.

For $h$ on a grid where you move in four directions, use the **Manhattan distance**: $h = |x - x_{\text{goal}}| + |y - y_{\text{goal}}|$. In words: the steps across plus the steps down, ignoring walls. Walls can only make it longer, so it's admissible.

## 2. Worked example: a small grid
<!-- bite: 0174bc74-d589-4fd6-9073-8a0e83336310 -->

A 6 × 4 grid, a wall two cells tall in column 2, start S at (0, 1), goal G at (5, 1).

![A* on a 6 by 4 grid: from S to G round a wall in 7 steps; it opens 13 cells where breadth-first search opens 21](images/gd3-astar-small.svg)

## A* on the small grid, step by step
<!-- bite: fea82a1f-3728-403c-9dee-5cadd5e582f8 -->

1. S: $g = 0$, $h = 5 + 0 = 5$, $f = 5$. Open it. Neighbours: (1, 1) gets $g = 1$, $h = 4$, $f = 5$; (0, 0) and (0, 2) get $f = 1 + 6 = 7$.
2. Smallest $f$ is (1, 1) at 5. Its right neighbour is the wall. (1, 0) and (1, 2) get $f = 2 + 5 = 7$.
3. Now every open cell has $f = 7$: the wall forced a detour of 2. A* opens cells with $f = 7$ until it reaches G over the top of the wall: (1, 0), (2, 0), (3, 0), (3, 1), (4, 1), (5, 1).

The path: **7 steps**, over the top of the wall. A* opened **13** cells; breadth-first search, which doesn't use $h$, opens **21** of the 22 walkable cells before it reaches G. The bottom row, with $f = 9$, was never opened: A* could tell it led the wrong way.

## 3. Worked example: the market
<!-- bite: 9be89fef-2fa1-4c35-a212-9e66455b3a06 -->

The goat starts at cell (9, 7); Ada stands at (1, 1).

![The market from above: a goat at cell (9, 7) finds a 14-step path to Ada at cell (1, 1) with A*](images/gd3-market-path.svg)

- Manhattan guess from the goat: $|9 - 1| + |7 - 1| = 14$.
- A* finds a path of **14 steps**: the guess was exact, because there's a route with no detour.
- It opens **30** cells; breadth-first search would open **57**.

Each cell is 2 m, so the path is 28 m. At the goat's 2.5 m/s that's 11.2 s, which is why the goat re-plans every half second instead of once: Ada will have moved.

## 4. Why the guess must not be too big
<!-- bite: a4503ae0-8a6c-41b5-a473-05738bee63ac -->

If $h$ can guess *more* than the real distance, A* may skip the cell on the best route because its $f$ looks too high, and return a longer path. With $h = 0$ it's breadth-first search: always right, slow. Manhattan distance on a four-way grid is the biggest guess that's still never too big, so it's both right and fast.

Allowing diagonal moves? Use a guess that allows for them (the diagonal distance), or Manhattan will be too big.

## 5. Grids, navmeshes and smoothing
<!-- bite: 64288f51-b02b-400e-aa2f-edd4390f537c -->

A grid is easy, but in a big 3D level it means millions of cells, and paths that zig-zag in 90° turns. Most 3D games use a **navmesh**: the floor cut into a few hundred flat convex shapes. A* runs on the shapes, and since any two points inside one convex shape can be joined by a straight line, the path can be pulled tight into a few straight runs (**string pulling**). Godot, Unity and Unreal all build navmeshes from your level for you.

For crowds, don't run A* for every agent every frame. One search outwards from the target can give every cell an arrow towards it (a **flow field**), and each goat just follows the arrows.

## Common pitfalls
<!-- bite: 2a2c1712-d566-4662-b4f7-12b1b23d68ab -->

1. **Re-planning every frame.** A* per goat per frame is expensive. Re-plan every half second, or when the target has moved a cell.
2. **A guess that's too big.** Using straight-line distance × 2, say, gives fast but wrong paths.
3. **Robot movement.** Walking exactly cell centre to cell centre looks mechanical. Smooth the path or steer towards a point a little ahead.
4. **Forgetting the goat's size.** A path through a gap narrower than the goat gets it stuck. Mark cells next to walls as blocked for big characters.

## Check your understanding
<!-- bite: 0f618b1a-944b-4853-8835-e52ff358aba7 -->

1. <!-- q: exact id="3757c4c0" answer="6" -->
   On a four-way grid, the goal is at (3, 4). What is the Manhattan $h$ for the cell (0, 1)?

   <details><summary>Answer</summary>

   |0 − 3| + |1 − 4| = 3 + 3 = 6.

   </details>

2. <!-- q: mcq id="14cb4b67" -->
   Which cell does A* open next?

   - [ ] $g = 3$, $h = 9$
   - [ ] $g = 6$, $h = 6$
   - [x] $g = 4$, $h = 7$
   - [ ] $g = 1$, $h = 12$

   <details><summary>Answer</summary>

   The $f$ values are 12, 12, 11 and 13. A* opens the lowest $f$ first: $g = 4$, $h = 7$. A small $g$ alone (1) or a small $h$ alone (6) doesn't decide it; their sum does.

   </details>

3. <!-- q: open id="049baedb" -->
   What goes wrong if the heuristic sometimes guesses more than the real distance?

   <details><summary>Answer</summary>

   A* can pass over a cell on the best route because its $f$ looks too high, reach the goal another way first, and return a path that isn't the shortest.

   </details>

## Check your understanding: worked problems
<!-- bite: c243fc63-c1ae-4638-b69d-88bce6ef3541 -->

1. <!-- q: exact id="940515e8" answer="11" -->
   A* has reached a cell 4 steps from the start. The goal is 7 cells away in Manhattan distance. What is the cell's $f$?

   <details><summary>Answer</summary>

   $f = g + h = 4 + 7 = 11$.

   </details>

2. <!-- q: exact id="b17e5e60" answer="11.2" tolerance="0.01" -->
   A path is 14 cells long, each cell 2 m. A goat walks at 2.5 m/s. How many seconds does the path take?

   <details><summary>Answer</summary>

   14 × 2 = 28 m. 28 / 2.5 = 11.2 s.

   </details>

## Before moving on
<!-- bite: cd251278-9172-431f-aca2-629cf5121b60 -->

You can run A* by hand with $f = g + h$, explain why Manhattan distance is a safe guess on a four-way grid, and say when a navmesh beats a grid.

**Next:** [[game-development/28-game-ai-2-behaviour-trees-and-utility|Game AI 2: Behaviour Trees and Utility]]. The goat can find Ada. Deciding *whether* to chase her, flee, or eat a yam off a stall is the other half of its brain.

## Do it in your tool
<!-- bite: 1ad40b40-d6f0-4f02-80eb-8e437dcbd693 -->

- [[game-development/libraries/canvas-threejs/27-goats-that-find-their-way/index|Canvas and Three.js: Goats That Find Their Way]]

## About this lesson
<!-- bite: 977810ec-e020-4a30-8c19-1084410a94f4 -->

- **Level:** intermediate. Core lesson 27 of [[game-development/index|Game Development]]. A* is a graph search: [[dsa/02-data-structures/09-graphs/06-algorithms/02-dijkstra|Dijkstra]] is A* with $h = 0$ and costs on the edges.
- **Checked:** the 7-step path with 13 cells opened against 21, and the market's 14 steps with 30 opened against 57, are asserted by `scripts/diagrams/gamedev3d.py`, which runs A* and breadth-first search on both grids.
- **Written:** 2026-12-09, partly from the August 2026 note "Game AI".
