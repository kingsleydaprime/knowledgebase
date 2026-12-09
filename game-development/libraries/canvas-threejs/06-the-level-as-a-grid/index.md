---
id: 22699642-d456-43dd-89d8-6f73d1c9bdc4
---

# The Level as a Grid

Ada runs over a flat line. The real level is 40 tiles of rooftops and gaps. How do we load and draw it?

## Before you start
<!-- bite: abf47f93-e62d-42c0-8bb0-b2c6317c2b47 -->

You've done [[game-development/libraries/canvas-threejs/05-running-and-gravity/index|Running and Gravity]] and read [[game-development/07-tile-maps|Tile Maps]], which explains the grid, pixel-to-tile maths and what's solid outside the map.

After this lesson you will be able to:

- download the level and import it as text with Vite;
- parse it into a `Level` and look tiles up;
- draw every rooftop tile, the puff-puff and the flag.

## What level.ts is
<!-- bite: e120d3ff-f346-4697-b5c1-3fff18e8c26e -->

`level.ts` turns the level's text into a `Level` (its rows, width and height) and answers questions about it: which tile a pixel is in (`toTile`), what's at a tile (`tileAt`), whether it's solid (`isSolid`), and where all tiles of one kind are (`find`). Vite can import any file as a string by adding `?raw` to the import, so the level stays a plain text file you can edit.

## Where we stopped
<!-- bite: 85b49d8c-41aa-4f8f-b98b-f83c66c44f6e -->

Ada runs and jumps on a flat floor at y = 288.

## Step 1: get the level
<!-- bite: 88e3646c-01be-40a1-9215-d08d75cc1253 -->

From the project folder:

```bash
mkdir levels
curl -o levels/level1.txt https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/level1.txt
```

![Level 1 as a 40 by 11 grid of 32 px tiles, with rooftops, puff-puff, a goat, the flag and Ada's start; pixel (100, 200) is in tile (3, 6)](../../../images/gd-level-grid.svg)

## Step 2: the module
<!-- bite: ad9f7a11-0426-4a2e-86b9-d8d8d8fe184f -->

Make `src/level.ts`:

```ts
// The level is a grid of 32-pixel tiles, written as text.

export const TILE = 32;

export type Level = { rows: string[]; cols: number; height: number };

export function parseLevel(text: string): Level {
  const rows = text.trim().split("\n").map((r) => r.trim());
  const cols = rows[0].length;
  for (const r of rows) {
    if (r.length !== cols) throw new Error(`every row needs ${cols} tiles, one has ${r.length}`);
  }
  return { rows, cols, height: rows.length };
}

// Which tile a pixel coordinate falls in.
export function toTile(px: number): number {
  return Math.floor(px / TILE);
}

export function tileAt(level: Level, tx: number, ty: number): string {
  if (tx < 0 || tx >= level.cols) return "#";          // the sides are walls
  if (ty < 0 || ty >= level.height) return ".";        // open sky above, a drop below
  return level.rows[ty][tx];
}

export function isSolid(level: Level, tx: number, ty: number): boolean {
  return tileAt(level, tx, ty) === "#";
}

// Every tile of one kind, as tile coordinates: the start, the puff-puff, the goats.
export function find(level: Level, kind: string): { tx: number; ty: number }[] {
  const found: { tx: number; ty: number }[] = [];
  level.rows.forEach((row, ty) => {
    for (let tx = 0; tx < row.length; tx++) if (row[tx] === kind) found.push({ tx, ty });
  });
  return found;
}
```

## Step 3: draw the level
<!-- bite: e52427e0-ae24-462e-b0e7-d0c90d21778b -->

In `main.ts`:

```ts
import levelText from "../levels/level1.txt?raw";
import { find, isSolid, parseLevel, TILE } from "./level.ts";

const level = parseLevel(levelText);

// in draw(), after the sky:
ctx.fillStyle = "#b45309";
for (let ty = 0; ty < level.height; ty++) {
  for (let tx = 0; tx < level.cols; tx++) {
    if (isSolid(level, tx, ty)) ctx.fillRect(tx * TILE, ty * TILE, TILE, TILE);
  }
}
ctx.fillStyle = "#facc15";
for (const p of find(level, "*")) ctx.fillRect(p.tx * TILE + 8, p.ty * TILE + 8, 16, 16);
```

TypeScript may not know what `?raw` returns; Vite's template includes `src/vite-env.d.ts` with `/// <reference types="vite/client" />`, which tells it. Keep that file.

**Done when** the canvas shows the left half of level 1 (20 of its 40 columns): rooftops with two gaps, platforms, and yellow puff-puff squares. Ada still runs on her old flat floor line; collisions with the tiles come in lesson 08.

## Step 4: test it
<!-- bite: 00860af3-b863-4062-8124-1ccf71c8ca46 -->

Copy the lab's test to `src/level.test.ts`. It holds level 1 inside it, so it needs no file.

**Done when** the five tests pass: 40 × 11 tiles, rounding down, solid inside and outside the map, finding the start, goat, six puff-puff and the flag, and refusing rows of different lengths.

## Your project so far
<!-- bite: 00fb2e6c-bfe7-4bd2-81cc-16ea22c5fbf8 -->

```text
rooftop-runner/
├── levels/level1.txt
└── src/
    ├── main.ts      draws the level's tiles and puff-puff
    ├── level.ts     parse, toTile, tileAt, isSolid, find
    ├── player.ts, input.ts, loop.ts
    └── *.test.ts
```

## Common pitfalls
<!-- bite: 822ed215-42bf-4199-928a-39ac556d44c7 -->

1. **`rows[tx][ty]`.** Rows come first: `rows[ty][tx]`.
2. **Windows line endings.** A level saved with `\r\n` gives rows one character too long; `trim()` on each row removes the `\r`.
3. **Drawing all 440 tiles every frame forever.** Fine for now; lesson 17 draws only what's on screen.

## Check your understanding
<!-- bite: 2d3b6227-9bdf-4542-ad16-11bbe4bc5445 -->

1. <!-- q: mcq id="5d6e7f8b" -->
   What does adding `?raw` to an import do in Vite?

   - [x] imports the file's contents as a string
   - [ ] imports it as JSON
   - [ ] loads it later, at run time
   - [ ] minifies it

   <details><summary>Answer</summary>

   It gives the file's text as a string, so the level stays a plain text file.

   </details>

2. <!-- q: exact id="9f0a1b2d" answer="#" -->
   With Rooftop Runner's rules, what does `tileAt(level, -1, 3)` return?

   <details><summary>Answer</summary>

   `#`: left and right of the map count as walls.

   </details>

3. <!-- q: exact id="3c4d5e6a" answer="3" -->
   A level's text is these three rows: `..*..`, `#*..*`, `#####`. How many items does `find(level, "*")` return?

   <details><summary>Answer</summary>

   3: one in the first row and two in the second.

   </details>

## Before moving on
<!-- bite: e6a06c81-56d3-45b3-a401-c5f230f036b4 -->

You're done when level 1 is drawn from the text file and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/07-collisions-1/index|Collisions 1: Boxes That Overlap]]. Ada still ignores the tiles. First we need to know when two boxes touch.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/06-the-level-as-a-grid/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py the-level-as-a-grid/typescript` runs the tests and checks this page still shows the same `level.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 1defe0ba-ddaf-4b4a-a50b-f091a53f791d -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 6 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
