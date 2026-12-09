---
id: c9093162-67bd-4740-a542-97da316e3d20
---

# Collisions 2: Pushing Out of the Tiles

We can tell when boxes overlap. Now roofs must hold Ada up and walls stop her: move, check, push back.

## Before you start
<!-- bite: ca74047c-10a5-4022-9060-9580f06de917 -->

You've done [[game-development/libraries/canvas-threejs/07-collisions-1/index|Collisions 1]] and read [[game-development/09-collision-response|Collision Response]], which works the wall push (x = 140) and the landing (y = 36) through by hand and explains why x and y move separately.

After this lesson you will be able to:

- move a body through the tile map with `moveX` and `moveY`;
- set `onGround` from a landing and use it for jumping;
- start Ada on her `P` tile and send her back there when she falls off the roofs.

## What moveX and moveY are
<!-- bite: a0e0b726-00fe-4dfb-a1cc-e4458c7aaa3e -->

`moveX` and `moveY` are the core lesson's method as two functions. Each moves a `Body` (a `Box` with velocity and `onGround`) along one axis, finds the tile its leading edge entered, and if that tile is solid, puts the body flush against it and zeroes its velocity on that axis. `moveY` downwards also sets `onGround`. Goats will use the same two functions in lesson 12.

## Where we stopped
<!-- bite: ba0f34ec-7ec9-4171-bd4f-6d52d93716a1 -->

Ada runs on a flat line; puff-puff vanish on touch; the rooftops are drawn but not solid.

## Step 1: the module
<!-- bite: 14fe0857-1e0a-41e3-af14-6a5917399d5f -->

Replace `src/collide.ts` with the version that also moves bodies:

```ts
// Boxes, and moving a box through the tile map without passing into solid tiles.
import { type Level, TILE, isSolid, toTile } from "./level.ts";

export type Box = { x: number; y: number; w: number; h: number };   // x, y = top-left corner
export type Body = Box & { vx: number; vy: number; onGround: boolean };

const EPS = 0.001;  // so a box that exactly touches a tile edge isn't counted as inside it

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

// Move along x only. If the box ends up inside a solid tile, push it back to the tile's edge.
export function moveX(b: Body, level: Level, dx: number): boolean {
  b.x += dx;
  const top = toTile(b.y);
  const bottom = toTile(b.y + b.h - EPS);
  if (dx > 0) {
    const tx = toTile(b.x + b.w - EPS);
    for (let ty = top; ty <= bottom; ty++) {
      if (isSolid(level, tx, ty)) { b.x = tx * TILE - b.w; b.vx = 0; return true; }
    }
  } else if (dx < 0) {
    const tx = toTile(b.x);
    for (let ty = top; ty <= bottom; ty++) {
      if (isSolid(level, tx, ty)) { b.x = (tx + 1) * TILE; b.vx = 0; return true; }
    }
  }
  return false;
}

// Move along y only. Landing on a tile sets onGround.
export function moveY(b: Body, level: Level, dy: number): boolean {
  b.y += dy;
  const left = toTile(b.x);
  const right = toTile(b.x + b.w - EPS);
  if (dy > 0) {
    const ty = toTile(b.y + b.h - EPS);
    for (let tx = left; tx <= right; tx++) {
      if (isSolid(level, tx, ty)) { b.y = ty * TILE - b.h; b.vy = 0; b.onGround = true; return true; }
    }
  } else if (dy < 0) {
    const ty = toTile(b.y);
    for (let tx = left; tx <= right; tx++) {
      if (isSolid(level, tx, ty)) { b.y = (ty + 1) * TILE; b.vy = 0; return true; }
    }
  }
  return false;
}
```

![Moving right into a wall: the box moves 3.67 px to a right edge of 161.67, inside column 5, and is pushed back to x = 140](../../../images/gd-resolve-x.svg)

## Step 2: Ada uses the tiles
<!-- bite: 6b980cc8-d7c3-4fb3-8c45-9ec41248c54e -->

In `src/player.ts`, three changes. The `Player` becomes a `Body`; `newPlayer` takes Ada's start **tile** and stands her on it ([[game-development/07-tile-maps|Tile Maps]] worked this out: tile (1, 7) gives (38, 228)); and the flat floor goes, replaced by the two moves:

```ts
import { type Body, moveX, moveY } from "./collide.ts";
import { type Level, TILE } from "./level.ts";

export type Player = Body;

export function newPlayer(tx: number, ty: number): Player {
  const w = 20, h = 28;
  return { x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h, vx: 0, vy: 0, onGround: false };
}

// in updatePlayer(p, input, level, dt), replacing the position lines and the floor:
p.vy = Math.min(p.vy + GRAVITY * dt, MAX_FALL);
p.onGround = false;
moveX(p, level, p.vx * dt);
moveY(p, level, p.vy * dt);
```

`updatePlayer` now takes the `level` too. Delete `FLOOR_Y`.

## Step 3: start and fall
<!-- bite: f277d167-5d65-4742-a547-7210ab22be10 -->

In `main.ts`:

```ts
const start = find(level, "P")[0];
const ada = newPlayer(start.tx, start.ty);

// in update(), after updatePlayer:
if (ada.y > level.height * TILE) Object.assign(ada, newPlayer(start.tx, start.ty));   // fell off: back to the start
```

**Done when** Ada stands on the first rooftop, can't walk through the platform at columns 5 to 8 (she can jump onto it), and falling into the gap at columns 8 to 9 puts her back at the start.

## Step 4: test it
<!-- bite: 09fe8448-96f7-4741-b6c9-d2e832f09c9b -->

Copy the lab's test to `src/collide.test.ts` (it replaces the last one, and uses a tiny level of its own).

**Done when** the four tests pass: the wall push to 140, the landing at 36 on the ground, standing still staying at 36, and touching the wall exactly not counting as inside it.

## Your project so far
<!-- bite: 8cabbc8d-02ba-4729-b797-c0f1d118cae0 -->

```text
src/
├── main.ts       Ada starts on P, respawns after a fall
├── collide.ts    overlaps, overlapAmount, moveX, moveY
├── player.ts     a Body that moves through the level
├── level.ts, input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 41d4062c-513d-4be3-a560-d58b01509091 -->

1. **Moving both axes, then resolving.** Ada snags on the seams between floor tiles. x, then y.
2. **Not resetting `onGround` before the moves.** She can jump in mid-air after walking off a ledge.
3. **Removing the `EPS`.** She sticks to walls she's only touching.

## Check your understanding
<!-- bite: 7d63c7d9-9ed5-479d-9f14-270dc0016186 -->

1. <!-- q: exact id="2f3a4b5d" answer="168" -->
   Tiles are 32 px. A goat 24 px wide walks right and its right edge enters solid column 6. Where is its x after `moveX` pushes it back?

   <details><summary>Answer</summary>

   x = 6 × 32 − 24 = 192 − 24 = 168.

   </details>

2. <!-- q: exact id="6b7c8d9f" answer="128" -->
   Tiles are 32 px. Ada jumps and her top edge enters solid row 3. Where is her y after `moveY` pushes her back down?

   <details><summary>Answer</summary>

   Just below row 3: y = (3 + 1) × 32 = 128. Her upward speed becomes 0 and she starts to fall.

   </details>

3. <!-- q: mcq id="0a1b2c3e" -->
   Why do `moveX` and `moveY` subtract a tiny `EPS` from the right and bottom edges?

   - [x] so a box exactly touching a tile isn't counted as inside it
   - [ ] to stop tunnelling
   - [ ] to make movement smoother
   - [ ] because floats can't hold 32

   <details><summary>Answer</summary>

   An edge at exactly x = 160 is the first pixel of the next tile. Without the epsilon, a box resting against a wall would count as inside it.

   </details>

## Before moving on
<!-- bite: 05e08f28-91cb-4de2-8eb1-5b16a845defa -->

You're done when Ada stands, walks into walls, lands on platforms and falls through gaps, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/09-jumping-that-feels-good/index|Jumping That Feels Good]]. The jump is honest now, and harsh. Next, the three rules that make it fair.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/08-collisions-2/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py collisions-2/typescript` runs the tests and checks this page still shows the same `collide.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 46cbbd94-e636-4ae8-bc03-a41e84764582 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Lesson 8 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
