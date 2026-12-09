---
id: 738f6a49-fd63-4dda-8ede-461b95514469
---

# Performance

Smooth on your laptop; on a cheap phone? How do we measure frames and skip tiles nobody sees?

## Before you start
<!-- bite: 16d1a3e2-1237-4847-8aa3-56441c259184 -->

You've done [[game-development/libraries/canvas-threejs/16-saving-progress/index|Saving Progress]] and read [[game-development/18-performance-and-the-frame-budget|Performance and the Frame Budget]], which explains reading the worst frames and works out the visible columns.

After this lesson you will be able to:

- record frame times in a ring buffer with `FrameStats`, allocating nothing per frame;
- show the worst frame and the count over budget on a debug overlay;
- draw only the visible tile columns;
- use the browser's Performance panel to find what's slow.

## What perf.ts is
<!-- bite: 9ac52811-798e-40e9-8520-296f0b088ed1 -->

`perf.ts` has two tools. `FrameStats` keeps the last N frame times in a fixed `Float64Array` (a ring buffer) and reports the worst and how many went over 16.67 ms. `visibleColumns` turns the camera's x into the first and last tile columns on screen.

## Where we stopped
<!-- bite: ad5319cc-9909-43a2-bce7-3ce761659027 -->

The game is complete: title, play, goats, sound, saves.

## Step 1: the module
<!-- bite: 9fc136d8-9077-4325-a065-62699d3db680 -->

Make `src/perf.ts`:

```ts
// Measuring frames, and drawing only what the camera can see.
import { TILE } from "./level.ts";

export const BUDGET_MS = 1000 / 60;   // 16.67 ms per frame at 60 frames a second

// The last N frame times, kept in a ring: the oldest is overwritten, nothing is allocated per frame.
export class FrameStats {
  times: Float64Array;
  count = 0;
  next = 0;

  constructor(size: number) {
    this.times = new Float64Array(size);
  }

  add(ms: number): void {
    this.times[this.next] = ms;
    this.next = (this.next + 1) % this.times.length;
    this.count = Math.min(this.count + 1, this.times.length);
  }

  worst(): number {
    let w = 0;
    for (let i = 0; i < this.count; i++) w = Math.max(w, this.times[i]);
    return w;
  }

  overBudget(): number {
    let n = 0;
    for (let i = 0; i < this.count; i++) if (this.times[i] > BUDGET_MS) n++;
    return n;
  }
}

// The tile columns the camera can see: draw these, skip the rest.
export function visibleColumns(camX: number, viewW: number, levelCols: number): { first: number; last: number } {
  const first = Math.max(0, Math.floor(camX / TILE));
  const last = Math.min(levelCols - 1, Math.floor((camX + viewW - 1) / TILE));
  return { first, last };
}
```

## Step 2: measure, and show it on F3
<!-- bite: bfb383a7-c665-45c3-85b7-4002893da9bf -->

In `main.ts`:

```ts
import { FrameStats, visibleColumns } from "./perf.ts";

const stats = new FrameStats(120);   // the last two seconds
let showStats = false;

// in frame(), around the work:
const t0 = performance.now();
advance(loop, frameTime, update);
draw();
stats.add(performance.now() - t0);

// in draw(), last:
if (showStats) ctx.fillText(`worst ${stats.worst().toFixed(1)} ms   over budget ${stats.overBudget()}/120`, 12, 340);

// in the keydown handler:
if (e.code === "F3") { showStats = !showStats; e.preventDefault(); return; }
```

## Step 2: reading the overlay
<!-- bite: 1e345d0f-0840-4013-8abf-09905cc549a2 -->

The overlay shows the worst frame because of charts like this one:

![Twelve frame times averaging 12.5 ms, with two over the 16.67 ms budget: 31.5 and 18.2 ms](../../../images/gd-frame-times.svg)

This measures the time **your code** takes, not the whole frame including the browser's own painting; it's the part you control.

## Step 3: draw only what's on screen
<!-- bite: 0d447bb9-5fcd-49d4-8454-4063ac8afa25 -->

Replace the tile loop in `draw`:

```ts
const { first, last } = visibleColumns(cam.x, 640, level.cols);
for (let tx = first; tx <= last; tx++) {
  for (let ty = 0; ty < level.height; ty++) {
    if (isSolid(level, tx, ty)) ctx.fillRect(tx * TILE, ty * TILE, TILE, TILE);
  }
}
```

![Culling with the camera at 3000 on a 200-column level: columns 93 to 113, 231 tiles drawn instead of 2200](../../../images/gd-culling.svg)

**Done when** F3 shows the overlay, the worst frame stays under 16.67 ms while playing, and the level still draws correctly at both ends.

## Step 4: profile once
<!-- bite: 29df3bb5-5485-4d42-b4ef-69e8a8d62a6d -->

Open the browser's Performance panel, press record, play for ten seconds, and stop. Find the tallest frame and open it: the panel shows which functions took the time. Throttle the CPU (4× or 6× slowdown) and look again; that's roughly a cheap phone.

**Done when** you can name the function that takes the most time in a frame (very likely `draw`).

## Step 5: test it
<!-- bite: 6c0ab7ed-7de1-4463-bec7-9fbd6c2858ca -->

Copy the lab's test to `src/perf.test.ts`. It prints `camera at 3000: 231 tiles drawn instead of 2200`.

**Done when** the three tests pass.

## Your project so far
<!-- bite: 176ed8e5-6fb0-4ba2-ab82-67b7c253cc3f -->

```text
src/
├── main.ts       FrameStats around the frame; F3 overlay; culled tile loop
├── perf.ts       FrameStats, visibleColumns
├── … the rest as before
```

## Common pitfalls
<!-- bite: 1b71735d-08be-4b46-9625-bf71dcd5bd18 -->

1. **Showing the average.** It hides the stutters; show the worst.
2. **A growing array of times.** `times.push(ms)` grows for ever and feeds the garbage collector; the ring buffer doesn't.
3. **Profiling with the developer tools' other panels open.** They slow the page. Close them, or at least compare like with like.

## Check your understanding
<!-- bite: 88c4020b-6956-4067-936f-f7050c87859e -->

1. <!-- q: exact id="0a1b2c3f" answer="35" -->
   Tiles are 32 px, the view is 640 px wide and the level has 40 columns. The camera is at x = 500. What is `last` from `visibleColumns`?

   <details><summary>Answer</summary>

   floor((500 + 640 − 1) ÷ 32) = floor(1139 ÷ 32) = floor(35.6) = 35.

   </details>

2. <!-- q: exact id="4c5d6e7b" answer="12" -->
   A `FrameStats(4)` gets these frame times in order: 30, 12, 11, 10, 9. What does `worst()` return?

   <details><summary>Answer</summary>

   The ring holds only the last 4: 12, 11, 10, 9 (the 30 was overwritten). The worst is 12.

   </details>

3. <!-- q: exact id="8e9f0a1d" answer="2" -->
   The budget is 16.67 ms. A `FrameStats` holds 16, 17, 20 and 15. What does `overBudget()` return?

   <details><summary>Answer</summary>

   17 and 20 are over 16.67: 2.

   </details>

## Before moving on
<!-- bite: 2dfe4cb7-6bb4-4b12-b272-38c283f4a1c6 -->

You're done when the overlay works, the culling draws correctly, and the tests pass.

**Next:** [[game-development/libraries/canvas-threejs/18-shipping-rooftop-runner|Shipping Rooftop Runner]]. Measured and smooth. Time to let other people play.

**Lab:** these files are in [`labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/game-development/libraries/canvas-threejs/17-performance/labs/typescript) beside this lesson. From the vault root, `python3 labs/run.py performance/typescript` runs the tests and checks this page still shows the same `perf.ts`. It needs nothing but Node.

## About this lesson
<!-- bite: a6b9358f-d642-4298-8a12-358f7e6d446c -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Lesson 17 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
