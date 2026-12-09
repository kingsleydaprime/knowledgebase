---
id: d943c0fd-52c2-48f1-9d7f-7974d9155780
---

# Collisions 1: Boxes That Overlap

Ada walks through the rooftops as if they were painted on. First the game must know when two boxes touch.

## Before you start
<!-- bite: 71e241c8-c75f-4eee-9825-34d23b18da80 -->

You've done [[game-development/libraries/canvas-threejs/06-the-level-as-a-grid/index|The Level as a Grid]] and read [[game-development/08-collision-detection|Collision Detection]], which works the overlap test through three cases.

After this lesson you will be able to:

- write `overlaps` and `overlapAmount` for axis-aligned boxes;
- test the overlapping, touching and one-axis cases;
- see a collision happen on screen.

## What collide.ts is
<!-- bite: 3042a9f1-2aaf-4c6d-b1ff-d88f4da6b038 -->

`collide.ts` starts with a `Box` type (top-left x, y, width, height) and two functions: `overlaps`, true only when the boxes overlap on both axes, and `overlapAmount`, how far they overlap on each. In the next lesson it grows the functions that move Ada through the tiles.

## Where we stopped
<!-- bite: 6f452681-d87f-494f-ac2d-47cf42870766 -->

Level 1 is drawn; Ada runs on a flat line and ignores it.

## Step 1: the module
<!-- bite: 572bfe54-2991-4ea4-8ac4-d4da753bd4e1 -->

Make `src/collide.ts`:

```ts
// Boxes, and whether two of them overlap.

export type Box = { x: number; y: number; w: number; h: number };   // x, y = top-left corner

// Two boxes overlap when they overlap on x AND on y.
export function overlaps(a: Box, b: Box): boolean {
  return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
}

// How far they overlap on each axis (0 when they don't touch on that axis).
export function overlapAmount(a: Box, b: Box): { dx: number; dy: number } {
  const dx = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
  const dy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
  return { dx: Math.max(0, dx), dy: Math.max(0, dy) };
}
```

![Three pairs of boxes: overlapping by 20 by 20, touching at an edge (not overlapping), and overlapping on x but not on y](../../../images/gd-aabb-cases.svg)

## Step 2: see it
<!-- bite: b9cc5a96-ee99-4e34-b55d-aeb6e9eb11e7 -->

Collect the first puff-puff by touch. In `main.ts`, keep a list of puff-puff boxes with a `got` flag, check them in `update`, and only draw the ones not yet got:

```ts
import { overlaps } from "./collide.ts";

const puffs = find(level, "*").map((t) => ({ x: t.tx * TILE + 8, y: t.ty * TILE + 8, w: 16, h: 16, got: false }));

// in update(), after moving Ada:
for (const p of puffs) if (!p.got && overlaps(ada, p)) p.got = true;
```

The puff-puff at tile (2, 6) is just above the start; jump into it.

**Done when** jumping into the first puff-puff makes it disappear.

## Step 3: test it
<!-- bite: 36a499e7-7b4d-4b85-8139-d74db99eab31 -->

Copy the lab's test to `src/collide.test.ts`. Besides the three cases in the picture, it checks that Ada standing exactly on a rooftop, feet at 256 and roof at 256, only touches it.

**Done when** the four tests pass.

## Your project so far
<!-- bite: 46acef0d-9905-407c-98cc-20a530d183b1 -->

```text
src/
├── main.ts        puff-puff collected by overlap
├── collide.ts     Box, overlaps, overlapAmount
├── level.ts, player.ts, input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 00f00e77-341b-4493-89d8-5e31b9d3cabb -->

1. **`<=` in `overlaps`.** Then touching counts, and the next lesson's standing-on-the-floor case breaks.
2. **Mixing a puff-puff's tile with its box.** The tile is 32 px; the puff-puff box is 16 px, 8 px in from the tile's corner.
3. **Forgetting `got`.** Without it the check passes every step she stands there.

## Check your understanding
<!-- bite: a50f3cc6-ac6a-428d-b849-f59e1e8a17c2 -->

1. <!-- q: mcq id="7e8f9a0c" -->
   Box A is at (0, 0), 32 × 32. Box B is at (32, 0), 32 × 32. What does `overlaps(A, B)` return?

   - [ ] true
   - [x] false

   <details><summary>Answer</summary>

   A ends at x = 32 where B starts; `32 < 32` is false. They touch, but don't overlap.

   </details>

2. <!-- q: exact id="1d2e3f4b" answer="8" -->
   A puff-puff box is at (72, 200), 16 × 16. Ada is at (60, 190), 20 × 28. What is dx from `overlapAmount`?

   <details><summary>Answer</summary>

   Ada's right edge is 60 + 20 = 80; the puff-puff's is 72 + 16 = 88. dx = min(80, 88) − max(60, 72) = 80 − 72 = 8.

   </details>

## Before moving on
<!-- bite: 1bca7b24-819f-4252-b131-570325790df1 -->

You're done when the puff-puff disappears on touch and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/08-collisions-2/index|Collisions 2: Pushing Out of the Tiles]]. Knowing they overlap is half the job. Next, Ada stands on the rooftops.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/07-collisions-1/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py collisions-1/typescript` runs the tests and checks this page still shows the same `collide.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 1405ca2a-c0ac-4656-897a-2598c1798590 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 7 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
