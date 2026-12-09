---
id: 49251682-028c-4932-bbc5-7df02249d14b
---

# Goats 1: Patrol

Level 1 has a `G` at tile (12, 7). How does that letter become a goat that walks its roof?

## Before you start
<!-- bite: 659b48b0-ec50-4a78-b4f7-c25127ae83f3 -->

You've done [[game-development/libraries/canvas-threejs/11-sprites-and-animation/index|Sprites and Animation]] and read [[game-development/13-enemy-state-machines|Enemy State Machines]], sections 1 and 4 (patrol, and why a state machine).

After this lesson you will be able to:

- make a goat a `Body`, so `moveX` and `moveY` move it like Ada;
- look one pixel ahead for a wall or a drop and turn round;
- spawn every `G` in the level.

## What enemy.ts is (for now)
<!-- bite: 286409c6-1cb1-4baf-8a54-fef72570a040 -->

`enemy.ts` makes goats and moves them. A `Goat` is a `Body` with a direction and an `alive` flag. `blockedAhead` checks the tile one pixel in front of its feet (solid: a wall) and the tile below that (empty: a drop). `updateGoat` turns round when blocked, then moves the goat at 60 px/s with gravity, through the same `moveX` and `moveY` as Ada. In the next lesson it learns to chase.

## Where we stopped
<!-- bite: 9b26101b-b32a-4228-91f5-3cd5bd33b5cc -->

Ada runs, jumps and animates over the whole level, alone.

## Step 1: the module
<!-- bite: 3186b2aa-2a62-4d44-8e55-82b96e490e21 -->

Make `src/enemy.ts`:

```ts
// The goat: walks up and down its rooftop, turning at walls and drops.
import { type Body, moveX, moveY } from "./collide.ts";
import { type Level, TILE, isSolid, toTile } from "./level.ts";
import { GRAVITY, MAX_FALL } from "./player.ts";

export const PATROL_SPEED = 60;   // px/s

export type Goat = Body & { dir: 1 | -1; alive: boolean };

export function newGoat(tx: number, ty: number): Goat {
  const w = 24, h = 20;
  return {
    x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h,
    vx: 0, vy: 0, onGround: false, dir: -1, alive: true,
  };
}

// Is there a wall in front, or no floor in front? Then turn round.
export function blockedAhead(g: Goat, level: Level): boolean {
  const aheadX = g.dir > 0 ? g.x + g.w + 1 : g.x - 1;
  const tx = toTile(aheadX);
  const feet = toTile(g.y + g.h - 1);
  return isSolid(level, tx, feet) || !isSolid(level, tx, feet + 1);
}

export function updateGoat(g: Goat, level: Level, dt: number): void {
  if (!g.alive) return;
  if (blockedAhead(g, level)) g.dir = g.dir === 1 ? -1 : 1;
  g.vx = g.dir * PATROL_SPEED;
  g.vy = Math.min(g.vy + GRAVITY * dt, MAX_FALL);
  g.onGround = false;
  moveX(g, level, g.vx * dt);
  moveY(g, level, g.vy * dt);
}
```

It takes `GRAVITY` and `MAX_FALL` from `player.ts`, so goats fall exactly like Ada.

![The goat patrols between the drop at column 9 and the wall at column 15, turning round at each](../../../images/gd-goat-patrol.svg)

## Step 2: spawn and draw them
<!-- bite: 5fa5f0b4-7a70-4762-8f98-1534a73aebe8 -->

In `main.ts`:

```ts
import { newGoat, updateGoat } from "./enemy.ts";

const goats = find(level, "G").map((t) => newGoat(t.tx, t.ty));

// in update():
for (const g of goats) updateGoat(g, level, dt);

// in draw(), inside the camera's save/restore:
ctx.fillStyle = "#6b7280";
for (const g of goats) if (g.alive) ctx.fillRect(Math.round(g.x), Math.round(g.y), g.w, g.h);
```

The goat is a grey box for now; a goat sprite sheet works exactly like Ada's.

**Done when** the goat walks left from its start, turns at the gap, walks right, turns at the little wall of rooftop, and keeps going. Ada passes straight through it: touching comes next lesson.

## Step 3: test it
<!-- bite: eae5a014-9465-45e1-a1ab-6ee03bebb573 -->

Copy the lab's test to `src/enemy.test.ts`. It runs 20 seconds of patrol on level 1 and prints how far the goat walked.

**Done when** both tests pass and it prints `patrolled x 320.0 to 479.0, turned 9 times` (the exact count can be one off, depending on the step it turns on).

## Your project so far
<!-- bite: 78f9eacf-c671-439f-bd45-5a86d479e073 -->

```text
src/
├── main.ts       goats spawned from G, updated and drawn
├── enemy.ts      Goat, newGoat, blockedAhead, updateGoat (patrol)
├── anim.ts, camera.ts, player.ts, collide.ts, level.ts, input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 4f8a38b2-82e0-4f30-a5f6-66101a463c06 -->

1. **Looking ahead from the centre.** The goat turns half a body too late and hangs over the drop. Look from its leading edge.
2. **Checking the tile at its feet only.** It finds walls but walks straight off ledges. Check below as well.
3. **A separate movement system for enemies.** Reusing `moveX`/`moveY` means goats land, stop at walls and fall exactly like Ada.

## Check your understanding
<!-- bite: c5577fa2-6560-42fb-9b97-690317b7f1e1 -->

1. <!-- q: exact id="0e1f2a3c" answer="164" -->
   Tiles are 32 px. A goat 24 px wide spawns from a `G` at tile (5, 3), centred across its tile. What is its x?

   <details><summary>Answer</summary>

   x = 5 × 32 + (32 − 24) ÷ 2 = 160 + 4 = 164.

   </details>

2. <!-- q: exact id="4a5b6c7e" answer="135" -->
   A goat patrols at 60 px/s with steps of 1/60 s. How many steps does it take to walk 135 px?

   <details><summary>Answer</summary>

   60 ÷ 60 = 1 px per step, so 135 steps (2.25 s).

   </details>

3. <!-- q: mcq id="8c9d0e1a" -->
   When does `blockedAhead` return true?

   - [x] the tile one pixel ahead at its feet is solid, or the tile below that is empty
   - [ ] Ada is in front of it
   - [ ] it has walked 160 px
   - [ ] it's on the ground

   <details><summary>Answer</summary>

   A solid tile ahead is a wall; an empty tile under the next step is a drop. Either way it turns.

   </details>

## Before moving on
<!-- bite: 50c66cf9-a570-473c-b395-94d0539c6a7d -->

You're done when the goat patrols its roof for ever and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/13-goats-2/index|Goats 2: Chasing and Stomping]]. A goat that ignores Ada isn't much of a guard.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/12-goats-1/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py goats-1/typescript` runs the tests and checks this page still shows the same `enemy.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 1f77650b-9e7d-4ee2-be84-74253099861c -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Lesson 12 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
