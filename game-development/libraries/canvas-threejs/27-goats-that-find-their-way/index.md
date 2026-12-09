---
id: e192c932-b5cf-4dd9-a9c0-ff399448af8a
---

# Goats That Find Their Way

The goat stands at its stall. Walking straight at Ada would leave it stuck against the first stall in the way. How does it find a way round?

## Before you start
<!-- bite: 7301ae75-04c6-4097-abbb-11f1dc1d5be8 -->

You've done [[game-development/libraries/canvas-threejs/26-crates-and-a-physics-engine|Crates and a Physics Engine]] and read [[game-development/27-game-ai-1-pathfinding|Game AI 1: Pathfinding]], which works A* by hand on a small grid.

After this lesson you will be able to:

- find the shortest path between two cells of the market with `astar.ts`;
- walk a goat along that path, cell centre to cell centre;
- re-plan the path twice a second as Ada moves.

## What astar.ts is
<!-- bite: af141648-9688-4b1b-a5cd-4de7c1c2a197 -->

`astar.ts` has one function, `findPath`. Given the market, a start cell and a goal cell, it returns the cells of a shortest path, stepping up, down, left or right along walkways, or `null` if no path exists.

**A*** searches outward from the start, but it always looks next at the cell with the smallest **f = g + h**. Here g is the number of steps taken to reach the cell, and h is a guess of the steps still to go: the **Manhattan distance**, columns apart plus rows apart. The guess is never more than the real distance, so the first time A* reaches the goal, its path is a shortest one.

## Where we stopped
<!-- bite: f4ec7caa-c0cd-41ef-95e4-09e7ef6741c4 -->

Ada walks the market, collides with stalls and knocks crates over. The goat is a white box that never moves.

## Step 1: the module
<!-- bite: 17aa47bf-e28f-413a-9db4-a93e430d092b -->

Make `src/astar.ts`:

```ts
// A* on the market grid: the shortest four-way path between two cells, or null if there's none.
import { blocked, type Cell, type Market } from "./market.ts";

const key = (c: Cell) => `${c.col},${c.row}`;
const manhattan = (a: Cell, b: Cell) => Math.abs(a.col - b.col) + Math.abs(a.row - b.row);
const STEPS = [[1, 0], [-1, 0], [0, 1], [0, -1]];

export function findPath(m: Market, start: Cell, goal: Cell): Cell[] | null {
  const open = [{ cell: start, g: 0, f: manhattan(start, goal) }];
  const bestG = new Map<string, number>([[key(start), 0]]);
  const cameFrom = new Map<string, Cell>();
  while (open.length > 0) {
    open.sort((a, b) => a.f - b.f);                      // smallest f first (a heap is faster; this is clearer)
    const { cell, g } = open.shift()!;
    if (g > bestG.get(key(cell))!) continue;            // a shorter way here turned up later
    if (cell.col === goal.col && cell.row === goal.row) {
      const path = [cell];
      for (let k = key(cell); cameFrom.has(k); k = key(path[0])) path.unshift(cameFrom.get(k)!);
      return path;
    }
    for (const [dc, dr] of STEPS) {
      const next = { col: cell.col + dc, row: cell.row + dr };
      if (blocked(m, next.col, next.row)) continue;
      const g2 = g + 1;
      if (g2 < (bestG.get(key(next)) ?? Infinity)) {
        bestG.set(key(next), g2);
        cameFrom.set(key(next), cell);
        open.push({ cell: next, g: g2, f: g2 + manhattan(next, goal) });
      }
    }
  }
  return null;
}
```

## Seeing A* on a small grid
<!-- bite: 11a2691c-84ac-430e-9b66-b463c6c5abf5 -->

![A* on a 6 by 4 grid: from S to G round a wall in 7 steps; it opens 13 cells where breadth-first search opens 21](../../../images/gd3-astar-small.svg)

Breadth-first search would find the same 7 steps, but the guess h steers A* towards the goal, so it opens fewer cells on the way.

## Step 2: walk the path
<!-- bite: 3e47a2a2-ff5d-4343-b1d9-a98bdd2aa57c -->

In `main.ts`:

```ts
import { findPath } from "./astar.ts";
import { type Cell, worldToCell } from "./market.ts";

const GOAT_SPEED = 2.5;   // m/s: slower than Ada's 4, so she can get away
const goat = { mesh: goatMesh, path: [] as Cell[], replanIn: 0 };

function stepGoat(dt: number, goal: Cell) {
  goat.replanIn -= dt;
  if (goat.replanIn <= 0) {                                    // twice a second, not every step
    goat.path = findPath(market, worldToCell(goat.mesh.position.x, goat.mesh.position.z), goal) ?? [];
    goat.replanIn = 0.5;
  }
  if (goat.path.length < 2) return;                            // already in the goal cell
  const to = cellToWorld(goat.path[1]);                         // path[0] is the cell it's in
  const dx = to.x - goat.mesh.position.x, dz = to.z - goat.mesh.position.z;
  const d = Math.hypot(dx, dz);
  const move = Math.min(d, GOAT_SPEED * dt);
  if (d > 0) { goat.mesh.position.x += (dx / d) * move; goat.mesh.position.z += (dz / d) * move; }
  if (d <= GOAT_SPEED * dt) goat.path.shift();                 // reached this cell's centre
}

// in the step, after Ada moves:
stepGoat(dt, worldToCell(ada.position.x, ada.position.z));
```

**Done when** the goat walks the walkways towards Ada, round stalls rather than into them, and changes course when she moves.

## Seeing it in the market
<!-- bite: bb60a407-7c6a-467c-afbb-ea2c24354d51 -->

![The market from above: a goat at cell (9, 7) finds a 14-step path to Ada at cell (1, 1) with A*](../../../images/gd3-market-path.svg)

From its start, the goat needs 14 steps of 2 m to reach Ada's start: 28 m, about 11 seconds at 2.5 m/s.

## Your project so far
<!-- bite: bfcb8812-cb27-480a-8c00-6e815b9e8d79 -->

```text
src/
├── main.ts       the goat re-plans every 0.5 s and walks its path
├── astar.ts      findPath
├── collide3d.ts, controller.ts, followcam.ts, light.ts, market.ts, market.txt, space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: b6001bf4-55b1-4252-8cfe-a107d075b216 -->

1. **Re-planning every step.** 60 searches a second per goat is wasted work; Ada can't move far in half a second.
2. **Walking to `path[0]`.** That's the cell the goat is already in, so it stands still.
3. **A guess that's too big.** If h ever overestimates, A* can return a longer path. Manhattan distance never does on a four-way grid.

## Check your understanding
<!-- bite: 6ad55863-ad91-4218-9a2d-1492146f3ba7 -->

1. <!-- q: exact id="97524f83" answer="7" -->
   What is the Manhattan distance from cell (col 2, row 3) to cell (col 7, row 1)?

   <details><summary>Answer</summary>

   |7 − 2| + |1 − 3| = 5 + 2 = 7.

   </details>

2. <!-- q: exact id="452971bf" answer="11" -->
   A* reached cell (3, 5) in 4 steps. The goal is cell (6, 1). What is the cell's f?

   <details><summary>Answer</summary>

   g = 4, h = |6 − 3| + |1 − 5| = 3 + 4 = 7, so f = 4 + 7 = 11.

   </details>

3. <!-- q: exact id="cd5bc3bb" answer="30" -->
   The game steps at 60 Hz and the goat re-plans every 0.5 s. How many steps pass between searches?

   <details><summary>Answer</summary>

   0.5 × 60 = 30.

   </details>

## Before moving on
<!-- bite: f4d8bb1d-0158-4fe4-a20c-6ebbd1858ba7 -->

You're done when the goat finds its way round the stalls to Ada, and the lab's five tests pass.

**Next:** [[game-development/libraries/canvas-threejs/28-the-shopping-list-and-the-clock/index|The Shopping List and the Clock]]. The goat can reach Ada, but nothing happens when it does, and there's nothing to win yet.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/27-goats-that-find-their-way/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py goats-that-find-their-way/typescript` runs the tests and checks this page still shows the same `astar.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 453462dd-edb0-486e-9418-e083b964ccf3 -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 27 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the path lengths and quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
