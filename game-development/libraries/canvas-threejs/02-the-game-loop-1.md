---
id: 9b5c15c6-7188-4f79-9445-6e07a0f8e773
---

# The Game Loop 1: Frames and Delta Time

We drew one frame and stopped. How does a page ask for the next one, and keep Ada's speed the same everywhere?

## Before you start
<!-- bite: 83610c23-67b3-4ca5-bc7f-4a82b7f5e5fb -->

You've done [[game-development/libraries/canvas-threejs/01-your-first-frame|Your First Frame]], and read [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]] for why speeds are multiplied by `dt`.

After this lesson you will be able to:

- run a loop with `requestAnimationFrame`;
- measure each frame's `dt` in seconds from the time the browser passes in;
- move Ada at 220 px/s on any screen.

## What requestAnimationFrame is
<!-- bite: 91131a61-eb93-4828-831d-e60336836372 -->

`requestAnimationFrame(callback)` asks the browser to call your function just before it next paints the screen, usually 60 times a second (or 120, or 144, matching the monitor). It passes your function the current time in milliseconds. Call it again at the end of your function and you have a loop that runs exactly as often as the screen can show it, and pauses by itself when the tab is hidden.

## Where we stopped
<!-- bite: b0b838a1-9b90-4895-935b-1b0c58658710 -->

`src/main.ts` draws the sky, a rooftop and Ada's box once.

## Step 1: a loop
<!-- bite: e934f669-bdc9-4faf-95f0-0a98ed656314 -->

Replace `src/main.ts`:

```ts
const canvas = document.querySelector<HTMLCanvasElement>("#game")!;
const ctx = canvas.getContext("2d")!;

const SPEED = 220;                    // px per second
let x = 100;
let last = performance.now();

function frame(now: number): void {
  const dt = (now - last) / 1000;     // ms → seconds
  last = now;

  x += SPEED * dt;                    // move
  if (x > 640) x = -20;               // wrap round, for now

  ctx.fillStyle = "#7dd3fc";
  ctx.fillRect(0, 0, 640, 352);
  ctx.fillStyle = "#b45309";
  ctx.fillRect(0, 288, 640, 64);
  ctx.fillStyle = "#2563eb";
  ctx.fillRect(Math.round(x), 260, 20, 28);

  requestAnimationFrame(frame);       // ask for the next frame
}

requestAnimationFrame(frame);
```

## Step 1: what to notice
<!-- bite: 93125935-a8cf-4932-98d7-ee2b3b6d8c53 -->

Three things to see:

1. The browser gives `now` in **milliseconds**; divide by 1000 once, here, so every speed is per second.
2. The whole picture is redrawn every frame, starting with the sky, which wipes the last frame.
3. `Math.round(x)` draws at a whole pixel, so the box stays crisp.

**Done when** Ada's box crosses the 640 px canvas in about 3 seconds (640 ÷ 220 = 2.9 s) and wraps back to the left.

## Step 2: prove it doesn't depend on the screen
<!-- bite: b5e161d5-32fa-4ce4-96dd-72906073952e -->

This is the picture from the core lesson, and Step 2 makes you see it for yourself:

![After one second, 3 px per frame covers 180 px at 60 Hz and 432 px at 144 Hz, while 220 times dt covers 220 px at both](../../images/gd-frame-rate-movement.svg)

Open the browser's developer tools, find the rendering or performance panel, and throttle the CPU (Chrome: Performance → CPU 4× slowdown). The frame rate drops, but the box still takes about 3 seconds to cross: each slower frame has a bigger `dt`. Now change the move to `x += 3` (per frame) and throttle again: it crawls. Put `SPEED * dt` back.

**Done when** you've seen both, and the line is `x += SPEED * dt` again.

## Your project so far
<!-- bite: 1af1f832-b19d-437e-aa18-d07767b2dd95 -->

```text
rooftop-runner/
├── index.html
└── src/
    └── main.ts       a requestAnimationFrame loop: Ada's box crosses at 220 px/s
```

## Common pitfalls
<!-- bite: e9f12872-6066-4806-8882-0b1124dadcc7 -->

1. **Calling `frame()` directly instead of through `requestAnimationFrame`.** It runs as fast as it can, freezes the tab, and never paints.
2. **Forgetting `/ 1000`.** `dt` in milliseconds makes Ada move 1000 times too far.
3. **A huge first `dt`.** If `last` started at 0, the first frame would have a `dt` of seconds. Start it at `performance.now()`.
4. **Switching tabs.** The loop pauses while the tab is hidden, and the first frame back has a big `dt`; the next lesson clamps it.

## Check your understanding
<!-- bite: 700a9f2d-5afd-4fbf-8b31-67db59fc1a1f -->

1. <!-- q: mcq id="1b2c3d4f" -->
   How often does the browser call a `requestAnimationFrame` callback?

   - [x] about once per screen refresh (60, 120 or 144 times a second), and not while the tab is hidden
   - [ ] exactly 60 times a second everywhere
   - [ ] as fast as the computer can
   - [ ] once per second

   <details><summary>Answer</summary>

   Once per screen refresh, matching the monitor, and it pauses in hidden tabs.

   </details>

2. <!-- q: exact id="5a6b7c8e" answer="0.025" -->
   The browser calls `frame` with `now` = 1025 and the previous call had `now` = 1000. What is `dt` in seconds?

   <details><summary>Answer</summary>

   (1025 − 1000) ÷ 1000 = 0.025 s.

   </details>

3. <!-- q: exact id="9d0e1f2b" answer="5.5" -->
   Ada moves at 220 px/s. A frame has `dt` = 0.025 s. How far does she move that frame?

   <details><summary>Answer</summary>

   220 × 0.025 = 5.5 px.

   </details>

## Before moving on
<!-- bite: 433dd742-96f3-4be1-b0c9-c1b1d52198a0 -->

You're done when Ada crosses in about 3 seconds whatever the frame rate.

**Next:** [[game-development/libraries/canvas-threejs/03-the-game-loop-2/index|The Game Loop 2: a Fixed Timestep]]. The box moves at the right speed, but every frame's step is a different size. Physics needs the same step every time.

## Related
<!-- bite: 2d912540-ba9c-4723-93ba-d824bb5af7f1 -->

- [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]]: the idea, worked by hand.

## About this lesson
<!-- bite: e8687f9e-4bb3-429b-8cb6-6ad83f452bf9 -->

- **Not run yet:** the page hasn't been opened in a browser yet, so what you should see is what it should show. Listed in labs/README.md, "Labs not run yet" (Rooftop Runner in the browser).
- **Level:** beginner. Lesson 2 of 18 on Rooftop Runner, in [[game-development/libraries/canvas-threejs/index|Canvas and Three.js]].
- **Written:** 2026-12-09.
