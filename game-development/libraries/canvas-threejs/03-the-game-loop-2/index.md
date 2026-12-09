---
id: 3e4ca9e1-1aa9-4322-adef-2ae3665b6f48
---

# The Game Loop 2: a Fixed Timestep

Every frame hands the world a different `dt`. How do we fit fixed 1/60 s steps into frames that come whenever?

## Before you start
<!-- bite: 1b9706ba-60a9-422a-beeb-d9269900b700 -->

You've done [[game-development/libraries/canvas-threejs/02-the-game-loop-1|The Game Loop 1]] and read [[game-development/04-the-fixed-timestep|The Fixed Timestep]], which works the accumulator through by hand.

After this lesson you will be able to:

- write the accumulator as its own small module, `loop.ts`;
- test it without a browser;
- drive it from `requestAnimationFrame`.

## What loop.ts is
<!-- bite: 781e23b2-8269-4253-bff8-501c47cb569a -->

`loop.ts` is the fixed-timestep accumulator from the core lesson as a module with one function, `advance`. You give it the last frame's time and a `step` function; it calls `step(DT)` as many times as the saved-up time allows, clamped to a quarter of a second, and returns alpha. It knows nothing about the browser, which is what lets us test it with Node.

## Where we stopped
<!-- bite: 662caafd-0928-47ad-ac99-14b7d0759e41 -->

`main.ts` moves Ada's box by `SPEED * dt` inside a `requestAnimationFrame` loop.

## Step 1: the module
<!-- bite: 5a4ce3e0-18a9-4c09-9e8d-db552a4c439a -->

Make `src/loop.ts`:

```ts
// The fixed-timestep loop: the game always moves in steps of exactly 1/60 s,
// however fast or slow the screen draws.

export const DT = 1 / 60;        // one simulation step, in seconds
export const MAX_FRAME = 0.25;   // never catch up more than a quarter of a second

export type Loop = { acc: number };  // time waiting to be simulated

export function newLoop(): Loop {
  return { acc: 0 };
}

// Feed in how long the last frame took. Runs `step` 0, 1 or more times
// and returns how far we are towards the next step (0 to 1), for drawing.
export function advance(loop: Loop, frameTime: number, step: (dt: number) => void): number {
  loop.acc += Math.min(frameTime, MAX_FRAME);
  while (loop.acc >= DT) {
    step(DT);
    loop.acc -= DT;
  }
  return loop.acc / DT;
}
```

## Step 2: test it
<!-- bite: a7fe160b-dc73-4332-86e8-dcbc0eb3899f -->

Make `src/loop.test.ts` with the test from this lesson's lab (below). TypeScript needs to know about Node's test runner, or `npm run build` will complain about the test files later, so install Node's types once:

```bash
npm install --save-dev @types/node
node --test
```

## Step 2: what the test checks
<!-- bite: 39858acf-028a-4426-8907-c0753d6440f9 -->

The first test feeds in the four frames from the core lesson (10, 10, 10 and 50 ms) and expects 0, 1, 0 and 3 steps, the same as the picture:

![The accumulator over frames of 10, 10, 10 and 50 ms: 0, 1, 0 and 3 steps](../../../images/gd-accumulator.svg)

**Done when** all three tests pass and print `steps 0, 1, 0, 3; 13.33 ms left over` and `a 2 s stall ran 15 steps` (14 is also fine: see pitfall 3).

## Step 3: drive it from the browser
<!-- bite: d29e5b52-1c33-4903-bc6e-ba4a7262cf11 -->

In `main.ts`, the frame now only measures time and hands it to `advance`; the moving happens in `update`, which always gets exactly `DT`:

```ts
import { advance, newLoop } from "./loop.ts";

const loop = newLoop();

function update(dt: number): void {
  x += SPEED * dt;                    // dt is always 1/60 here
  if (x > 640) x = -20;
}

function frame(now: number): void {
  const frameTime = (now - last) / 1000;
  last = now;
  advance(loop, frameTime, update);
  draw();                             // the drawing code from lesson 02, moved into draw()
  requestAnimationFrame(frame);
}
```

## Step 3: if your editor complains
<!-- bite: dd70b167-4d6e-41e6-8461-8140d643a244 -->

Vite's template allows importing `.ts` files by name (`allowImportingTsExtensions` in `tsconfig.json`); if your editor complains, check that setting is `true`.

**Done when** the box moves exactly as before, and switching tabs for ten seconds and back no longer makes it leap: the clamp limits the catch-up to a quarter of a second.

## Your project so far
<!-- bite: af9cc37f-647f-4fb7-a2dc-23cf434af6db -->

```text
src/
├── main.ts         requestAnimationFrame → advance(loop, frameTime, update) → draw()
├── loop.ts         the fixed-timestep accumulator
└── loop.test.ts    three tests
```

## Common pitfalls
<!-- bite: 98e795de-1fa6-402b-8f2f-aef526944e53 -->

1. **Passing `frameTime` to `update`.** Then nothing is fixed. `update` takes the `dt` that `advance` gives it, which is always `DT`.
2. **Drawing inside `update`.** With 3 steps in a frame you'd draw 3 times. Draw once per frame, after `advance`.
3. **Expecting exactly 15 steps from a 0.25 s catch-up.** 0.25 is 15 × 1/60 only on paper; in floating point the last step can fall a hair short, giving 14. The test accepts "at most 15".

## Check your understanding
<!-- bite: 92aad090-94fa-4ca4-8529-8f11c96048cf -->

1. <!-- q: mcq id="2c3d4e5a" -->
   Why is `loop.ts` written without any browser code?

   - [x] so it can be tested with Node, and reused by any front end
   - [ ] because browsers can't run TypeScript
   - [ ] to make it faster
   - [ ] because Vite requires it

   <details><summary>Answer</summary>

   Keeping the rule apart from the browser lets `node --test` check it, and the same module would work behind a different renderer.

   </details>

2. <!-- q: exact id="6e7f8a9c" answer="2" -->
   `DT` is 1/60 s and the accumulator holds 0 s. `advance` is called with a frame time of 0.04 s. How many times is `step` called?

   <details><summary>Answer</summary>

   0.04 s = 40 ms, which holds two 16.67 ms steps (33.33 ms), leaving 6.67 ms. 2 times.

   </details>

3. <!-- q: open id="0b1c2d3f" -->
   Where does drawing happen, and why not inside `update`?

   <details><summary>Answer</summary>

   Once per frame, after `advance` returns. `update` can run several times in one frame (or none), and drawing several times a frame would waste time without changing what the player sees.

   </details>

## Before moving on
<!-- bite: 43cfe5b6-c124-462e-a563-f9d470f0a08d -->

You're done when the tests pass and the box moves smoothly with `update` getting a fixed `DT`.

**Next:** [[game-development/libraries/canvas-threejs/04-input-and-actions/index|Input and Actions]]. The box moves on its own. Time to let the player drive it.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/03-the-game-loop-2/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py the-game-loop-2/typescript` runs the tests and checks this page still shows the same `loop.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 85012229-fb22-469c-9202-a69aad50a79d -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 3 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
