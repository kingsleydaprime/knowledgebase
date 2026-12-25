---
id: cd8ac4f1-f9ef-42de-908a-93ce37cec264
---

# Your First Window

**raylib is a small C library that opens a window for you and lets you draw on it with function calls, one frame at a time.**

## Before you start
<!-- bite: f9f7df85-37e2-439f-87ea-ba0ad8f39182 -->

You have the project from [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|Installing a C Compiler and raylib]]: the `rooftop-runner` folder, `version.c` proving raylib works, and the `Makefile` that builds `main.c`.

After this lesson you will be able to:

- open a raylib window of an exact size and title it;
- draw filled rectangles at pixel positions, and say where a rectangle's corners are;
- explain why the window needs a loop even when nothing moves, and why drawing happens between `BeginDrawing()` and `EndDrawing()`.

## What raylib is
<!-- bite: fadacefe-f3f8-4793-8afc-ed1a19126d04 -->

What do you need before anything can move? Everything is installed. Now we open a 640 × 352 window, paint the sky, draw one rooftop strip along the bottom, and put Ada on it as a blue box. Nothing moves yet — that is the next two lessons.

## Where we stopped
<!-- bite: d8bad24f-df2a-4d79-8003-cffcd597e540 -->

[[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|Lesson 01]] left a compiler check, not a game: `version.c` prints raylib's version and exits. The `Makefile` already builds a `main.c` that does not exist yet. This lesson writes it.

## Drawing happens between Begin and End
<!-- bite: df5cab48-c5d3-47c6-ae4e-3d08f2e11183 -->

`InitWindow(640, 352, "Rooftop Runner")` creates the window. From then on, raylib keeps two copies of the picture: the one you are drawing into, and the one on screen. `BeginDrawing()` says "start a new picture", your draw calls paint into it, and `EndDrawing()` shows it and waits for the next frame. That pair is raylib's version of what Pygame does with `flip()`: until `EndDrawing()` runs, the player sees the previous frame, or nothing.

Coordinates work the way they do on every screen in this course: $(0, 0)$ is the **top-left** corner, $x$ grows to the right and $y$ grows **downwards**. `DrawRectangle(x, y, w, h, colour)` starts at its top-left corner and stretches $w$ pixels right and $h$ pixels down:

![2D screen coordinates: x grows to the right, y grows downwards from the top-left corner, so the point at 100, 200 is in the lower left](../../images/gd-canvas-coords.svg)

So Ada's box at `(100, 200, 20, 28)` covers $x = 100$ to $120$ and $y = 200$ to $228$. Falling means $y$ getting **bigger**. The core lesson [[game-development/01-what-game-development-actually-is|01 — What Game Development Actually Is]] explains why screens work this way.

## The window is a program, not a picture
<!-- bite: e9dd7b02-dd79-436f-8f9e-58b455af7b43 -->

One more piece before code: the window is not a picture, it is a program the operating system expects you to talk to. Close-button clicks and key presses arrive whether you ask or not, and raylib only processes them while your loop keeps running. If the loop stops, the OS decides your window has frozen and offers to kill it. So even a still picture needs a loop that checks `WindowShouldClose()`, draws, and ends the frame, forever, until the player closes the window.

A colour in raylib is a `Color` — four numbers, red, green, blue and alpha (how solid it is), each 0 to 255. `(Color){125, 211, 252, 255}` is a light blue you can name once and reuse, the same way `SKY` is named below.

## Terms used in this lesson
<!-- bite: 84d9c64f-c8f5-4268-ac9b-d1ed8572e3d7 -->

1. **Frame**: A frame is one pass around the loop: check for closing, draw the picture, show it. This lesson draws the same frame about 60 times a second; later lessons change the picture between frames.
2. **Drawing buffer**: The off-screen copy of the picture you paint on between `BeginDrawing()` and `EndDrawing()`. `EndDrawing()` swaps it onto the screen.
3. **Colour**: A raylib `Color` is `{red, green, blue, alpha}`, each of its four numbers from 0 (nothing) to 255 (full). Alpha 255 is fully solid.
4. **WindowShouldClose**: The check that asks the operating system "has the player clicked the close button (or pressed Esc)?" It is what ends the loop.

## Step 1: the first program
<!-- bite: e7c2d62a-c0ea-40f8-a26e-0444690d9048 -->

Make `main.c` in the project folder:

```c
#include "raylib.h"

#define WIDTH 640
#define HEIGHT 352

static const Color SKY = {125, 211, 252, 255};    /* light blue */
static const Color ROOF = {180, 83, 9, 255};      /* rooftop brown */
static const Color ADA = {37, 99, 235, 255};      /* Ada's blue, for now a box */

int main(void) {
    InitWindow(WIDTH, HEIGHT, "Rooftop Runner");
    SetTargetFPS(60);

    while (!WindowShouldClose()) {
        BeginDrawing();
        ClearBackground(SKY);
        DrawRectangle(0, 288, WIDTH, 64, ROOF);
        DrawRectangle(100, 200, 20, 28, ADA);
        EndDrawing();
    }

    CloseWindow();
    return 0;
}
```

Read it against the ideas above:

- `InitWindow(640, 352, ...)` is 20 tiles of 32 px across and 11 down, the same size every Rooftop Runner in this vault uses, so the level file and the numbers from the core lessons fit unchanged.
- `SetTargetFPS(60)` caps the loop at 60 frames a second. Without it the loop runs as fast as the computer can draw, and the fan spins up for nothing. [[game-development/libraries/raylib/03-the-game-loop-1|Lesson 03]] makes this cap matter.
- `ClearBackground(SKY)` paints every pixel. It runs first each frame because it wipes the last frame away: whatever we draw after it lands on a clean sky. Drawing order is painting order.
- The rooftop strip is `(0, 288, 640, 64)`: its top edge is at $y = 288$, and $288 + 64 = 352$, so it ends exactly at the bottom of the window.
- `CloseWindow()` closes the window cleanly when the loop exits. Skip it and the window may hang around after the program ends.

## Step 2: run it
<!-- bite: fd65ffb8-bbd5-46fc-ba70-7c9e06d00484 -->

From the project folder:

```bash
make
./rooftop-runner
```

(On Windows in the w64devkit terminal from [[game-development/libraries/raylib/01-installing-a-c-compiler-and-raylib|lesson 01]], the same two commands work, with `./rooftop-runner.exe` if it built an `.exe`.)

**Done when** a 640 × 352 window titled "Rooftop Runner" opens showing a light-blue sky, a brown strip along the bottom, and a small blue box floating a little left of centre — and clicking the window's close button shuts the program down cleanly, back at your terminal prompt.

## Your project so far
<!-- bite: 6ed8558b-d545-42aa-be68-dacc877df874 -->

```text
rooftop-runner/
├── version.c   ← prints raylib's version: the install works (lesson 01)
├── Makefile    ← builds main.c into rooftop-runner (lesson 01)
└── main.c      ← opens the window and draws one still frame, forever
```

Nothing moves yet: we drew one frame and repaint it forever. A game draws a new frame about 60 times a second, and Ada should move between them — next lesson.

## Common pitfalls
<!-- bite: ac69e6a6-e463-482c-9a87-8814dd85214e -->

1. **Drawing outside `BeginDrawing()`/`EndDrawing()`.** raylib draws into the drawing buffer; calls outside the pair paint nowhere you will see, or draw to last frame's buffer and vanish. Every draw call sits between them.
2. **Forgetting the loop check.** A `while (1)` with no `WindowShouldClose()` shows a window whose close button does nothing, because the OS events pile up unread. The loop must keep asking.
3. **Reading $y$ as "up".** Ada at $y = 200$ in a 352-high window is in the lower half, because $y$ grows downwards. "Move up" means subtracting from $y$.
4. **Drawing Ada before the sky.** `ClearBackground` fills the whole window; drawn after Ada it paints straight over her. Background first, character last, every frame.

## Check your understanding
<!-- bite: 7765e397-bf65-477c-8169-1a264dd10753 -->

1. <!-- q: exact id="5e4caeba" answer="120,228" -->
   Ada is drawn with `DrawRectangle(100, 200, 20, 28, ADA)`. What is the bottom-right corner of the box, as $(x, y)$?

   <details><summary>Answer</summary>

   Bottom-right is top-left plus size: $(100 + 20,\ 200 + 28) = (120, 228)$.

   </details>

2. <!-- q: exact id="9c08f9a4" answer="352" -->
   The rooftop strip is drawn at `(0, 288, 640, 64)`. At what $y$ is its bottom edge?

   <details><summary>Answer</summary>

   $288 + 64 = 352$, the bottom edge of the 352-high window. The strip fills from $y = 288$ to the last pixel row.

   </details>

3. <!-- q: open id="2f894fbf" -->
   Nothing moves in this lesson, so why can the loop not just draw once and sleep forever? What does the loop protect, in your own words?

   <details><summary>Answer</summary>

   Model answer: the window belongs to the operating system, which expects the program to keep running and processing its events — the close click, key presses. If the program sleeps without looping, the OS marks the window not responding and the close button stops working. The loop keeps checking `WindowShouldClose()`, repaints, and ends the frame, so the window stays alive and closable.

   </details>

## Before moving on
<!-- bite: dd296029-000c-43af-b119-87459a6d30bd -->

You're done when the window opens, shows sky, rooftop and Ada's box, closes from its close button, and you can say which corner $(0, 0)$ is and why drawing needs `BeginDrawing()` and `EndDrawing()`.

**Next:** [[game-development/libraries/raylib/03-the-game-loop-1|The Game Loop 1: Frames and Delta Time]]. One repainted frame is a picture; a game is a new picture every 1/60 of a second, with Ada moving between them at a speed that does not depend on the screen.

## About this lesson
<!-- bite: 36131756-890e-4bad-8a29-9de188504de9 -->

- **Not run yet:** the game hasn't been run by you, so what it should show is what the code says, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]].
- **Written:** 2026-12-12.
