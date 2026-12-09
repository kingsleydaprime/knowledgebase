---
id: 0b628b42-c588-4da4-8d3e-14a989fad60c
---

# The Market as a Grid

The market has 63 stalls, five items, Ada, a goat and an exit. Do we place each one by hand?

## Before you start
<!-- bite: e0cbbed4-8847-429f-a83a-0b086f8f18d2 -->

You've done [[game-development/libraries/canvas-threejs/20-transforms-and-the-scene-graph/index|Transforms and the Scene Graph]]. The idea is the one Rooftop Runner's level used in [[game-development/libraries/canvas-threejs/06-the-level-as-a-grid/index|The Level as a Grid]]: a text map, one character per cell. Only now the cells lie on the floor instead of standing up.

After this lesson you will be able to:

- read the market from a text map with `market.ts`;
- convert a cell to a floor position in metres, and a floor position back to a cell;
- build the whole market in Three.js from the map.

## What market.ts is
<!-- bite: 9e71d264-2748-4daf-b5a4-94cebdda42f7 -->

`market.ts` turns the text in `market.txt` into lists: the stall cells, the five items, where Ada and the goats start, and the exit. Each cell is 2 m square. Two functions go between cells and metres: `cellToWorld` gives a cell's centre on the floor, and `worldToCell` gives the cell a point is in. `blocked` says whether a cell is a stall, and counts everything outside the map as blocked, so nothing walks off the edge.

In 2D a cell was (col, row) on the screen. In 3D, col runs along x and row along z, and y is height, which the floor map doesn't need.

## Where we stopped
<!-- bite: 8bb5f4cf-1790-4326-82e5-b0b4c126e122 -->

One stall with a sign, placed by hand.

## Seeing the map
<!-- bite: 95754834-b746-4f8d-be28-0a32ce84e91a -->

![The Market Maze map from above: 12 by 10 cells of 2 m, stalls in brown, five shopping-list items, Ada top-left, a goat, and the exit at the bottom](../../../images/gd3-market-map.svg)

`#` is a stall, `.` a walkway, `P` Ada, `G` a goat, `E` the exit, and T, Y, O, R and F the tomatoes, yam, onions, rice and fish. Copy [`market.txt`](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/market.txt) into `src/`.

## Step 1: the module
<!-- bite: c88cf08b-fecd-43c8-a25e-9282c90ab9ef -->

Make `src/market.ts`:

```ts
// The market map: text into stalls, items and starts; cells to and from world positions.
export const CELL = 2;   // each cell is 2 m square
export const ITEM_NAMES: Record<string, string> = { T: "tomatoes", Y: "yam", O: "onions", R: "rice", F: "fish" };

export type Cell = { col: number; row: number };
export type Market = {
  rows: string[];
  cols: number;
  stalls: Cell[];
  items: (Cell & { code: string })[];
  ada: Cell;
  goats: Cell[];
  exit: Cell;
};

export function parseMarket(text: string): Market {
  const rows = text.trim().split("\n").map((line) => line.trim());
  const cols = rows[0].length;
  const m: Market = { rows, cols, stalls: [], items: [], ada: { col: 0, row: 0 }, goats: [], exit: { col: 0, row: 0 } };
  rows.forEach((line, row) => {
    if (line.length !== cols) throw new Error(`row ${row} is ${line.length} wide, not ${cols}`);
    [...line].forEach((ch, col) => {
      if (ch === "#") m.stalls.push({ col, row });
      else if (ch in ITEM_NAMES) m.items.push({ col, row, code: ch });
      else if (ch === "P") m.ada = { col, row };
      else if (ch === "G") m.goats.push({ col, row });
      else if (ch === "E") m.exit = { col, row };
    });
  });
  return m;
}

// The centre of a cell on the floor (y = 0), and the cell a floor position is in.
export const cellToWorld = (c: Cell): { x: number; z: number } => ({ x: c.col * CELL + CELL / 2, z: c.row * CELL + CELL / 2 });
export const worldToCell = (x: number, z: number): Cell => ({ col: Math.floor(x / CELL), row: Math.floor(z / CELL) });

// Outside the map counts as blocked, so nothing walks off the edge.
export function blocked(m: Market, col: number, row: number): boolean {
  if (row < 0 || row >= m.rows.length || col < 0 || col >= m.cols) return true;
  return m.rows[row][col] === "#";
}
```

## Step 2: build the market from the map
<!-- bite: c4a1823f-fc57-490f-b9c9-d7860a942e8b -->

Vite can import a text file as a string: add `?raw` to the path. In `main.ts`, replace the hand-placed stall:

```ts
import mapText from "./market.txt?raw";
import { CELL, cellToWorld, parseMarket } from "./market.ts";

const market = parseMarket(mapText);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(market.cols * CELL, market.rows.length * CELL), new THREE.MeshNormalMaterial());
floor.rotation.x = -Math.PI / 2;                         // a plane stands up; lay it flat
floor.position.set((market.cols * CELL) / 2, 0, (market.rows.length * CELL) / 2);
scene.add(floor);

const stallBox = new THREE.BoxGeometry(CELL, 1, CELL);   // one shape, shared by all 63
for (const s of market.stalls) {
  const { x, z } = cellToWorld(s);
  const stall = new THREE.Mesh(stallBox, new THREE.MeshNormalMaterial());
  stall.position.set(x, 0.5, z);
  scene.add(stall);
}
```

## Step 3: items, Ada and the goat
<!-- bite: f68b3054-9a93-45f6-9ce0-1ce965d9a843 -->

```ts
const ITEM_COLOURS: Record<string, string> = { T: "#dc2626", Y: "#a16207", O: "#a855f7", R: "#f5f5f4", F: "#38bdf8" };
const itemBalls = market.items.map((item) => {               // kept, so lesson 28 can pick them up
  const { x, z } = cellToWorld(item);
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(0.3), new THREE.MeshBasicMaterial({ color: ITEM_COLOURS[item.code] }));
  mesh.position.set(x, 0.5, z);
  scene.add(mesh);
  return { code: item.code, mesh };
});

const ada = new THREE.Mesh(new THREE.CapsuleGeometry(0.4, 1), new THREE.MeshBasicMaterial({ color: "#2563eb" }));
const start = cellToWorld(market.ada);
ada.position.set(start.x, 0.9, start.z);                // a capsule 1.8 m tall, centred 0.9 m up
scene.add(ada);

camera.position.set(12, 22, 26);                       // high above the market's front edge
camera.lookAt(12, 0, 10);                              // the middle of the 24 × 20 m floor
```

Add the goat the same way, as a white 0.8 m box called `goatMesh` at `market.goats[0]`, 0.4 m up.

**Done when** the whole market is on screen from above: the stalls match the map, the five coloured items are on their walkways, and Ada is the blue capsule in the top-left corner.

## Your project so far
<!-- bite: d669bf74-5e33-45bc-a7f9-83e95fc31ff9 -->

```text
src/
├── main.ts       the market built from the map; a camera above it
├── market.ts     parseMarket, cellToWorld, worldToCell, blocked
├── market.txt    the map
├── space.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: ed06d2ab-08ed-4076-852c-888bb9884a80 -->

1. **Mixing up col and row.** Col is x and row is z. Swap them and the market comes out mirrored across its diagonal.
2. **Forgetting the half cell.** Cell (1, 1) runs from 2 m to 4 m, so its centre is 3 m, not 2 m. Without the `CELL / 2`, everything sits on cell corners.
3. **A new geometry per stall.** It works, but 63 copies of the same box waste memory. Make the geometry once and share it, as above.

## Check your understanding
<!-- bite: e0780615-d86b-487e-9ea4-7e93effe6af8 -->

1. <!-- q: mcq id="9623862a" -->
   Cells are 2 m square. Where on the floor is the centre of cell (col 4, row 6)?

   - [x] x = 9, z = 13
   - [ ] x = 8, z = 12
   - [ ] x = 13, z = 9
   - [ ] x = 4, z = 6

   <details><summary>Answer</summary>

   x = 4 × 2 + 1 = 9 and z = 6 × 2 + 1 = 13.

   </details>

2. <!-- q: mcq id="5c1a83fc" -->
   Cells are 2 m square. A goat stands at x = 15.2, z = 7.9. Which cell is it in?

   - [x] col 7, row 3
   - [ ] col 8, row 4
   - [ ] col 7, row 4
   - [ ] col 3, row 7

   <details><summary>Answer</summary>

   floor(15.2 / 2) = floor(7.6) = 7, and floor(7.9 / 2) = floor(3.95) = 3.

   </details>

3. <!-- q: exact id="3932da67" answer="480" -->
   Another market map is 15 characters wide and 8 rows long, with 2 m cells. What is the floor's area in square metres?

   <details><summary>Answer</summary>

   15 × 2 = 30 m by 8 × 2 = 16 m, so 30 × 16 = 480 m².

   </details>

## Before moving on
<!-- bite: be170cc5-e501-469a-a2b8-98278c509107 -->

You're done when the market on screen matches the map, and the lab's five tests pass.

**Next:** [[game-development/libraries/canvas-threejs/22-meshes-materials-and-lights/index|Meshes, Materials and Lights]]. The market is all there, but it's coloured by which way each face points. Time for a sun.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/21-the-market-as-a-grid/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py the-market-as-a-grid/typescript` runs the tests and checks this page still shows the same `market.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: abccfc55-e7db-438d-815b-52c0114902af -->

- **Not run yet:** the lab and the browser steps haven't been run, so the outputs here are what they should print. Listed in labs/README.md.
- **Level:** intermediate. Lesson 21 of 30, on Market Maze, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Checked:** the map counts and quiz numbers are asserted by `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-09.
