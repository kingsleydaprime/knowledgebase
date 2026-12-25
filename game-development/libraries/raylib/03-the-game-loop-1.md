---
id: 96d28630-eebc-49f5-86a6-ecf77cd56553
---

# The Game Loop 1: Frames and Delta Time

**A game loop is: read what happened, change the world a little, draw it, repeat — and the amount the world changes each time is speed multiplied by how long the last frame took.**

## Before you start
<!-- bite: 4ff66777-6376-4011-9793-3200d5947929 -->

You have [[game-development/libraries/raylib/02-your-first-window|Your First Window]] running: `main.c` opens the window and repaints the still frame. Read [[game-development/03-frame-time-and-delta-time|Frame Time and Delta Time]] for why speeds are multiplied by `dt`.

After this lesson you will be able to:

- keep a steady frame rate with `SetTargetFPS`;
- measure each frame's `dt` with `GetFrameTime()` and move Ada at 220 px/s at any frame rate;
- explain, with numbers, why moving "3 pixels per frame" is a bug and not a shortcut.

## What a game loop is
<!-- bite: cc3ebb22-b86c-468e-8e14-5a4eb0e85235 -->

How does Ada run at the same speed on every screen? Last lesson's loop repainted the same frame forever. Now Ada runs to the right on her own, at 220 pixels per second on a 60 Hz screen, a 120 Hz screen, or a tired old laptop that manages 30 frames a second.

## Where we stopped
<!-- bite: bb9d2103-a0dc-4bd6-9557-09bbdc8b11aa -->

`main.c` draws the sky, the rooftop strip and Ada's box between `BeginDrawing()` and `EndDrawing()`, forever, unchanged.

## Frames arrive whenever the screen is ready
<!-- bite: 69216a57-7d3e-45cf-b5dc-1ff513864be8 -->

`GetFrameTime()` returns how many seconds the previous frame took — that returned time is the one new idea in this lesson: the frame's **dt** (delta time), the real duration of the last frame. `SetTargetFPS(60)` from [[game-development/libraries/raylib/02-your-first-window|lesson 02]] waits out the rest of each 1/60 s budget, so on a fast machine every frame lasts almost exactly $1/60$ s. But the budget is a cap, not a promise: a slow machine misses it, and the frame takes longer. `GetFrameTime()` tells the truth either way.

The rule from [[game-development/03-frame-time-and-delta-time|the core lesson]] is one line:

$$\text{distance moved} = \text{speed} \times dt$$

**Formula:** distance $= v \times dt$. **What we know:** $v = 220$ px/s. **What we want:** distance in one frame, at different frame rates.

| Frame rate | $dt$ | Distance that frame, $220 \times dt$ | Distance in one second |
|---|---|---|---|
| 30 fps | $1/30$ s | **7.33 px** | 220 px |
| 60 fps | $1/60$ s | **3.67 px** | 220 px |
| 144 fps | $1/144$ s | **1.53 px** | 220 px |

The steps are different sizes, but the total per second is the same. Contrast that with "move 3 px per frame": in one second that covers $3 \times 30 = 90$ px on a slow screen and $3 \times 144 = 432$ px on a fast one. Same code, two different games. That is the bug `dt` exists to prevent:

![After one second, 3 px per frame covers 180 px at 60 Hz and 432 px at 144 Hz, while 220 times dt covers 220 px at both](../../images/gd-frame-rate-movement.svg)

## Terms used in this lesson
<!-- bite: 9b4191eb-b9f0-4731-acd2-a634fa36d114 -->

1. **Frame**: A frame is one pass around the loop: world changed, picture drawn and shown. At 60 fps a frame gets $1000/60 \approx 16.67$ ms of real time.
2. **dt**: dt (delta time) is how long the last frame took, in seconds — `GetFrameTime()` returns exactly this. Movement is always speed times dt, never speed times "one frame".
3. **Frame cap**: The frame cap (`SetTargetFPS(60)`) is the most frames per second the loop will run. It waits out the rest of the budget when the drawing finishes early; it cannot slow a machine that is already too slow.

## Step 1: Ada runs
<!-- bite: 54e017f7-7820-4d38-a07e-4dada5f7f991 -->

Replace `main.c` with the loop from [[game-development/libraries/raylib/02-your-first-window|lesson 02]] plus one moving number:

```c
#include <math.h>
#include "raylib.h"

#define WIDTH 640
#define HEIGHT 352
#define SPEED 220.0f          /* px per second */

static const Color SKY = {125, 211, 252, 255};
static const Color ROOF = {180, 83, 9, 255};
static const Color ADA = {37, 99, 235, 255};

int main(void) {
    InitWindow(WIDTH, HEIGHT, "Rooftop Runner");
    SetTargetFPS(60);

    float x = 100.0f;         /* a float: she moves 3.67 px a frame, not whole pixels */
    while (!WindowShouldClose()) {
        float dt = GetFrameTime();     /* seconds since the last frame */

        x += SPEED * dt;
        if (x > WIDTH) x = -20.0f;    /* walked off the right edge: wrap round */

        BeginDrawing();
        ClearBackground(SKY);
        DrawRectangle(0, 288, WIDTH, 64, ROOF);
        DrawRectangle((int)lroundf(x), 260, 20, 28, ADA);
        EndDrawing();
    }

    CloseWindow();
    return 0;
}
```

Three things to notice:

1. `x` is a float and stays a float. She moves $220/60 \approx 3.67$ px per frame, and rounding to whole pixels every step would throw the fractions away. Round only when drawing: `lroundf(x)` converts to the nearest whole pixel for `DrawRectangle`.
2. Ada's $y$ is now 260, not 200. Her box is 28 high, so her bottom is at $260 + 28 = 288$ — exactly the top of the rooftop strip. She stands on the roof now.
3. The wrap (`x = -20`, one box-width off the left edge) is training wheels so the movement stays visible. The level replaces it in [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]].

**Done when** Ada's box crosses the 640 px window in about 3 seconds ($640 / 220 \approx 2.9$ s) and wraps back to the left, standing on the rooftop strip the whole way.

## Step 2: prove the speed is the screen's, not the code's
<!-- bite: cc5479bf-6de1-48bd-9b95-90bf843849c2 -->

Change `SetTargetFPS(60)` to `SetTargetFPS(30)` and run again. Half as many frames per second, each with twice the `dt` — she still crosses in about 3 seconds, just in bigger, choppier steps. Now change the move line to `x += 3.0f` (per frame, no `dt`) and run at both caps: at 60 fps she covers 180 px in a second; at 30 fps she crawls at half that. Put `SPEED * dt` and the 60 cap back.

**Done when** you have seen both behaviours and the line is `x += SPEED * dt` again. That crawl is the single most common beginner bug in game programming, and you have now met it on purpose.

## Your project so far
<!-- bite: 6831644a-725b-45f1-ac70-4fd4953a00c0 -->

```text
rooftop-runner/
├── version.c   ← prints raylib's version: the install works (lesson 01)
├── Makefile    ← builds main.c into rooftop-runner (lesson 01)
└── main.c      ← a dt loop: Ada's box runs right at 220 px/s at any frame rate
```

One variable moves now. The problem with this loop is hiding in Step 2: when the frame rate drops, the steps get bigger, and physics simulated in uneven steps behaves unevenly. The next lesson fixes the step size itself.

## Common pitfalls
<!-- bite: 34764e55-0552-49a3-9912-1fc09b93f40f -->

1. **Moving per frame.** `x += 3.0f` looks fine on your monitor and is a different game on everyone else's. Speeds are per second, multiplied by `dt`, always.
2. **Rounding the position every step.** `x = (float)lroundf(x + SPEED * dt)` discards up to half a pixel per frame and she stutters. Keep the float, round only the drawing.
3. **Integer dt.** `GetFrameTime()` returns seconds as a `float` (about 0.0167). Storing it in an `int` makes it 0 forever, and Ada never moves. This is the C version of forgetting `/ 1000.0` in millisecond clocks.
4. **No frame cap at all.** Without `SetTargetFPS`, the loop spins and redraws as fast as the computer can, burning the fan. This subject caps at 60 until [[game-development/libraries/raylib/04-the-game-loop-2|lesson 04]] makes the cap unnecessary for correctness (it still uses one for sanity).

## Check your understanding
<!-- bite: 2b91d9d3-f6e9-4d3d-a465-4b78bde04a06 -->

1. <!-- q: exact id="dda0e9d9" answer="7.33" sigfigs="3" -->
   Ada runs at 220 px/s. On a screen drawing 30 frames a second, how many pixels does she move in one frame? Give the distance.

   <details><summary>Answer</summary>

   **Formula:** distance $= v \times dt$. **What we know:** $v = 220$ px/s, $dt = 1/30$ s. Distance $= 220 \times (1/30) \approx 7.33$ px.

   </details>

2. <!-- q: exact id="8569ac23" answer="432" -->
   A game moves its player 3 px per frame, with no `dt`. How many pixels does the player cover in one second on a 144 Hz screen?

   <details><summary>Answer</summary>

   $3 \times 144 = 432$ px in that second — nearly twice the intended 220 px/s, because "per frame" silently means "per screen".

   </details>

3. <!-- q: open id="bc316709" -->
   `SetTargetFPS(60)` is set, so why does the code still need `GetFrameTime()`? When would the frame take longer than 1/60 s anyway?

   <details><summary>Answer</summary>

   Model answer: the cap only waits out the rest of the budget when drawing finishes early; it cannot make a slow frame fast. Any frame whose work takes longer than 1/60 s — a busy scene, a slow machine, a hiccup — lasts longer, and only the measured `dt` says by how much. Multiplying speed by that real `dt` keeps the distance per second right at every frame rate.

   </details>

## Before moving on
<!-- bite: 472056bb-5127-4abd-a298-9e4d4654204b -->

You're done when Ada crosses the window in about 3 seconds at a 60 cap and at a 30 cap, and you have seen the per-frame crawl with your own eyes.

**Next:** [[game-development/libraries/raylib/04-the-game-loop-2|The Game Loop 2: a Fixed Timestep]]. The average speed is right now, but every step is a different size — next lesson makes every step exactly 1/60 s.

## About this lesson
<!-- bite: a758eaa5-da19-4f10-afa1-1eb167fbf05f -->

- **Not run yet:** the game hasn't been run by you, so the timings here are what the code should do, not what you measured. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]]. Read [[game-development/03-frame-time-and-delta-time|the core lesson]] alongside it.
- **Written:** 2026-12-12.
