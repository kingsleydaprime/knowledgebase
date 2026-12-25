---
id: f9fd3deb-d52f-4920-bc6a-cc09d6ef082f
---

# Collisions 1: Boxes That Overlap

**Two boxes overlap when they overlap on the x axis AND on the y axis — four comparisons, and every 2D game you will ever write starts with exactly this test.**

## Before you start
<!-- bite: bf8d3850-a44d-4105-8f7f-d616a35ac4d4 -->

You have [[game-development/libraries/raylib/07-the-level-as-a-grid|The Level as a Grid]]: level 1 is drawn from `levels/level1.txt`, and Ada runs and jumps on the flat floor at $y = 288$, sunk into the top rooftop row. Read [[game-development/08-collision-detection|Collision Detection]], which works the overlap test through three cases — overlapping, touching, and overlapping on one axis only.

After this lesson you will be able to:

- write `box_overlaps` and `box_overlap_amount` for a `Box` with an `x`, `y`, `w` and `h`;
- say why touching edges do not count as overlapping;
- collect puff-puff by touch in `main.c`.

## What a box overlap test is
<!-- bite: 91a30f0f-f672-475f-8d7d-751dd44dd37e -->

How does the game know two things touch? Ada still runs through the rooftops as if they were painted on, held up by [[game-development/libraries/raylib/06-running-and-gravity|lesson 06]]'s flat floor. Now we give the game a way to know when two things touch, and proves it on screen the first safe way there is: puff-puff that disappears when Ada jumps into it. Making the rooftops solid is [[game-development/libraries/raylib/09-collisions-2|lesson 09]].

## Terms used in this lesson
<!-- bite: 08b97cc9-2693-4b66-adb7-0e447ad821d7 -->

1. **Box**: A box is an axis-aligned rectangle described by its top-left corner $(x, y)$ and its size $(w, h)$ — the same shape `DrawRectangle` draws. Ada, a puff-puff and a tile are all boxes.
2. **Overlap**: Two boxes overlap when the area they share has positive width *and* positive height. Sharing only an edge or a corner is touching, not overlapping.
3. **Axis-aligned**: Axis-aligned means the box's sides are parallel to the screen's axes — no rotation. Every box in this game is axis-aligned, which is why four comparisons are enough.

## Where we stopped
<!-- bite: 1d3415f5-1ccb-40b7-90f4-40ce3afa1cc4 -->

Ada runs and jumps on a flat line at $y = 288$ and is drawn over the rooftops, ignoring them. Puff-puff are drawn from the level text but cannot be collected.

## Step 1: the module
<!-- bite: d354d56d-1699-4e3b-94c6-10b20d18efa8 -->

Make `collide.h`:

```c
#ifndef COLLIDE_H
#define COLLIDE_H

#include <stdbool.h>
#include "level.h"

/* Boxes, and whether two of them overlap. (Moving a body through the tiles
   joins this file in lesson 09.) */

typedef struct {
    float x;                    /* top-left corner */
    float y;
    int w;
    int h;
} Box;

/* Two boxes overlap when they overlap on x AND on y. */
bool box_overlaps(Box a, Box b);

/* How far they overlap on each axis (0 when they don't touch on that axis). */
void box_overlap_amount(Box a, Box b, float *dx, float *dy);

#endif
```

and `collide.c`. Nothing in either file mentions raylib, Ada or tiles — they only know about boxes — which is why the test in Step 3 needs no window:

```c
#include <math.h>
#include "collide.h"

bool box_overlaps(Box a, Box b) {
    return a.x < b.x + b.w && b.x < a.x + a.w
        && a.y < b.y + b.h && b.y < a.y + a.h;
}

void box_overlap_amount(Box a, Box b, float *dx, float *dy) {
    float ox = fminf(a.x + a.w, b.x + b.w) - fmaxf(a.x, b.x);
    float oy = fminf(a.y + a.h, b.y + b.h) - fmaxf(a.y, b.y);
    *dx = ox > 0.0f ? ox : 0.0f;
    *dy = oy > 0.0f ? oy : 0.0f;
}
```

Read `box_overlaps` as two sentences: "they overlap on x" is `a.x < b.x + b.w && b.x < a.x + a.w`, and the boxes overlap only when that *and* the y version are both true. `box_overlap_amount` answers the neighbouring question — by how much, on each axis — clamping each side at 0 so a non-touching pair reports 0, never a negative overlap.

![Three pairs of boxes: overlapping by 20 by 20, touching at an edge (not overlapping), and overlapping on x but not on y](../../images/gd-aabb-cases.svg)

The strict `<` matters: in the middle picture the boxes share the edge $x = 100$, and `100 < 100` is false, so they do not overlap. [[game-development/libraries/raylib/09-collisions-2|Lesson 09]] leans on this — Ada standing exactly on a rooftop, her feet at $y = 256$ and the roof top at 256, is *touching* it, not inside it.

## Step 2: collect puff-puff by touch
<!-- bite: 8f6ef331-b60e-4e8e-b725-07c596d725fd -->

In `main.c`, keep the puff-puff as objects with a `got` flag instead of drawing them straight from the level text. Add `<stdbool.h>` to the includes, and next to the colours and the `Player`:

```c
typedef struct {
    float x;
    float y;
    int w;
    int h;
    bool got;
} Puff;
```

Next to `ada` and `input`, the list itself:

```c
static Puff puffs[128];
static int puff_count;
```

Build the list once, right after the level loads (the same `level_find_tiles` call [[game-development/libraries/raylib/07-the-level-as-a-grid|lesson 07]] used to draw them):

```c
    int txs[128], tys[128];
    puff_count = level_find_tiles(&level, '*', txs, tys, 128);
    for (int i = 0; i < puff_count; i++) {
        puffs[i] = (Puff){txs[i] * TILE + 8, tys[i] * TILE + 8, 16, 16, false};
    }
```

In `update`, after Ada moves, test her box against every uncollected puff-puff. (Ada cannot be passed to `box_overlaps` herself — she is a `Player`, not a `Box` — so make the box from her fields; that little conversion is the C way of saying "Ada is a box for collision purposes"):

```c
    Box ada_box = {ada.x, ada.y, ada.w, ada.h};
    for (int i = 0; i < puff_count; i++) {
        Box puff_box = {puffs[i].x, puffs[i].y, puffs[i].w, puffs[i].h};
        if (!puffs[i].got && box_overlaps(ada_box, puff_box)) {
            puffs[i].got = true;
        }
    }
```

And in the draw code, take the puff-puff out of `draw_level` (it draws only rooftops now) and draw the ones not yet collected, from the list:

```c
        for (int i = 0; i < puff_count; i++) {
            if (!puffs[i].got) {
                DrawRectangle((int)lroundf(puffs[i].x), (int)lroundf(puffs[i].y),
                              puffs[i].w, puffs[i].h, PUFF);
            }
        }
```

The Makefile recipe gains `collide.c`:

```text
$(CC) $(CFLAGS) main.c loop.c input.c player.c level.c collide.c -o rooftop-runner $(LIBS)
```

**Done when** jumping into the first puff-puff — the one just above Ada's start on the left — makes it disappear, and it stays gone.

## Step 3: test it
<!-- bite: 6ba74928-7615-4027-a895-e889e1910ae7 -->

Make `test_collide.c`. Besides the three cases in the picture, it checks that Ada standing exactly on a rooftop only touches it:

```c
#include <math.h>
#include <stdio.h>
#include "collide.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

int main(void) {
    Box a = {40.0f, 40.0f, 60, 50};
    float dx, dy;

    box_overlap_amount(a, (Box){80.0f, 70.0f, 60, 50}, &dx, &dy);
    expect(box_overlaps(a, (Box){80.0f, 70.0f, 60, 50}), "the overlapping pair overlaps");
    expect(fabsf(dx - 20.0f) < 0.001f && fabsf(dy - 20.0f) < 0.001f,
           "overlapping by 20 by 20");

    box_overlap_amount(a, (Box){100.0f, 60.0f, 60, 50}, &dx, &dy);
    expect(!box_overlaps(a, (Box){100.0f, 60.0f, 60, 50}), "touching edges only");
    expect(fabsf(dx) < 0.001f && fabsf(dy - 30.0f) < 0.001f,
           "touching pair overlaps 0 by 30");

    box_overlap_amount(a, (Box){70.0f, 110.0f, 60, 40}, &dx, &dy);
    expect(!box_overlaps(a, (Box){70.0f, 110.0f, 60, 40}), "overlap on x, not on y");
    expect(fabsf(dx - 30.0f) < 0.001f && fabsf(dy) < 0.001f,
           "x-only pair overlaps 30 by 0");

    /* Ada jumping into a puff-puff, and Ada standing exactly on a roof. */
    Box ada = {60.0f, 190.0f, 20, 28};
    Box puff = {72.0f, 200.0f, 16, 16};
    box_overlap_amount(ada, puff, &dx, &dy);
    expect(box_overlaps(ada, puff), "Ada overlaps the puff-puff");
    expect(fabsf(dx - 8.0f) < 0.001f, "8 px of x overlap with the puff-puff");

    Box standing = {0.0f, 228.0f, 20, 28};      /* feet at 256 */
    Box roof = {0.0f, 256.0f, 32, 32};          /* top at 256 */
    expect(!box_overlaps(standing, roof), "standing on a roof only touches it");

    if (failures == 0) printf("all collide tests passed\n");
    return failures != 0;
}
```

Compile and run it in the project folder (no raylib flags this time: `collide.c` knows nothing about raylib, which is the point of the module):

```bash
gcc -Wall -Wextra -std=c99 test_collide.c collide.c level.c -o test_collide -lm
./test_collide
```

**Done when** it prints `all collide tests passed`.

## Your project so far
<!-- bite: 4d18f526-e59b-4a3d-94b1-75eea9e8fa01 -->

```text
rooftop-runner/
├── levels/
│   └── level1.txt    ← the level as text: 40 × 11 tiles
├── Makefile          ← builds main.c, loop.c, input.c, player.c, level.c and collide.c
├── main.c            ← the frame loop: poll, fixed steps, draw the level, ada, puff-puff
├── collide.h         ← Box, and whether two boxes overlap
├── collide.c
├── loop.h, loop.c
├── input.h, input.c
├── player.h, player.c
├── level.h, level.c
├── version.c
└── test_loop.c, test_input.c, test_player.c, test_level.c, test_collide.c
```

Ada collects puff-puff by touch, and still sinks through the rooftops. Next, she stands on them.

## Common pitfalls
<!-- bite: 2e04ab1b-0008-4f68-ba70-940047aeb33c -->

1. **Using `<=` in `box_overlaps`.** Then touching counts as overlapping, and [[game-development/libraries/raylib/09-collisions-2|lesson 09]]'s standing-on-the-floor case breaks: Ada flush against a wall would read as inside it.
2. **Mixing a puff-puff's tile with its box.** The tile is 32 px; the puff-puff box is 16 px, inset 8 px from the tile's corner. Test against the box she actually touches.
3. **Forgetting `got`.** Without the flag the check passes on every step she stands there, and the puff-puff would be collected over and over (you will ever so slightly care about this in [[game-development/libraries/raylib/15-sound-and-volume|lesson 15]], when collecting makes a sound).

## Check your understanding
<!-- bite: 831370f5-68c4-43ab-ac6f-3d07ef6858fd -->

1. <!-- q: mcq id="d362b98e" -->
   Box A is at (0, 0), 32 × 32. Box B is at (32, 0), 32 × 32. What does `box_overlaps(A, B)` return?

   - [ ] true
   - [x] false

   <details><summary>Answer</summary>

   A ends at $x = 32$ where B starts; `32 < 32` is false. They touch, but don't overlap — the strict `<` is doing exactly this job.

   </details>

2. <!-- q: exact id="65aa147e" answer="8" -->
   A puff-puff box is at (72, 200), 16 × 16. Ada is at (60, 190), 20 × 28. What is $dx$ from `box_overlap_amount`?

   <details><summary>Answer</summary>

   **Formula:** $dx = \min(a.x + a.w,\ b.x + b.w) - \max(a.x,\ b.x)$, clamped at 0. **What we know:** Ada's right edge is $60 + 20 = 80$; the puff-puff's is $72 + 16 = 88$. $dx = \min(80, 88) - \max(60, 72) = 80 - 72 = \mathbf{8}$.

   </details>

3. <!-- q: exact id="d041693a" answer="20" -->
   In the picture's first pair, A is at (40, 40), 60 × 50, and B is at (80, 70), 60 × 50. What is $dy$ from `box_overlap_amount`?

   <details><summary>Answer</summary>

   **Formula:** $dy = \min(a.y + a.h,\ b.y + b.h) - \max(a.y,\ b.y)$. **What we know:** A's bottom is $40 + 50 = 90$; B's is $70 + 50 = 120$. $dy = \min(90, 120) - \max(40, 70) = 90 - 70 = \mathbf{20}$.

   </details>

## Before moving on
<!-- bite: e43c0f7f-30fc-4b2e-ab9a-84d64dc7219d -->

You're done when the puff-puff disappears on touch, the test prints `all collide tests passed`, and you can say why a box exactly touching a tile is not overlapping it.

**Next:** [[game-development/libraries/raylib/09-collisions-2|Collisions 2: Pushing Out of the Tiles]]. Knowing they overlap is half the job. Next, Ada stands on the rooftops instead of the flat line.

## About this lesson
<!-- bite: b1f29b85-8aae-498f-b1b2-20c954f5cbc8 -->

- **Not run yet:** the game hasn't been run by you, so the collected puff-puff is what the code should show, not what you saw. Listed in `labs/README.md`, "Labs not run yet".
- **Level:** beginner. Part of [[game-development/libraries/raylib/index|raylib]], following [[game-development/libraries/canvas-threejs/08-collisions-1/index|Canvas and Three.js 07]] with the same boxes and numbers. Read [[game-development/08-collision-detection|the core lesson]] alongside it.
- **Written:** 2026-12-12.
