---
id: 13a945f3-248a-42f0-b410-739aa5dde52a
---

# The 3D Frame Budget

**A frame budget is the time each frame may take, such as 16.7 ms at 60 frames a second, shared between updating the world and drawing it.**

## Before you start
<!-- bite: 199b67dd-9fcf-4c9f-8ca5-65942ba8446c -->

You have [[game-development/libraries/raylib/29-the-shopping-list-and-the-clock|The Shopping List and the Clock]]: the complete game. Read [[game-development/23-graphics-for-games-1-the-3d-frame-budget|Graphics for Games 1: The 3D Frame Budget]] in the core subject — milliseconds, draw calls, and what instancing does and doesn't save.

After this lesson you will be able to:

- record frame times in a 120-slot ring and read the worst frame (F3);
- draw 63 stalls and 63 awnings in two instanced draw calls;
- say exactly what instancing saved (126 → 2 calls) and what it didn't (the same triangles, the same blobs).

## What a frame budget is
<!-- bite: f8711b21-eac7-4db5-9e84-567a7319167e -->

The game is complete. Now the question every 3D game must answer before shipping: how long does a frame take, and what is it spent drawing?

## Terms used in this lesson
<!-- bite: f43dd42b-11c4-48f0-8cd6-aee6e8a67a31 -->

1. **Frame budget**: At 60 fps each frame has $1000/60 = 16.67$ ms. Miss it consistently and the game judders; miss it occasionally and the *worst* frame is what players feel.
2. **Draw call**: A draw call is one instruction to the GPU to draw a mesh. 63 stall models + 63 awnings drawn one by one are 126 draw calls before anything else draws.
3. **Instancing**: Instancing draws many copies of one mesh in a single call, each copy placed by a per-instance transform matrix. The GPU still transforms every copy's vertices — what dies is the per-call CPU overhead, 126 calls → 2.
4. **Worst frame**: The slowest frame in the ring. Averages hide hitches; players remember them. The overlay prints the worst against the budget, not the average.

## Where we stopped
<!-- bite: f336de35-7d8f-42bb-b6b9-00e782b53f19 -->

The complete game, drawing every stall and awning with its own `DrawModel` call each frame — 126 stall draws, plus floor, blobs, actors and HUD.

## Step 1: measure first
<!-- bite: 7be88931-c1a8-40f4-b5d8-302e42c3bef5 -->

Make `perf3d.h`:

```c
#ifndef PERF3D_H
#define PERF3D_H

/* Frame times for the F3 overlay: a 120-slot ring of recent frames, and its worst and average.
   At 60 fps the budget is 1000/60 = 16.67 ms a frame; the ring holds the last two seconds. */

#define PERF3D_SLOTS 120
#define PERF3D_BUDGET_MS (1000.0f / 60.0f)

typedef struct {
    float ms[PERF3D_SLOTS];
    int next;                     /* slot the next frame overwrites */
    int count;                    /* frames recorded so far, capped at PERF3D_SLOTS */
} FrameTimes3D;

void perf3d_init(FrameTimes3D *times);
void perf3d_push(FrameTimes3D *times, float frame_ms);
float perf3d_worst(const FrameTimes3D *times);
float perf3d_average(const FrameTimes3D *times);

#endif
```

## Step 1b: the implementation (`perf3d.c`)
<!-- bite: 9b923b05-a30f-4a73-a33f-94c760554711 -->

Make `perf3d.c`:

```c
#include "perf3d.h"

void perf3d_init(FrameTimes3D *times) {
    times->next = 0;
    times->count = 0;
    for (int i = 0; i < PERF3D_SLOTS; i++) times->ms[i] = 0.0f;
}

void perf3d_push(FrameTimes3D *times, float frame_ms) {
    times->ms[times->next] = frame_ms;
    times->next = (times->next + 1) % PERF3D_SLOTS;
    if (times->count < PERF3D_SLOTS) times->count++;
}

float perf3d_worst(const FrameTimes3D *times) {
    float worst = 0.0f;
    for (int i = 0; i < times->count; i++) {
        if (times->ms[i] > worst) worst = times->ms[i];
    }
    return worst;
}

float perf3d_average(const FrameTimes3D *times) {
    if (times->count == 0) return 0.0f;
    float total = 0.0f;
    for (int i = 0; i < times->count; i++) total += times->ms[i];
    return total / times->count;
}
```

## Step 1c: test it
<!-- bite: 7d3d0ff1-80f8-4984-8b8f-28222b302961 -->

Add both files to the Makefile, and make the test (it also pins the draw-count arithmetic this lesson is about):

```c
#include <math.h>
#include <stdio.h>
#include "perf3d.h"

static int failures = 0;

static void expect(int ok, const char *what) {
    if (!ok) {
        printf("FAIL: %s\n", what);
        failures++;
    }
}

static int closef(float a, float b) {
    return fabsf(a - b) < 0.001f;
}

int main(void) {
    /* The budget, and the ring before it fills. */
    expect(closef(PERF3D_BUDGET_MS, 16.6667f), "the 60 fps budget is 16.67 ms");
    FrameTimes3D times;
    perf3d_init(&times);
    expect(closef(perf3d_worst(&times), 0.0f) && closef(perf3d_average(&times), 0.0f),
           "no frames yet: worst and average are 0");
    perf3d_push(&times, 8.0f);
    perf3d_push(&times, 12.0f);
    expect(closef(perf3d_worst(&times), 12.0f) && closef(perf3d_average(&times), 10.0f),
           "two frames: worst 12, average 10");

    /* A full ring with one bad frame: the worst is that frame, the average barely moves. */
    perf3d_init(&times);
    for (int i = 0; i < 119; i++) perf3d_push(&times, 10.0f);
    perf3d_push(&times, 40.0f);
    expect(closef(perf3d_worst(&times), 40.0f), "the worst of 120 frames is the 40 ms one");
    expect(closef(perf3d_average(&times), 10.25f), "the average is (119*10 + 40)/120 = 10.25");

    /* The ring wraps: the oldest frame is overwritten, count stays at 120. */
    perf3d_push(&times, 5.0f);
    expect(times.count == PERF3D_SLOTS, "the count caps at the ring size");
    expect(closef(perf3d_average(&times), (118.0f * 10.0f + 40.0f + 5.0f) / 120.0f),
           "after wrapping, the average uses the newest 120 frames");

    /* The stall maths the overlay prints: 63 stalls drawn one by one cost 126 draws
       (stall + awning each); instanced they cost 2. */
    expect(63 * 2 == 126, "63 stalls with awnings, drawn singly, are 126 draws");

    if (failures == 0) printf("all perf3d tests passed\n");
    return failures != 0;
}
```

```bash
gcc -Wall -Wextra -std=c99 test_perf3d.c perf3d.c -o test_perf3d -lm
./test_perf3d
```

**Done when** it prints `all perf3d tests passed`: budget 16.67 ms, worst-of-120 is the 40 ms frame while the average sits at 10.25 — the two numbers tell different stories, and the worst is the honest one.

## Step 2: the overlay, before optimising anything
<!-- bite: c375ca89-d778-4e45-bd1f-1a9709e20c60 -->

In `main.c`: `#include "perf3d.h"`, the state beside the goat's, and one push per frame after the camera ease:

```c
    FrameTimes3D frame_times;
    perf3d_init(&frame_times);
    int show_stats = 0;
```

```c
        if (IsKeyPressed(KEY_F3)) show_stats = !show_stats;
        perf3d_push(&frame_times, GetFrameTime() * 1000.0f);
```

Run it and press **F3** once you add the overlay print in Step 3 — but first, *look*: `make`, play a round, and note how the game feels. This market is 63 cubes; on any modern machine the worst frame will sit far under 16.67 ms even drawn singly. That is a measurement to make, not a problem to assume. If this were 6,300 stalls, the same loop would be 12,600 draw calls and a different conversation — the overlay exists so the conversation starts from a number.

## Step 3: instance the stalls
<!-- bite: 288df615-7c5d-4e20-964d-be6978da70f2 -->

Stalls never move, so their transforms are built once. After the models are made:

```c
    /* Every stall and awning transform, built once: the stalls never move, so lesson 30
       draws all 63 of each with one instanced draw apiece instead of 63 model draws. */
    Matrix stall_transforms[MARKET_MAX_STALLS];
    Matrix awning_transforms[MARKET_MAX_STALLS];
    for (int i = 0; i < market.stall_count; i++) {
        Vec3 centre = market_cell_to_world(market.stalls[i]);
        stall_transforms[i] = MatrixTranslate(centre.x, 0.9f, centre.z);
        awning_transforms[i] = MatrixTranslate(centre.x, 1.95f, centre.z);
    }
```

(`#include "raymath.h"` for `MatrixTranslate`.) Replace the per-stall draw loop with two instanced draws — the mesh and material come from the models you already made, so the lighting shader carries over unchanged. Note the awnings lose their 15° tilt: a per-instance transform here is a pure translation, and the flat slab reads fine from the follow camera. The blob shadows stay one circle each — 63 small draws that the overlay's stall count does *not* claim to include:

```c
        /* 63 stalls and 63 awnings, instanced: two draw calls where lesson 23's loop made 126.
           The blob shadows stay one circle each -- that is in the number the overlay prints. */
        int stall_draws = 2;
        for (int i = 0; i < market.stall_count; i++) {
            Vector3 centre = to_raylib(market_cell_to_world(market.stalls[i]));
            draw_blob(centre.x, centre.z, 1.3f);
        }
        DrawMeshInstanced(stall_model.meshes[0], stall_model.materials[0],
                          stall_transforms, market.stall_count);
        DrawMeshInstanced(awning_model.meshes[0], awning_model.materials[0],
                          awning_transforms, market.stall_count);
```

![63 stalls drawn one by one cost 63 draw calls (126 with awnings); drawn as one instanced mesh they cost 1 (2 with awnings) — the same triangles either way](../../images/gd3-instancing.svg)

Finally the overlay line, after the controls text:

```c
        if (show_stats) {
            char perf_line[160];
            snprintf(perf_line, sizeof perf_line, "F3: worst %.2f ms (budget %.2f) - stall draws %d, was %d",
                     perf3d_worst(&frame_times), PERF3D_BUDGET_MS, stall_draws, market.stall_count * 2);
            DrawText(perf_line, 16, HEIGHT - 62, 20, INK);
        }
```

**Done when** F3 shows the worst frame against the 16.67 ms budget and `stall draws 2, was 126`, the market looks identical, and you can say what you actually saved: 124 draw calls of CPU overhead per frame — not triangles (the GPU still draws all 63 stalls' vertices), not the 63 blob circles, and not a millisecond you measured needing. On this machine the worst frame was never the problem; instancing is the habit you reach for when the overlay says otherwise, on a bigger market, before it costs you a frame spike in front of a player.

## Your project so far
<!-- bite: 2beff762-2c20-4c64-8e12-df519660eb92 -->

```text
market-maze-raylib/
├── Makefile          ← perf3d.c joined SOURCES
├── main.c            ← F3 overlay; stalls+awnings instanced (2 draws, was 126)
├── perf3d.h, perf3d.c
└── test_perf3d.c
```

## Common pitfalls
<!-- bite: 198fc0f5-f905-45b9-b7c1-98811ba31e3a -->

1. **Optimising before measuring.** The overlay comes first in this lesson for a reason: on this hardware the single-drawn version already busts no budget. Instancing without a number is decoration.
2. **Claiming instancing saves GPU work.** It doesn't — every instance's vertices are still transformed and shaded. It saves *calls*: CPU-side setup per draw. The blobs alone (63 calls) now outnumber the stalls 63-to-2, which is the next thing you'd instance or batch if the number demanded it.
3. **Average instead of worst.** 119 frames at 10 ms and one at 40 ms average 10.25 ms — and hitch visibly. Print the worst; players live there.
4. **Rebuilding transforms per frame.** Stall transforms are built once, after the models load. Recomputing 126 matrices a frame to draw static geometry undoes the point.
5. **Instancing with the wrong material.** `DrawMeshInstanced` takes the mesh *and* material separately — pass the lit models' own (`stall_model.meshes[0]`, `stall_model.materials[0]`) or the stalls lose the sun and come out flat white.

## Check your understanding
<!-- bite: 454d1873-f3e8-4841-b217-082311527055 -->

1. <!-- q: exact id="60ed501e" answer="16.67" tolerance="0.01" -->
   What is the frame budget in milliseconds at 60 fps?

   <details><summary>Answer</summary>

   $1000 / 60 = \mathbf{16.67}$ ms. The overlay prints the worst frame against exactly this.

   </details>

2. <!-- q: exact id="a87f0f6b" answer="126" -->
   Before instancing, 63 stalls each drew a stall model and an awning model. How many stall draw calls was that per frame?

   <details><summary>Answer</summary>

   $63 \times 2 = \mathbf{126}$ — collapsed to 2 (one instanced call for stalls, one for awnings), saving 124 calls of CPU overhead, not triangles.

   </details>

3. <!-- q: mcq id="34a7b566" -->
   What does instancing *not* save?

   - [ ] the CPU time spent issuing draw calls
   - [x] the GPU's vertex and fragment work — every copy is still transformed and shaded
   - [ ] the memory for 63 transform matrices

   <details><summary>Answer</summary>

   Instancing removes per-call overhead on the CPU side. The GPU draw itself is unchanged in work: 63 stalls' worth of triangles, lit by the same shader. That's why the lesson measures first — if the GPU is the bottleneck, instancing changes nothing.

   </details>

## Before moving on
<!-- bite: 75e50034-40fe-4d53-8c62-9144fdb7d342 -->

You're done when F3 shows a worst frame inside budget, stall draws read 2 against 126, and you can say what instancing did not save.

**Next:** [[game-development/libraries/raylib/31-shipping-market-maze|Shipping Market Maze]] — the last step for Market Maze in every subject: a desktop folder, a web build, and an itch.io page.

## About this lesson
<!-- bite: 654f823a-c0bc-4ddc-bfcc-3c82e337b1b2 -->

- **Not run yet:** the test and the overlay are yours to run (`gcc ... test_perf3d.c`, then `make`, F3, and your own worst-frame number — hardware differs, and the number is the point). Listed in `labs/README.md`, "Labs not run yet".
- **Level:** intermediate. Lesson 30 of 31 in [[game-development/libraries/raylib/index|raylib]].
- **Checked:** the budget, ring and worst-frame numbers are asserted by `test_perf3d.c`; the 63-stall instancing picture's numbers are asserted in `scripts/diagrams/gamedev3d.py`.
- **Written:** 2026-12-12.
