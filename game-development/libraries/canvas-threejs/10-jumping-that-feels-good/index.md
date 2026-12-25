---
id: e78c9af2-3ead-4b4d-a948-81bb98b27e0a
---

# Jumping That Feels Good

**The final `player.ts` adds three forgiving rules to Ada's jump: coyote time, a jump buffer and a variable jump height.**

## Before you start
<!-- bite: 4521d189-09d6-4102-b214-e208156f0e85 -->

You've done [[game-development/libraries/canvas-threejs/09-collisions-2/index|Collisions 2]] and read [[game-development/10-game-feel|Game Feel]], which explains the three rules and why they count steps instead of seconds.

After this lesson you will be able to:

- add coyote time and a jump buffer with two step counters;
- cut the jump short when jump is released while rising;
- remember which way Ada faces, for drawing later.

## What changes in player.ts
<!-- bite: dd9b99c5-fede-4a59-9de4-fe53d4baa12c -->

Ada only jumps with her feet on a roof: correct, and mean. Next, the three forgiving rules. `Player` gains three fields: `coyote` (steps of grace left since she was on the ground), `buffer` (steps a jump press is remembered) and `facing` (1 right, −1 left). The jump rule becomes "a remembered press and recent ground, together", and a release while rising halves `vy`. This is the final `player.ts`; nothing else in it changes for the rest of the game.

## Where we stopped
<!-- bite: 06a0eabd-a4f7-4620-89ff-c8b150013f6a -->

Ada moves through the tiles, lands, and jumps only when `onGround`.

## Step 1: the final player.ts
<!-- bite: ee9f1f5c-6c0c-4627-9933-e61dc0046db2 -->

Replace `src/player.ts`:

```ts
// Ada: running, gravity, jumping, and the small tricks that make jumping feel fair.
import { type Body, moveX, moveY } from "./collide.ts";
import type { Input } from "./input.ts";
import { type Level, TILE } from "./level.ts";

export const GRAVITY = 1800;      // px/s², pulling down
export const RUN_SPEED = 220;     // px/s, top running speed
export const RUN_ACCEL = 2000;    // px/s², speeding up while a direction is held
export const STOP_DECEL = 2400;   // px/s², slowing down when nothing is held
export const JUMP_SPEED = 620;    // px/s, upward speed at take-off
export const MAX_FALL = 900;      // px/s, never fall faster than this
export const COYOTE_STEPS = 6;    // can still jump for 6 steps (0.1 s) after leaving a ledge
export const BUFFER_STEPS = 6;    // a jump pressed up to 6 steps before landing still counts
export const JUMP_CUT = 0.5;      // letting go of jump early halves the upward speed

export type Player = Body & { coyote: number; buffer: number; facing: 1 | -1 };

export function newPlayer(tx: number, ty: number): Player {
  const w = 20, h = 28;
  return {
    x: tx * TILE + (TILE - w) / 2, y: (ty + 1) * TILE - h, w, h,
    vx: 0, vy: 0, onGround: false, coyote: 0, buffer: 0, facing: 1,
  };
}

// Move v towards target by at most maxDelta, without overshooting.
export function approach(v: number, target: number, maxDelta: number): number {
  return v < target ? Math.min(v + maxDelta, target) : Math.max(v - maxDelta, target);
}

export function updatePlayer(p: Player, input: Input, level: Level, dt: number): void {
  // 1. Running
  const dir = (input.isHeld("right") ? 1 : 0) - (input.isHeld("left") ? 1 : 0);
  p.vx = approach(p.vx, dir * RUN_SPEED, (dir !== 0 ? RUN_ACCEL : STOP_DECEL) * dt);
  if (dir !== 0) p.facing = dir as 1 | -1;

  // 2. Jumping: remember the press for a few steps, allow it for a few steps after the ledge
  if (input.wasPressed("jump")) p.buffer = BUFFER_STEPS;
  if (p.buffer > 0 && p.coyote > 0) {
    p.vy = -JUMP_SPEED;
    p.buffer = 0;
    p.coyote = 0;
  }
  if (input.wasReleased("jump") && p.vy < 0) p.vy *= JUMP_CUT;   // a short tap, a short hop

  // 3. Gravity, then move: x first, then y
  p.vy = Math.min(p.vy + GRAVITY * dt, MAX_FALL);
  p.onGround = false;
  moveX(p, level, p.vx * dt);
  moveY(p, level, p.vy * dt);

  // 4. Count the timers down
  p.coyote = p.onGround ? COYOTE_STEPS : Math.max(0, p.coyote - 1);
  p.buffer = Math.max(0, p.buffer - 1);
}
```

Look at the order inside `updatePlayer`: the jump check uses `coyote` from the **end of the last step**, and the counters are updated **after** the move, from this step's `onGround`.

![Coyote time: a jump pressed 1 to 6 steps after the last step on the ledge still works; from step 7 she falls](../../../images/gd-coyote.svg)

## Step 2: feel it
<!-- bite: 64ce2cb2-c514-4b51-90e0-d12d6ecf79e6 -->

`main.ts` needs no change. Play:

1. Run off the end of the first rooftop and press jump just after leaving it: she still jumps.
2. Press jump just before landing: she jumps the moment she lands.
3. Tap jump: a short hop. Hold it: a full jump.

![Holding jump peaks at 101.7 px; releasing after 5 steps peaks at 57.6 px](../../../images/gd-jump-cut.svg)

**Done when** all three work. Then try `COYOTE_STEPS = 20` to feel what "too much grace" looks like (she visibly runs on air), and put it back to 6.

## Step 3: test it
<!-- bite: d530cd72-9248-4d87-877f-b00bdd2f99f3 -->

Copy the lab's test to `src/player.test.ts` (it replaces [[game-development/libraries/canvas-threejs/06-running-and-gravity/index|lesson 06]]'s). It sets up each case directly, with a small level of its own.

**Done when** the four tests pass: a press with coyote time left jumps, one without doesn't, a buffered press jumps the step after landing, and the jump cut gives 57.6 px against 101.7.

## Your project so far
<!-- bite: b1991534-a814-4922-be21-e2b9d530682f -->

```text
src/
├── player.ts     run, jump, gravity, tiles, coyote time, buffer, cut, facing
├── collide.ts, level.ts, input.ts, loop.ts, main.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: d1493ca0-f14f-4011-94a1-0fb5ad7555b8 -->

1. **Updating `coyote` before the jump check.** Then walking off a ledge loses a step of grace, and standing still can block a jump on the landing step.
2. **Not zeroing both counters on a jump.** A second press inside the window jumps again in mid-air.
3. **Cutting while falling.** Check `p.vy < 0`, or releasing jump on the way down slows the fall.

## Check your understanding
<!-- bite: da1189d6-fa56-40ae-958a-5adb53ce27c6 -->

1. <!-- q: exact id="4c5d6e7a" answer="150" -->
   `COYOTE_STEPS` is changed to 9, with steps of 1/60 s. How many milliseconds of coyote time is that?

   <details><summary>Answer</summary>

   9 × 1000 ÷ 60 = 150 ms.

   </details>

2. <!-- q: exact id="8e9f0a1c" answer="−250" accept="-250" -->
   `JUMP_CUT` is 0.5. Ada is rising at `vy` = −500 when the player releases jump. What is `vy` straight after the cut (before gravity)?

   <details><summary>Answer</summary>

   −500 × 0.5 = −250.

   </details>

3. <!-- q: mcq id="2d3e4f5b" -->
   With these rules, which of these makes Ada jump?

   - [x] jump pressed 3 steps after walking off a ledge
   - [ ] jump pressed 10 steps after walking off a ledge
   - [ ] jump held down since before she landed, never pressed again
   - [ ] jump released while she's falling

   <details><summary>Answer</summary>

   Only the first: 3 steps is inside the 6-step coyote window. Holding the key isn't a new press, and releasing doesn't jump.

   </details>

## Before moving on
<!-- bite: e2a6b233-dc0a-4e9a-a5b4-49da13ca73bc -->

You're done when the three rules work in play and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/11-the-camera/index|The Camera]]. Half the level is off screen. Time for a camera that follows her.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/10-jumping-that-feels-good/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py jumping-that-feels-good/typescript` runs the tests and checks this page still shows the same `player.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: c87b50f5-f538-4ae7-841f-764fa67a6c84 -->

- **Level:** intermediate. In [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
