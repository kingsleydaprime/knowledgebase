---
id: 3bfafdc4-5ea6-43f7-b401-60ff4fbe9b80
---

# Performance

**Measure the worst frame, not the average — one 31.5 ms frame in a row of 10 ms frames is a visible stutter the average hides — and draw only the tile columns the camera can see.**

## Before you start
<!-- bite: 844ea17a-2560-4eba-8d54-8d058cbe592a -->

You have [[game-development/libraries/raylib/17-saving-progress|Saving Progress]]: the game is complete — title, play, goats, sound, saves. Read [[game-development/18-performance-and-the-frame-budget|Performance and the Frame Budget]], which explains reading the worst frames and works out the visible columns.

After this lesson you will be able to:

- record frame times in a ring buffer with `FrameStats`, allocating nothing per frame;
- show the worst frame and the count over budget on an F3 overlay;
- draw only the visible tile columns;
- profile a run with `gprof` and name its slowest function.

## What the worst frame tells you
<!-- bite: 4e108b15-94f9-4561-ac13-83c0a87806ed -->

Why measure the worst frame, not the average? This game is tiny and will likely never stutter, but these are the two habits that find out why a bigger game does: a ring buffer of frame times on an F3 overlay, and culling everything off screen.

## Terms used in this lesson
<!-- bite: 5df29b72-4e60-4e0f-a8c6-7b93b673220d -->

1. **Frame budget**: The frame budget is the time one frame may take: at 60 frames a second, $1000 / 60 = 16.67$ ms. Over budget, the frame stutters.
2. **Ring buffer**: A ring buffer is a fixed-size array written in a circle: each new value overwrites the oldest, and nothing is allocated per frame. Here: the last 120 frame times (two seconds), held in the `FrameStats` struct itself.
3. **Culling**: Culling is skipping work the player cannot see. For tiles: computing the first and last visible columns from the camera, and drawing only those.

## Where we stopped
<!-- bite: 4165c7ff-7cac-4079-900c-185686a86e3b -->

The game is complete and (on any modern machine) smooth — but nothing proves it, and the tile loop still draws all 440 tiles of level 1 every frame, seen or not.

## Step 1: the module
<!-- bite: 7741bbb1-4fc2-47a5-97d0-0e07f6c6d8f0 -->

Make `perf.h` and `perf.c`:

```c
#ifndef PERF_H
#define PERF_H

/* Measuring frames, and drawing only what the camera can see. */

#define BUDGET_MS (1000.0f / 60.0f)   /* 16.67 ms per frame at 60 frames a second */
#define STATS_SIZE 120                /* the last two seconds of frame times */

/* The last N frame times, kept in a ring: the oldest is overwritten,
   nothing is allocated per frame. */
typedef struct {
    float times[STATS_SIZE];
    int count;                      /* stored so far, up to STATS_SIZE */
    int next;                       /* ring position to overwrite next */
} FrameStats;

void perf_init(FrameStats *stats);
void perf_add(FrameStats *stats, float ms);
float perf_worst(const FrameStats *stats);
int perf_over_budget(const FrameStats *stats);

/* The tile columns the camera can see: draw these, skip the rest. */
void perf_visible_columns(float cam_x, int view_w, int level_cols,
                          int *first, int *last);

#endif
```

```c
#include <math.h>
#include "perf.h"
#include "level.h"

void perf_init(FrameStats *stats) {
    stats->count = 0;
    stats->next = 0;
}

void perf_add(FrameStats *stats, float ms) {
    stats->times[stats->next] = ms;
    stats->next = (stats->next + 1) % STATS_SIZE;
    if (stats->count < STATS_SIZE) stats->count++;
}

float perf_worst(const FrameStats *stats) {
    float worst = 0.0f;
    for (int i = 0; i < stats->count; i++) {
        if (stats->times[i] > worst) worst = stats->times[i];
    }
    return worst;
}

int perf_over_budget(const FrameStats *stats) {
    int over = 0;
    for (int i = 0; i < stats->count; i++) {
        if (stats->times[i] > BUDGET_MS) over++;
    }
    return over;
}

void perf_visible_columns(float cam_x, int view_w, int level_cols,
                          int *first, int *last) {
    int f = (int)floorf(cam_x / TILE);
    int l = (int)floorf((cam_x + view_w - 1.0f) / TILE);
    *first = f < 0 ? 0 : f;
    *last = l > level_cols - 1 ? level_cols - 1 : l;
}
```

Unlike the Python version of this module, the ring's size is fixed in the struct (`STATS_SIZE`, 120) rather than chosen at construction — there is no allocation to size, and `main.c` owns one `FrameStats` for the life of the game.

## Step 2: measure, and show it on F3
<!-- bite: 788bad4a-9f51-4f87-8d07-9a64069705a0 -->

In `main.c`, keep a `FrameStats` and a toggle next to the other state, and time the frame's own work with raylib's `GetTime()` — its high-resolution clock in seconds. (`GetFrameTime()` already measures the frame for the accumulator in [[game-development/libraries/raylib/03-the-game-loop-1|lesson 03]]; this measures *your code's* share of it, which is the part you control.)

```c
static FrameStats stats;
static int show_stats;
```

```c
    perf_init(&stats);
```

```c
    while (!WindowShouldClose()) {
        double frame_start = GetTime();
```

```c
        EndDrawing();
        perf_add(&stats, (float)((GetTime() - frame_start) * 1000.0));
```

F3 toggles the overlay, read once per frame beside the menu keys (and `IsKeyPressed` needs no repeat guard — it is already one frame per press):

```c
        if (IsKeyPressed(KEY_F3)) show_stats = !show_stats;
```

In the draw code, last, in screen coordinates:

```c
        if (show_stats) {
            char line[64];
            snprintf(line, sizeof line, "worst %.1f ms   over budget %d/%d",
                     (double)perf_worst(&stats), perf_over_budget(&stats), STATS_SIZE);
            DrawText(line, 12, HEIGHT - 24, 20, INK);
        }
```

## Step 2b: reading the overlay
<!-- bite: c1fbfbf1-8abf-474c-8783-c6e35359376f -->

Press F3 and play for a few seconds. The number to watch is `worst`:

![Twelve frame times averaging 12.5 ms, with two over the 16.67 ms budget: 31.5 and 18.2 ms](../../images/gd-frame-times.svg)

The average of those twelve frames is a comfortable 12.5 ms, yet two of them — 31.5 and 18.2 ms — blew the budget and stuttered. That is why the overlay leads with the worst frame and a count over budget, never the average.

## Step 3: draw only what's on screen
<!-- bite: ae6a36a6-84b5-40ad-88b4-b4716f1f3f97 -->

`draw_level` takes the camera's x and draws only the visible columns:

```c
static void draw_level(const Level *level, float cam_x) {
    int first, last;
    perf_visible_columns(cam_x, WIDTH, level->cols, &first, &last);
    for (int ty = 0; ty < level->height; ty++) {
        for (int tx = first; tx <= last; tx++) {
```

and the call site passes `cam.x`:

```c
        draw_level(&level, cam.x);
```

![Culling with the camera at 3000 on a 200-column level: columns 93 to 113, 231 tiles drawn instead of 2200](../../images/gd-culling.svg)

On level 1 the saving is modest — 20 or 21 of 40 columns instead of 40 — but the habit is the point: on a 200-column level it is 231 tiles drawn instead of 2,200, and on a real game it is the difference between keeping up and not. (Puff-puff, goats and Ada are few and mostly on screen; the tiles were the thousands. Cull the crowd, not the cast.)

The Makefile recipe gains `perf.c` (as part of the full source list — `make` builds every module):

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c mixer.c tones.c modes.c save.c perf.c -o rooftop-runner $(LIBS)
```

**Done when** F3 shows the overlay, the worst frame stays under 16.67 ms while playing, and the level still draws correctly at both ends — first column 0 at the start, last column 39 at the flag.

## Step 4: profile once
<!-- bite: 56663d09-636b-46a0-9254-53257e30fab9 -->

C has no browser Performance panel, but gcc ships a profiler: compile a *separate* profiling binary with `-pg`, play a few seconds, quit with the window's close button (the report is written when the program exits), then read it with `gprof`. From the project folder, with every source file named:

```bash
gcc -Wall -Wextra -std=c99 -pg main.c loop.c input.c player.c level.c collide.c camera.c anim.c enemy.c combat.c mixer.c tones.c modes.c save.c perf.c -o rooftop-runner-prof $(pkg-config --cflags --libs raylib) -lm
./rooftop-runner-prof
gprof ./rooftop-runner-prof gmon.out | head -20
```

Read the top of the flat profile — the functions sorted by the time spent *in* them. Then, to feel what a slow machine does, there is no CPU throttle knob here; instead, look at the overlay while dragging other windows around and see what the worst frame does when the machine is busy.

**Done when** you can name the function that takes most of a frame's time (very likely the draw code inside `main`, or `player_update` — and under `-pg` everything is slower, so compare the *ranking*, not the absolute numbers). Delete `rooftop-runner-prof` and `gmon.out` afterwards; they are not part of the game.

## Step 5: test it
<!-- bite: 7efc30f4-9dca-4532-8a1f-82b24e8741b3 -->

Make `test_perf.c`. It also prints the culling saving for a 200-column level:

```c
#include <math.h>
#include <stdio.h>
#include "perf.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    int first, last;

    perf_visible_columns(0.0f, 640, 40, &first, &last);
    expect(first == 0 && last == 19, "camera at 0 sees columns 0 to 19");
    perf_visible_columns(16.0f, 640, 40, &first, &last);
    expect(first == 0 && last == 20, "camera at 16 sees 0 to 20");
    perf_visible_columns(640.0f, 640, 40, &first, &last);
    expect(first == 20 && last == 39, "camera at 640 sees 20 to 39");
    perf_visible_columns(3000.0f, 640, 200, &first, &last);
    expect(first == 93 && last == 113, "camera at 3000 on 200 columns sees 93 to 113");
    expect((last - first + 1) * 11 == 231, "231 tiles drawn instead of 2200");
    printf("camera at 3000: %d tiles drawn instead of %d\n",
           (last - first + 1) * 11, 200 * 11);

    FrameStats stats;
    perf_init(&stats);
    float times[] = {30.0f, 12.0f, 11.0f, 10.0f, 9.0f};
    for (int i = 0; i < 5; i++) perf_add(&stats, times[i]);
    expect(fabsf(perf_worst(&stats) - 30.0f) < 0.001f, "worst of the first five is 30");

    FrameStats four;
    perf_init(&four);
    float t2[] = {16.0f, 17.0f, 20.0f, 15.0f};
    for (int i = 0; i < 4; i++) perf_add(&four, t2[i]);
    expect(perf_over_budget(&four) == 2, "17 and 20 are over the 16.67 ms budget");

    /* The ring wraps: after 120 more adds the old 30s are gone. */
    for (int i = 0; i < STATS_SIZE; i++) perf_add(&stats, 10.0f);
    expect(fabsf(perf_worst(&stats) - 10.0f) < 0.001f, "the ring overwrote the 30");

    if (failures == 0) printf("all perf tests passed\n");
    return failures != 0;
}
```

Compile and run it (no raylib flags — `perf.c` is pure maths over the level's tile size):

```bash
gcc -Wall -Wextra -std=c99 test_perf.c perf.c level.c -o test_perf -lm
./test_perf
```

**Done when** it prints `camera at 3000: 231 tiles drawn instead of 2200`, then `all perf tests passed`.

## Your project so far
<!-- bite: 07a4d49a-78ae-418a-a7bd-fd662e7ea885 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── ada-sheet.svg, ada-sheet.png
├── save.txt          ← your best time, puff-puff total and volumes
├── Makefile          ← builds main.c and every module
├── main.c            ← FrameStats around the frame; F3 overlay; culled tile loop
├── perf.h, perf.c    ← FrameStats, perf_visible_columns, BUDGET_MS
├── save.h, save.c
├── modes.h, modes.c
├── mixer.h, mixer.c
├── tones.h, tones.c
├── enemy.h, enemy.c, combat.h, combat.c
├── anim.h, anim.c
├── camera.h, camera.c
├── collide.h, collide.c
├── player.h, player.c
├── loop.h, loop.c
├── input.h, input.c
├── level.h, level.c
├── version.c
└── test_*.c
```

## Common pitfalls
<!-- bite: 56320c6d-4ae2-4e1f-bd1c-fa9eb79a17ce -->

1. **Showing the average.** It hides the stutters; show the worst and the over-budget count.
2. **A growing list of times.** Appending to a growing buffer keeps old frames in the stats for ever (and eventually reallocates). The ring buffer overwrites and allocates nothing.
3. **Profiling a `-pg` build and believing the numbers.** `-pg` slows everything it touches — it ranks functions honestly but inflates the total. Compare rankings run-to-run, not milliseconds against the budget (that is what the F3 overlay, unprofiled, is for).
4. **Culling the cast instead of the crowd.** Puff-puff and goats are a handful of boxes; the tiles were the thousands. Cull the tiles first.

## Check your understanding
<!-- bite: 66ef180a-c246-4560-a78d-eca9078c3e85 -->

1. <!-- q: exact id="13b0de34" answer="35" -->
   Tiles are 32 px, the window is 640 px wide and the level has 40 columns. The camera is at $x = 500$. What is `last` from `perf_visible_columns`?

   <details><summary>Answer</summary>

   **Formula:** $last = \lfloor (cam\_x + view\_w - 1) / \text{TILE} \rfloor$, clamped to the level. **What we know:** $\lfloor (500 + 640 - 1) / 32 \rfloor = \lfloor 1139 / 32 \rfloor = \lfloor 35.6 \rfloor = \mathbf{35}$.

   </details>

2. <!-- q: exact id="436197af" answer="30" -->
   A `FrameStats` gets one frame time of 30 ms, then 120 more adds of 10 ms each. What does `perf_worst` return, and why the change?

   <details><summary>Answer</summary>

   **10**: the ring holds only the last 120 adds, all 10 ms — the initial 30 was overwritten when the ring wrapped. The worst is **10**.

   </details>

3. <!-- q: exact id="9160c951" answer="2" -->
   The budget is 16.67 ms. A `FrameStats` holds 16, 17, 20 and 15. What does `perf_over_budget` return?

   <details><summary>Answer</summary>

   **Formula:** count of stored times $> 16.67$ ms. 17 and 20 are over: **2**.

   </details>

## Before moving on
<!-- bite: 647ea95f-a653-43cd-b94b-9181a4b9159b -->

You're done when the F3 overlay works, the culling draws correctly at both ends, you have profiled once and can name the slowest function, and the tests pass.

**Next:** [[game-development/libraries/raylib/19-shipping-rooftop-runner|Shipping Rooftop Runner]]. Measured and smooth. Time to let other people play.

## About this lesson
<!-- bite: 05dba072-401f-4c8b-8f9d-23d30a7373de -->

- **Not run yet:** the game hasn't been run by you, so the frame times are what the overlay should show, not what you measured. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/18-performance/index|Canvas and Three.js 17]] with the same budget, numbers and culling. Read [[game-development/18-performance-and-the-frame-budget|the core lesson]] alongside it.
- **Written:** 2026-12-12.
