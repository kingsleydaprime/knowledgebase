---
id: dfabbdbc-37fd-4e98-9529-8cb147f62fc6
---

# Sprites and Animation

The camera follows a blue box. How do we draw one 32 × 32 frame of Ada's sheet, facing the right way?

## Before you start
<!-- bite: efe9c19e-416a-4981-a7e3-fbb25bf7d4d6 -->

You've done [[game-development/libraries/canvas-threejs/10-the-camera/index|The Camera]] and read [[game-development/12-sprites-and-animation|Sprites and Animation]], which works the source rectangles through four examples.

After this lesson you will be able to:

- load an image and draw one frame of it with the nine-argument `drawImage`;
- pick the animation and frame with `anim.ts`;
- mirror Ada to face left with `ctx.scale(-1, 1)`.

## What anim.ts is
<!-- bite: 234a2299-1efb-47e0-b1bb-95b3171e1e7d -->

`anim.ts` knows the sheet's layout (`ANIMS`: row, frame count and speed for idle, run, jump and fall) and has three functions: `pickAnim` reads Ada's state, `tick` advances the current animation's time (restarting it when the animation changes), and `sourceRect` says which 32 × 32 square of the sheet to copy.

## Where we stopped
<!-- bite: 77714bec-c612-4fae-b338-00783c5f99e2 -->

The whole level scrolls; Ada is a 20 × 28 blue rectangle.

## Step 1: the sheet
<!-- bite: c647c190-6fef-4c71-a316-5496e57181a0 -->

Put Ada's sheet in Vite's `public/` folder, which is served as it is:

```bash
curl -o public/ada-sheet.svg https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/game-development/data/ada-sheet.svg
```

![Ada's sprite sheet: rows idle, run, jump and fall; run at 0.30 s is frame 3, at sx = 96, sy = 32](../../../images/gd-sprite-sheet.svg)

## Step 2: the module
<!-- bite: 21327d6e-6434-45ed-94ca-56f94c41156c -->

Make `src/anim.ts`:

```ts
// Which picture of Ada to draw: pick the animation from what she's doing,
// then the frame from how long she's been doing it.

export const FRAME = 32;   // each picture in the sheet is 32 × 32 px

export type AnimName = "idle" | "run" | "jump" | "fall";
type Anim = { row: number; frames: number; fps: number };

export const ANIMS: Record<AnimName, Anim> = {
  idle: { row: 0, frames: 2, fps: 2 },
  run: { row: 1, frames: 6, fps: 12 },
  jump: { row: 2, frames: 1, fps: 1 },
  fall: { row: 3, frames: 1, fps: 1 },
};

export function pickAnim(p: { vx: number; vy: number; onGround: boolean }): AnimName {
  if (!p.onGround) return p.vy < 0 ? "jump" : "fall";
  return Math.abs(p.vx) > 10 ? "run" : "idle";
}

export type Animator = { name: AnimName; time: number };

// Call once per step. Switching animation starts the new one from its first frame.
export function tick(a: Animator, name: AnimName, dt: number): void {
  if (name !== a.name) { a.name = name; a.time = 0; } else a.time += dt;
}

// The part of the sheet to copy for the current frame.
export function sourceRect(a: Animator): { sx: number; sy: number } {
  const anim = ANIMS[a.name];
  const frame = Math.floor(a.time * anim.fps) % anim.frames;
  return { sx: frame * FRAME, sy: anim.row * FRAME };
}
```

## Step 3: draw her
<!-- bite: 1e8bcb06-f17d-4462-b363-0a1e179ed954 -->

In `main.ts`:

```ts
import { type Animator, FRAME, pickAnim, sourceRect, tick } from "./anim.ts";

const sheet = new Image();
sheet.src = "ada-sheet.svg";
const anim: Animator = { name: "idle", time: 0 };

// in update(), after moving Ada:
tick(anim, pickAnim(ada), dt);

// in draw(), inside the camera's save/restore, replacing Ada's rectangle:
const { sx, sy } = sourceRect(anim);
ctx.save();
ctx.translate(Math.round(ada.x + ada.w / 2), Math.round(ada.y + ada.h - FRAME));   // centre, feet aligned
ctx.scale(ada.facing, 1);                                                         // −1 mirrors her
ctx.drawImage(sheet, sx, sy, FRAME, FRAME, -FRAME / 2, 0, FRAME, FRAME);
ctx.restore();
```

## Step 3: how drawImage cuts out the frame
<!-- bite: 72759fa0-601b-4fbb-ae2b-0577d83685c8 -->

`drawImage(image, sx, sy, sw, sh, dx, dy, dw, dh)` copies the rectangle (sx, sy, sw, sh) of the image to (dx, dy, dw, dh) on the canvas. Drawing at `-FRAME / 2` after translating to her centre is what lets the mirror flip around her middle. Add `ctx.imageSmoothingEnabled = false;` once after getting the context, so the frames stay sharp when the CSS scales the canvas up.

**Done when** Ada breathes slowly standing still, her legs cycle when she runs, she shows the jump pose going up and the fall pose coming down, and she faces whichever way she last ran.

## Step 4: test it
<!-- bite: 1de5397c-52b0-4ef1-8123-90ac81dd8f92 -->

Copy the lab's test to `src/anim.test.ts`.

**Done when** the three tests pass: the four animations from her state, the four source rectangles, and a change restarting time at 0.

## Your project so far
<!-- bite: c30ea7a0-5cb6-4529-8f7c-ce688b85c444 -->

```text
public/ada-sheet.svg
src/
├── main.ts        tick() in update; drawImage from the sheet in draw
├── anim.ts        ANIMS, pickAnim, tick, sourceRect
├── camera.ts, player.ts, collide.ts, level.ts, input.ts, loop.ts
└── *.test.ts
```

## Common pitfalls
<!-- bite: 483d4bba-5579-4f9f-b805-d0f6027f53ef -->

1. **Drawing before the image loads.** For the first frame or two `drawImage` draws nothing; harmless here. For big games, wait for `sheet.decode()` before starting.
2. **Scaling without the translate.** `scale(-1, 1)` mirrors around x = 0, sending Ada to the far left of the level. Translate to her centre first.
3. **Ticking in `draw`.** Animation time belongs to the world: tick in `update`.

## Check your understanding
<!-- bite: ee86228c-5033-4d08-8a97-73b8e550b4a7 -->

1. <!-- q: exact id="8a9b0c1e" answer="128" -->
   The run animation has 6 frames at 12 fps, 32 px wide each. It has been playing for 0.9 s. What is `sx`?

   <details><summary>Answer</summary>

   floor(0.9 × 12) = floor(10.8) = 10; 10 % 6 = 4; sx = 4 × 32 = 128.

   </details>

2. <!-- q: exact id="2c3d4e5b" answer="0" -->
   The idle animation has 2 frames at 2 fps, 32 px wide. It has been playing for 1.2 s. What is `sx`?

   <details><summary>Answer</summary>

   floor(1.2 × 2) = 2; 2 % 2 = 0; sx = 0.

   </details>

3. <!-- q: mcq id="6d7e8f9a" -->
   Ada's box is 20 × 28 and her frame is 32 × 32. Where should the frame be drawn?

   - [x] centred on her box, with its bottom at her feet
   - [ ] at her box's top-left corner
   - [ ] centred on her box, with its top at her head

   <details><summary>Answer</summary>

   Centred across her and standing on the same line as her feet, so she looks like she's on the roof. The extra 4 px goes above her box.

   </details>

## Before moving on
<!-- bite: 4579a6d8-bbdf-4677-8f16-1b269c2fd398 -->

You're done when Ada animates and faces both ways, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/12-goats-1/index|Goats 1: Patrol]]. Ada looks alive. The roofs need a guard.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/11-sprites-and-animation/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py sprites-and-animation/typescript` runs the tests and checks this page still shows the same `anim.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: 17f2bcd5-8594-4b33-af10-53112c639c07 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 11 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
