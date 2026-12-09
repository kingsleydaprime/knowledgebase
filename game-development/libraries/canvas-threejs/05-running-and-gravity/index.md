---
id: 3607260a-aa9f-4e12-b84f-1cf1fe9a29fa
---

# Running and Gravity

The box starts and stops dead and can't leave the ground. How do velocity and gravity become code?

## Before you start
<!-- bite: 47b14c4f-b502-4cd0-a61b-be32f22c1874 -->

You've done [[game-development/libraries/canvas-threejs/04-input-and-actions/index|Input and Actions]] and read [[game-development/06-movement-and-gravity|Movement and Gravity]], which works the run-up and the jump arc through by hand (and explains why the game's jump peaks at 101.7 px, not the formula's 106.8).

After this lesson you will be able to:

- keep Ada's state in a `Player` object: position, velocity, size, on the ground;
- speed her up and slow her down with `approach`;
- jump and fall with gravity, landing on a flat floor.

## What player.ts is
<!-- bite: e1bd74d3-3abf-412f-aaac-d9feb42eeabc -->

`player.ts` holds Ada's numbers and one function, `updatePlayer`, that moves her one step. It reads actions from `Input`, never keys. For now the floor is a single line at y = 288 (the top of the brown strip); in lesson 08 the tile map replaces it.

## Where we stopped
<!-- bite: 8fc8d932-23e3-40d6-9098-0e31933fe75a -->

`update` moves a box by actions at a fixed speed.

## Step 1: the module
<!-- bite: 94fe1075-baaa-47b7-b3aa-a695983b3dbf -->

Make `src/player.ts`:

```ts
// Ada: running and jumping, with a flat floor for now (tiles come in lesson 08).
import type { Input } from "./input.ts";

export const GRAVITY = 1800;      // px/s², pulling down
export const RUN_SPEED = 220;     // px/s, top running speed
export const RUN_ACCEL = 2000;    // px/s², speeding up while a direction is held
export const STOP_DECEL = 2400;   // px/s², slowing down when nothing is held
export const JUMP_SPEED = 620;    // px/s, upward speed at take-off
export const MAX_FALL = 900;      // px/s, never fall faster than this
export const FLOOR_Y = 288;       // the top of the rooftop strip

export type Player = { x: number; y: number; w: number; h: number; vx: number; vy: number; onGround: boolean };

export function newPlayer(x: number, y: number): Player {
  return { x, y, w: 20, h: 28, vx: 0, vy: 0, onGround: false };
}

// Move v towards target by at most maxDelta, without overshooting.
export function approach(v: number, target: number, maxDelta: number): number {
  return v < target ? Math.min(v + maxDelta, target) : Math.max(v - maxDelta, target);
}

export function updatePlayer(p: Player, input: Input, dt: number): void {
  const dir = (input.isHeld("right") ? 1 : 0) - (input.isHeld("left") ? 1 : 0);
  p.vx = approach(p.vx, dir * RUN_SPEED, (dir !== 0 ? RUN_ACCEL : STOP_DECEL) * dt);

  if (p.onGround && input.wasPressed("jump")) {
    p.vy = -JUMP_SPEED;
    p.onGround = false;
  }

  p.vy = Math.min(p.vy + GRAVITY * dt, MAX_FALL);   // velocity first…
  p.x += p.vx * dt;                                 // …then position
  p.y += p.vy * dt;

  if (p.y + p.h >= FLOOR_Y) {                       // the floor
    p.y = FLOOR_Y - p.h;
    p.vy = 0;
    p.onGround = true;
  }
}
```

Every number at the top is something you'll tune by playing. Try `GRAVITY = 1200` later and feel how floaty it gets.

## Step 2: use it
<!-- bite: 40f96673-06be-47b6-9ed2-7c36a1535de1 -->

In `main.ts`, replace `x` and `SPEED` with a player and draw her from it:

```ts
import { newPlayer, updatePlayer } from "./player.ts";

const ada = newPlayer(100, 260);

function update(dt: number): void {
  updatePlayer(ada, input, dt);
  input.endStep();
}
// in draw():
ctx.fillStyle = "#2563eb";
ctx.fillRect(Math.round(ada.x), Math.round(ada.y), ada.w, ada.h);
```

## Step 2: what you should see
<!-- bite: 456007c2-9420-44c5-a280-380fa2646b73 -->

This is the jump you should see, step by step:

![The jump arc step by step: the formula says 106.8 px, the game reaches 101.7 px at step 20](../../../images/gd-jump-arc.svg)

**Done when** Ada takes a few frames to reach full speed, slides briefly to a stop when you let go, and jumps about three of her own heights (101.7 px) when you press Space, once per press.

## Step 3: test it
<!-- bite: 28c9a764-5fc6-4be1-b6b0-bdb081d5f8b4 -->

Copy the lab's test to `src/player.test.ts` and run `node --test`. It should print `jump peaked 101.67 px up, on step 20`.

**Done when** the three tests pass: the run-up (33.3 px/s on step 1, 220 on step 7), the 101.7 px jump peaking at step 20, and one take-off per press.

## Your project so far
<!-- bite: e8d8b680-060e-4587-a892-c543aef5221b -->

```text
src/
├── main.ts          update() → updatePlayer(); draw() reads ada
├── player.ts        run, jump, gravity, a flat floor at y = 288
├── input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 4d233b7a-006e-4af7-b870-3f6796c4fe67 -->

1. **Position before velocity.** Keep `vy += …` above `y += …`; swapping them gains energy.
2. **Jumping from the air.** Check `onGround` before jumping, or every press in the air is another jump.
3. **Drawing at fractional pixels.** Round when drawing, never in the physics.

## Check your understanding
<!-- bite: 366d83df-6ee0-4d48-838e-323c17ddf6aa -->

1. <!-- q: exact id="5b6c7d8f" answer="40" -->
   `STOP_DECEL` is 2400 px/s² and the game steps at 1/60 s. By how many px/s does Ada slow each step when no key is held?

   <details><summary>Answer</summary>

   2400 × 1/60 = 40 px/s.

   </details>

2. <!-- q: exact id="9e0f1a2c" answer="6" -->
   Ada runs at 220 px/s and lets go. Slowing by 40 px/s each step, on which step does she stop?

   <details><summary>Answer</summary>

   220 ÷ 40 = 5.5, so the 6th step reaches 0 (`approach` stops exactly at the target).

   </details>

3. <!-- q: mcq id="3b4c5d6f" -->
   Why does `updatePlayer` take an `Input` instead of reading the keyboard itself?

   - [x] so the movement rules don't depend on the browser and can be tested
   - [ ] because the keyboard can only be read once
   - [ ] to make it faster

   <details><summary>Answer</summary>

   It keeps the rules free of browser code: the tests drive it with a plain `Input`, and so could a controller or a replay.

   </details>

## Before moving on
<!-- bite: 95fb3c8a-dd2f-46b8-8fbe-3361788638f9 -->

You're done when Ada runs, stops and jumps as described, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/06-the-level-as-a-grid/index|The Level as a Grid]]. A flat line isn't a level. Next, the rooftops of level 1.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/05-running-and-gravity/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py running-and-gravity/typescript` runs the tests and checks this page still shows the same `player.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: d7c96350-bbdc-466a-9c2d-5783094522da -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 5 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
