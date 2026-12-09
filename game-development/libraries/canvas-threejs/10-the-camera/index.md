---
id: 11891b79-3201-4a7a-b192-a3f83a609e1f
---

# The Camera

The flag is off screen and Ada runs out of view. How do we follow her without moving anything in the game?

## Before you start
<!-- bite: c35b6725-860e-405a-aa7b-ce1d9a3abad4 -->

You've done [[game-development/libraries/canvas-threejs/09-jumping-that-feels-good/index|Jumping That Feels Good]] and read [[game-development/11-cameras|Cameras]], which works the dead zone and clamping through five examples.

After this lesson you will be able to:

- follow Ada with a dead zone using `camera.ts`;
- draw the world through the camera with `ctx.translate`;
- draw the HUD on top in screen coordinates.

## What camera.ts is
<!-- bite: ba6ad519-e3ac-42af-a8f9-84340847dc49 -->

`camera.ts` holds the camera's position and two functions: `follow` moves it when Ada's centre leaves the dead zone (64 px either side of the middle) and clamps it to the level; `toScreen` converts a level position to a screen one. The canvas does the shifting for us: `ctx.translate(-cam.x, 0)` moves everything drawn after it.

## Where we stopped
<!-- bite: 686c4fad-cbd9-4af8-998e-6f0261f0aa0b -->

Ada plays well on the left half of the level; the right half can't be seen.

## Step 1: the module
<!-- bite: 5d885ac3-8c6f-47a5-b30a-b8d702e603da -->

Make `src/camera.ts`:

```ts
// The camera: which 640 × 352 window of the level is on screen.
import type { Box } from "./collide.ts";

export const VIEW_W = 640;
export const VIEW_H = 352;
export const DEAD_ZONE = 64;   // Ada can move 64 px either side of the middle before the camera follows

export type Camera = { x: number; y: number };

export function follow(cam: Camera, target: Box, levelWidth: number): void {
  const centre = target.x + target.w / 2;
  const left = cam.x + VIEW_W / 2 - DEAD_ZONE;
  const right = cam.x + VIEW_W / 2 + DEAD_ZONE;
  if (centre < left) cam.x -= left - centre;
  else if (centre > right) cam.x += centre - right;
  cam.x = Math.max(0, Math.min(cam.x, levelWidth - VIEW_W));   // never show past the level's ends
}

// Where a point in the level appears on the screen.
export function toScreen(cam: Camera, x: number, y: number): { sx: number; sy: number } {
  return { sx: Math.round(x - cam.x), sy: Math.round(y - cam.y) };
}
```

`import type` brings in only the `Box` type, which disappears when the code runs, so `camera.ts` doesn't load `collide.ts` at all.

![The camera's dead zone: Ada's centre at 400 is 16 px past the zone's right edge at 384, so the camera moves 16 px](../../../images/gd-dead-zone.svg)

## Step 2: follow and draw through it
<!-- bite: 7d3f07a8-37cf-4082-ab59-0158819ba932 -->

In `main.ts`:

```ts
import { follow, type Camera } from "./camera.ts";

const cam: Camera = { x: 0, y: 0 };

// in update(), after moving Ada:
follow(cam, ada, level.cols * TILE);

// in draw():
ctx.fillStyle = "#7dd3fc";
ctx.fillRect(0, 0, 640, 352);                   // the sky doesn't scroll
ctx.save();
ctx.translate(-Math.round(cam.x), -Math.round(cam.y));
// … tiles, puff-puff, Ada: all exactly as before, in level coordinates …
ctx.restore();
ctx.fillStyle = "#111827";
ctx.font = "16px system-ui";
ctx.fillText(`Puff-puff ${puffs.filter((p) => p.got).length}/${puffs.length}`, 12, 22);   // HUD, screen coordinates
```

**Done when** Ada can run the whole level, the view only scrolls once she's past the middle area, it stops scrolling at both ends, and the puff-puff counter stays in the top-left corner.

## Step 3: test it
<!-- bite: bc23e437-1e33-4a35-8bc6-d7df1a8bd18b -->

Copy the lab's test to `src/camera.test.ts`.

**Done when** the four tests pass: moving 16, staying inside the zone, clamping at 0 and 640, and a goat at 900 drawn at 260.

## Your project so far
<!-- bite: a8ddbe49-10d9-412d-b49c-44e41deca5c9 -->

```text
src/
├── main.ts        follow(); draw() → save, translate, world, restore, HUD
├── camera.ts      follow, toScreen
├── player.ts, collide.ts, level.ts, input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 11c591fb-3903-4fc9-bf41-a578f8a76a84 -->

1. **No `save`/`restore`.** The translate stays on, and the HUD and next frame's sky are drawn shifted.
2. **Translating by a fraction.** Round `cam.x`, or the pixel art shimmers while scrolling.
3. **Following in `draw`.** Follow in `update`, with the world, so the camera moves in fixed steps too.

## Check your understanding
<!-- bite: 5bc59465-7d80-433a-92c8-1cc439791bfb -->

1. <!-- q: exact id="6f7a8b9d" answer="66" -->
   The camera is at 0, the canvas is 640 wide, and the dead zone is 64 px either side of the middle. Ada's centre is at 450. Where does `follow` put the camera?

   <details><summary>Answer</summary>

   The zone's right edge is 0 + 320 + 64 = 384. 450 − 384 = 66, so the camera moves to 66.

   </details>

2. <!-- q: exact id="0c1d2e3a" answer="1360" -->
   A level is 2000 px wide and the canvas 640. What is the largest `cam.x` after clamping?

   <details><summary>Answer</summary>

   2000 − 640 = 1360.

   </details>

3. <!-- q: exact id="4e5f6a7c" answer="212" -->
   `toScreen` rounds to whole pixels. The camera is at 300 and a puff-puff is at level x = 512.4. What `sx` does `toScreen` return?

   <details><summary>Answer</summary>

   round(512.4 − 300) = round(212.4) = 212.

   </details>

## Before moving on
<!-- bite: 985b43c2-6a37-4aad-956c-42366838653b -->

You're done when the whole level scrolls into view as Ada runs and the HUD stays put.

**Next:** [[game-development/libraries/canvas-threejs/11-sprites-and-animation/index|Sprites and Animation]]. Ada is still a blue box. Time for her sprite sheet.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/10-the-camera/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py the-camera/typescript` runs the tests and checks this page still shows the same `camera.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 245281f2-87e1-4dd5-b04a-9a7bc7165eee -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 10 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
